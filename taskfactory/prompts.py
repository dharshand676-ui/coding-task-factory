"""Prompts used by the optional LLM stages. All calls use temperature 0 and are cached/logged by content hash."""

SPEC_POLISH_PROMPT = """You are writing a coding task statement for an AI-evaluation benchmark.
Rewrite the REQUIREMENTS below as clear, numbered, testable requirements. Keep every behaviour, exception type
and edge case that appears; do NOT add behaviour that is not listed; do NOT reveal or paraphrase implementation
code. Return only the numbered list.

INTERFACE:
{interface}

REQUIREMENTS:
{requirements}
"""

JUDGE_PROMPT = """You are an independent reviewer of a coding task. Decide whether the task statement and the tests
are aligned. For every test, say if its assertions follow from the statement; list requirements that no test checks.
Respond with JSON only: {{"alignment": <0..1>, "untested_requirements": [..], "unspecified_test_behaviour": [..]}}

TASK STATEMENT:
{spec}

TESTS:
{tests}
"""

SOLVE_PROMPT = """Solve this coding task. Return the COMPLETE new content of `{path}` in a single ```python block and nothing else.

{spec}

CURRENT `{path}`:
```python
{code}
```
(attempt {attempt})
"""

PROPOSE_PROMPT = """You are generating a realistic feature-addition task for a Python repository, for an AI coding benchmark.

REPOSITORY SUMMARY:
{summary}

Invent ONE new, self-contained feature that fits this codebase and is NOT already present. {hint}
Return JSON only, with this exact shape (all file contents are strings, paths relative to the repo root):
{{
 "id": "kebab-case-id",
 "title": "...", "summary": "...", "requirements": ["...", "..."], "interface": "signatures as python text",
 "targets": [{{"file": "pkg/new_module.py", "qualnames": ["Class.method", "function"]}}],
 "stub": {{"pkg/new_module.py": "module where target bodies are `raise NotImplementedError`, docstrings kept"}},
 "reference": {{"pkg/new_module.py": "complete correct implementation"}},
 "visible_tests": {{"tests/test_new_visible.py": "3-5 basic pytest tests"}},
 "hidden_tests": {{"tests/test_new_hidden.py": "8-15 pytest tests for edge cases, each following from the requirements"}}
}}
Rules: standard library only; deterministic tests (no clocks, randomness, network, files); every behaviour tested in the
hidden tests must be stated in `requirements`; pytest.raises exception types must be named in `requirements`.
{feedback}"""
