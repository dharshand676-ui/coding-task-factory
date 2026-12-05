"""Sandboxed test execution.

Local backend: subprocess with CPU/memory/file-size rlimits, scrubbed environment, wall-clock timeout,
and a pytest plugin that blocks sockets. Docker backend: same plus `--network none`, cgroup limits.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Dict, Optional

from .util import Files, write_files

PLUGIN_SRC = os.path.join(os.path.dirname(__file__), "sandbox_plugin.py")


@dataclass
class RunResult:
    statuses: Dict[str, str] = field(default_factory=dict)  # test id -> PASS/FAIL/ERROR/SKIP
    messages: Dict[str, str] = field(default_factory=dict)
    timed_out: bool = False
    returncode: int = 0
    output_tail: str = ""
    duration: float = 0.0

    def passed(self):
        return {t for t, s in self.statuses.items() if s == "PASS"}

    def all_green(self):
        return bool(self.statuses) and not self.timed_out and all(s in ("PASS", "SKIP") for s in self.statuses.values())


def _limits(mem_mb: int, cpu_s: int):
    def apply():
        try:
            import resource
            resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s))
            resource.setrlimit(resource.RLIMIT_AS, (mem_mb * 1024 * 1024, mem_mb * 1024 * 1024))
            resource.setrlimit(resource.RLIMIT_FSIZE, (50 * 1024 * 1024, 50 * 1024 * 1024))
            os.setsid()
        except Exception:
            pass
    return apply


class PytestRunner:
    def __init__(self, timeout: int = 60, mem_mb: int = 2048, docker_image: Optional[str] = None):
        self.timeout = timeout
        self.mem_mb = mem_mb
        self.docker_image = docker_image

    def run(self, files: Files, seed: int = 0, shuffle: bool = False, timeout: Optional[int] = None) -> RunResult:
        timeout = timeout or self.timeout
        work = tempfile.mkdtemp(prefix="tf_run_")
        try:
            write_files(files, work)
            shutil.copy(PLUGIN_SRC, os.path.join(work, "_factory_plugin.py"))
            junit = os.path.join(work, "_junit.xml")
            pytest_args = ["-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "_factory_plugin",
                           "--junitxml=_junit.xml", "-W", "ignore"]
            env = {
                "PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": work, "LANG": "C.UTF-8",
                "PYTHONPATH": work, "PYTHONHASHSEED": str(seed), "PYTHONDONTWRITEBYTECODE": "1",
                "FACTORY_SEED": str(seed), "FACTORY_SHUFFLE": "1" if shuffle else "0", "TZ": "UTC",
            }
            started = time.time()
            res = RunResult()
            try:
                if self.docker_image:
                    cmd = ["docker", "run", "--rm", "--network", "none", "--memory", f"{self.mem_mb}m", "--cpus", "1",
                           "--pids-limit", "256", "-v", f"{work}:/work", "-w", "/work"]
                    for k, v in env.items():
                        if k not in ("PATH", "HOME", "PYTHONPATH"):
                            cmd += ["-e", f"{k}={v}"]
                    cmd += ["-e", "PYTHONPATH=/work", self.docker_image, "python"] + pytest_args
                    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 30)
                else:
                    proc = subprocess.run([sys.executable] + pytest_args, cwd=work, env=env, capture_output=True,
                                          text=True, timeout=timeout, preexec_fn=_limits(self.mem_mb, timeout + 5))
                res.returncode = proc.returncode
                res.output_tail = (proc.stdout + proc.stderr)[-1500:]
            except subprocess.TimeoutExpired as exc:
                res.timed_out = True
                res.output_tail = f"TIMEOUT after {timeout}s"
                res.returncode = -9
            res.duration = time.time() - started
            if os.path.exists(junit):
                self._parse(junit, res)
            return res
        finally:
            shutil.rmtree(work, ignore_errors=True)

    @staticmethod
    def _parse(path: str, res: RunResult) -> None:
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError:
            return
        for case in root.iter("testcase"):
            tid = f"{case.get('classname', '')}.{case.get('name', '')}".strip(".")
            status, msg = "PASS", ""
            for child in case:
                if child.tag == "failure":
                    status, msg = "FAIL", (child.get("message") or "")[:300]
                elif child.tag == "error":
                    status, msg = "ERROR", (child.get("message") or "")[:300]
                elif child.tag == "skipped":
                    status = "SKIP"
            res.statuses[tid] = status
            if msg:
                res.messages[tid] = msg
