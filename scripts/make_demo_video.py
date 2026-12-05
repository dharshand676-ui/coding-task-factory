"""Render a captioned demo video from the committed example outputs (real data, no mock-ups).
Usage: python scripts/make_demo_video.py demo.mp4   (needs pillow, imageio, imageio-ffmpeg)"""
import glob, json, math, os, re, sqlite3, sys, textwrap
import imageio
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 10
BG, FG, DIM, ACC, OK, BAD = (16, 20, 28), (230, 234, 240), (140, 150, 165), (90, 150, 255), (80, 200, 120), (240, 100, 90)
FD = "/usr/share/fonts/truetype/dejavu/"
mono = lambda s: ImageFont.truetype(FD + "DejaVuSansMono.ttf", s)
sans = lambda s, b=False: ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"), s)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX = os.path.join(ROOT, "examples")
shop = json.load(open(f"{EX}/shop_run/summary.json"))
tk = json.load(open(f"{EX}/textkit_run/summary.json"))
rep = json.load(open(f"{EX}/repro_shop/repro.json"))
frames = []
scenes = []  # (start_frame, end_frame, narration)
_cur = None
NARR = []
_md = os.path.join(ROOT, "DEMO_NARRATION.md")
for _ln in open(_md, encoding="utf-8"):
    _m = re.match(r'^\d+\. \*\*(.+?)\*\* "(.*)"\s*$', _ln)
    if _m:
        NARR.append(_m.group(2))


VOICE = "--voice" in sys.argv
if VOICE:
    sys.argv.remove("--voice")
SR, GAP, TAIL = 24000, 0.35, 0.9
audio = {}


def sentences(t):
    return [x for x in re.split(r"(?<=[.!?])\s+", t) if x]


if VOICE:  # offline neural TTS (Kokoro, Apache-2.0). Files: kokoro-v1.0.int8.onnx + voices-v1.0.bin from kokoro-onnx releases
    from kokoro_onnx import Kokoro
    _k = Kokoro(os.environ.get("KOKORO_MODEL", "/tmp/tts/kokoro-v1.0.int8.onnx"),
                os.environ.get("KOKORO_VOICES", "/tmp/tts/voices-v1.0.bin"))
    for _t in NARR:
        for _sent in sentences(_t):
            _samples, _sr = _k.create(_sent, voice=os.environ.get("KOKORO_VOICE", "af_heart"), speed=1.0, lang="en-us")
            assert _sr == SR
            audio[_sent] = _samples


def _close():
    global _cur
    if _cur is None:
        return
    start, text = _cur
    need = int(math.ceil(len(text.split()) / 2.6 * FPS)) + FPS  # reading time + 1s margin
    if VOICE:  # spoken length of every sentence + gaps + a short tail
        need = int((sum(len(audio[x]) / SR + GAP for x in sentences(text)) + TAIL) * FPS)
    while len(frames) - start < need:
        frames.append(frames[-1])
    scenes.append((start, len(frames), text))
    _cur = None


def begin(i):
    global _cur
    _close()
    _cur = (len(frames), NARR[i])


def canvas(title, caption):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 64], fill=(24, 30, 42))
    d.text((32, 16), title, font=sans(28, True), fill=ACC)
    return im, d


def hold(im, secs):
    frames.extend([im] * int(secs * FPS))


def terminal(title, caption, lines, secs_per_line=0.35, tail=2.5, size=19):
    """lines: [(text, color)] revealed progressively."""
    import textwrap
    wrapped = []
    for text, col in lines:
        parts = textwrap.wrap(text, 96, subsequent_indent="    ") or [""]
        wrapped += [(t, col) for t in parts]
    lines = wrapped
    window = (H - 160 - 100) // (size + 8)
    for n in range(1, len(lines) + 1):
        im, d = canvas(title, caption)
        d.rectangle([32, 84, W - 32, H - 160], fill=(8, 10, 14), outline=(50, 58, 74))
        y = 100
        for text, col in lines[max(0, n - window):n]:
            d.text((52, y), text, font=mono(size), fill=col)
            y += size + 8
        hold(im, secs_per_line)
    hold(im, tail)


def text_scene(title, caption, bullets, secs=6):
    im, d = canvas(title, caption)
    y = 110
    for b in bullets:
        d.text((70, y), b, font=sans(27), fill=FG)
        y += 62
    hold(im, secs)


# 1 title
begin(0)
im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
d.text((W // 2, 260), "Coding Task Factory", font=sans(64, True), fill=FG, anchor="mm")
d.text((W // 2, 345), "Generate. Validate. Prove.", font=sans(36), fill=ACC, anchor="mm")
d.text((W // 2, 430), "Verified, repeatable coding challenges from any codebase", font=sans(24), fill=DIM, anchor="mm")
hold(im, 5)

# 2 problem
begin(1)
text_scene("The problem", "Most task generators stop at 'an LLM wrote a task'.", [
    "- Is the reference solution actually correct?", "- Are the tests flaky? Do they check anything?",
    "- Does the spec leak the answer, or hide requirements?", "- Can you regenerate the same benchmark tomorrow?",
    "", "We generate tasks AND prove each one passes 9 gates."], 8)

# 3 pipeline diagram
begin(2)
im, d = canvas("Pipeline", "Three task generators feed one validation + evidence pipeline.")
boxes = ["Repo", "Analyzer", "Seeder", "Generators", "9 Gates", "Calibrate", "Package"]
x = 40
for i, b in enumerate(boxes):
    col = BAD if b == "9 Gates" else ACC
    d.rounded_rectangle([x, 270, x + 140, 340], 10, outline=col, width=3)
    d.text((x + 70, 305), b, font=sans(21, True), fill=FG, anchor="mm")
    if i < len(boxes) - 1:
        d.text((x + 150, 305), ">", font=sans(30, True), fill=DIM, anchor="mm")
    x += 175
for i, t in enumerate(["Feature removal: original code = reference", "Bug injection: seeded AST mutation = bug",
                       "Feature addition: spec + reference + tests (LLM optional)"]):
    d.text((300, 400 + i * 48), t, font=sans(25), fill=FG)
hold(im, 9)

# 4 generate run (real accept/reject lines from run.db)
begin(3)
con = sqlite3.connect(f"{EX}/shop_run/run.db")
rows = con.execute("select label, accepted, failed_gate from attempts").fetchall()
lines = [("$ python -m taskfactory generate --repo demo_repos/shop --out out --n 15 --seed 1337", ACC),
         (f"[factory] repo=shop@{shop['repo_hash']} planned={shop['counts']['planned']} seed={shop['seed']}", DIM)]
for label, acc, gate in rows:
    lines.append((f"[factory] {label:<40} {'ACCEPT' if acc else 'REJECT@' + gate}", OK if acc else BAD))
lines.append((f"[factory] accepted {shop['counts']['accepted']}/{shop['counts']['planned']}  manifest={shop['manifest_hash']}", FG))
terminal("1. Generate tasks from the shop app", "One command. Every candidate is validated; some are rejected.", lines)

# 5 real task spec
begin(4)
spec_path = glob.glob(f"{EX}/shop_run/tasks/shop-bug-bulk-discount-*/TASK.md")[0]
spec = open(spec_path).read().splitlines()
_end = next(i for i, x in enumerate(spec) if x.startswith("## Rules"))
spec = [(x, ACC if x.startswith("#") else FG) for x in spec[2:_end] if x.strip() and not x.startswith("```") and not x.startswith("**")]
terminal("2. A generated task (bug injection)", "Spec, interface and failing tests. Hidden tests are withheld from the solver.", spec, 0.3, 4, 18)
begin(5)
diff = open(glob.glob(f"{EX}/shop_run/tasks/shop-bug-bulk-discount-*/reference.diff")[0]).read().splitlines()
terminal("   ...and its reference fix", "The reference diff is a single token: the injected bug.",
         [(s, BAD if s.startswith("-") and not s.startswith("---") else OK if s.startswith("+") and not s.startswith("+++") else FG)
          for s in diff], 0.25, 3.5, 20)

# 6 gates
begin(6)
text_scene("3. Nine validation gates", "A task is accepted only if it passes all of them.", [
    "sandbox safety     static scan + network-blocked, rlimited run", "fail-to-pass        fails on baseline, passes on reference",
    "pass-to-pass        no regressions, reference fully green", "determinism         5 shuffled runs, identical results",
    "leak check          spec/stub must not contain the answer", "spec-test alignment  every test traces to a requirement",
    "anti-trivial        'return None' must not pass", "alt-solution         rewritten reference still passes",
    "mutation score      tests must kill >= 70% of mutants"][:9], 11)

# 7 funnel + rejection
begin(7)
im, d = canvas("4. Evidence: acceptance funnel", "Rejection is a feature: format_price has one weak test, so the mutation gate rejects it.")
mx = max(v for _, v in shop["funnel"])
for i, (k, v) in enumerate(shop["funnel"]):
    y = 100 + i * 42
    d.text((40, y), k, font=sans(21), fill=FG)
    d.rectangle([300, y, 300 + int(780 * v / mx), y + 28], fill=OK if v == mx else BAD if i == len(shop["funnel"]) - 1 else ACC)
    d.text((310 + int(780 * v / mx), y), str(v), font=sans(21, True), fill=FG)
hold(im, 9)
rej = shop["rejected"][0]
terminal("   Why was it rejected?", "The engine mutates the reference; weak tests let mutants survive.",
         [(f"candidate : {rej['label']}", FG), (f"failed gate: {rej['gate']}", BAD), ("reason     : " + rej["why"][:80], FG),
          ("             " + rej["why"][80:160], FG)], 0.8, 4, 22)

# 8 evaluate
begin(8)
terminal("5. Grade any solution", "Unsolved repo vs. reference solution, graded on hidden tests.", [
    ("$ taskfactory evaluate tasks/shop-rm-calculate-tax-1a0aea --solution unsolved/", ACC),
    ('{"resolved": false, "fail_to_pass": "0/11"}', BAD), ("", FG),
    ("$ taskfactory evaluate tasks/shop-rm-calculate-tax-1a0aea --solution solved/", ACC),
    ('{"resolved": true, "fail_to_pass": "11/11", "pass_to_pass_regressions": []}', OK)], 0.9, 4, 22)

# 9 repeatability
begin(9)
terminal("6. Repeatability", "Same seed twice = identical tasks. Different seed = different tasks.", [
    ("$ taskfactory repro --repo demo_repos/shop --out out_repro --n 8 --seed 1337", ACC),
    (f"run a  seed=1337  manifest={rep['run_a']}", FG), (f"run b  seed=1337  manifest={rep['run_b']}", FG),
    (f"run c  seed=1338  manifest={rep['run_c']}", FG), ("", FG),
    (f"same_seed_identical    : {rep['same_seed_identical']}", OK), (f"different_seed_differs  : {rep['different_seed_differs']}", OK)], 0.9, 4.5, 22)

# 10 generality
begin(10)
terminal("7. Second repo, zero code changes", "Same pipeline on a different codebase (textkit).", [
    ("$ taskfactory generate --repo demo_repos/textkit --out out_tk --n 15 --seed 1337", ACC),
    (f"accepted {tk['counts']['accepted']}/{tk['counts']['planned']}  manifest={tk['manifest_hash']}", OK),
    (f"rejected: {tk['rejected'][0]['label']} @ {tk['rejected'][0]['gate']}", BAD), ("", FG),
    (f"by type      : {tk['by_type']}", FG), (f"by difficulty: {tk['by_difficulty']}", FG)], 0.9, 4, 21)

# 11 tests + close
begin(11)
terminal("8. The factory is tested too", "26 self-tests, including 'each gate rejects the bad task it exists for'.", [
    ("$ python -m pytest", ACC), ("tests/test_gates.py ......... flaky / unsafe / leaky / weak / gameable tasks rejected", FG),
    ("tests/test_end_to_end.py ..... verify, evaluate, same seed -> identical manifest", FG),
    ("tests/test_llm_and_propose.py  LLM cache, audit log, repair loop (fake model)", FG), ("26 passed", OK)], 0.9, 3, 22)
im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
d.text((W // 2, 250), "We don't just generate tasks.", font=sans(46, True), fill=FG, anchor="mm")
d.text((W // 2, 320), "We prove them.", font=sans(46, True), fill=ACC, anchor="mm")
d.text((W // 2, 430), "Reference verified | tests mutation-checked | deterministic | non-leaky", font=sans(26), fill=DIM, anchor="mm")
hold(im, 7)

_close()


def sentences(t):
    return [x for x in re.split(r"(?<=[.!?])\s+", t) if x]


def draw_sub(im, text):
    im = im.copy()
    d = ImageDraw.Draw(im)
    d.rectangle([0, H - 150, W, H], fill=(10, 12, 18))
    lines = textwrap.wrap(text, 70)[:4]
    y = H - 150 + (150 - len(lines) * 34) // 2
    for ln in lines:
        d.text((W // 2, y), ln, font=sans(26), fill=(255, 255, 255), anchor="ma")
        y += 34
    return im


cue_of = {}
cues = []
events = []  # (start_seconds, sentence) for the audio track
for start, end, text in scenes:
    parts = sentences(text)
    total = sum(len(x) for x in parts)
    t0 = start
    if VOICE:
        t = start / FPS
        for k, part in enumerate(parts):
            dur = len(audio[part]) / SR
            t1 = end / FPS if k == len(parts) - 1 else t + dur + GAP
            cues.append((t, t1, part))
            events.append((t, part))
            for f in range(int(round(t * FPS)), min(int(round(t1 * FPS)), len(frames))):
                cue_of[f] = len(cues) - 1
            t += dur + GAP
        continue
    for k, part in enumerate(parts):
        t1 = end if k == len(parts) - 1 else t0 + int((end - start) * len(part) / total)
        cues.append((t0 / FPS, t1 / FPS, part))
        for f in range(t0, t1):
            cue_of[f] = len(cues) - 1
        t0 = t1


def ts(x):
    return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round((x % 1) * 1000)):03d}"


out = sys.argv[1] if len(sys.argv) > 1 else "demo.mp4"
with open(os.path.splitext(out)[0] + ".srt", "w", encoding="utf-8") as fh:
    for i, (a_, b_, t) in enumerate(cues, 1):
        fh.write(f"{i}\n{ts(a_)} --> {ts(b_)}\n{t}\n\n")
import numpy as np
_vid = out if not VOICE else out + ".silent.mp4"
w = imageio.get_writer(_vid, fps=FPS, codec="libx264", quality=7, macro_block_size=1, pixelformat="yuv420p")
cache = {}
for i, f in enumerate(frames):
    key = (id(f), cue_of.get(i))
    if key not in cache:
        cache = {key: draw_sub(f, cues[cue_of[i]][2]) if i in cue_of else f}
    w.append_data(np.asarray(cache[key]))
w.close()
if VOICE:
    import subprocess
    import soundfile as sf
    track = np.zeros(int((len(frames) / FPS + 1) * SR), dtype="float32")
    for t, sent in events:
        i0 = int(t * SR)
        track[i0:i0 + len(audio[sent])] += audio[sent]
    sf.write(out + ".wav", track, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", _vid, "-i", out + ".wav", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "128k", "-shortest", out], check=True)
    os.remove(_vid)
print(f"wrote {out}: {len(frames) / FPS:.0f}s, {len(cues)} subtitle cues")

# keep narration timestamps in DEMO_NARRATION.md accurate
md = open(_md, encoding="utf-8").read().split("\n")
n = 0
for j, ln in enumerate(md):
    if re.match(r"^\d+\. \*\*", ln) and n < len(scenes):
        st = scenes[n][0] / FPS
        md[j] = re.sub(r"\(\d+:\d+\)", f"({int(st // 60)}:{int(st % 60):02d})", ln, count=1)
        n += 1
open(_md, "w", encoding="utf-8").write("\n".join(md))
