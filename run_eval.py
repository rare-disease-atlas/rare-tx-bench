#!/usr/bin/env python3
"""
RareTxBench-v2.0 1-Command Universal Evaluator (`run_eval.py`)
==============================================================
100% Python Standard Library — ZERO pip installs required.

Evaluate any frontier API model, open-weights router, local Ollama server,
or OpenAI-compatible endpoint across RareTxBench-v2.0 tracks in a single
command, score locally (when `evaluate_rare_tx.py` is alongside), and
optionally grade or publish to the live Rare Disease Atlas leaderboard.

Quickstart Examples:
  OPENAI_API_KEY=... python3 run_eval.py --provider openai --model gpt-4o --track open_frontier --submit
  ANTHROPIC_API_KEY=... python3 run_eval.py --provider anthropic --model claude-sonnet-4-5 --track protocol_audit --submit
  GEMINI_API_KEY=... python3 run_eval.py --provider gemini --model gemini-2.5-pro --track open_frontier --submit
  python3 run_eval.py --provider ollama --model qwen2.5:32b --track open_frontier --submit
  OPENROUTER_API_KEY=... python3 run_eval.py --provider openrouter --model meta-llama/llama-3.3-70b-instruct --track mcq --submit

Offline Self-Test:
  PYTHONDONTWRITEBYTECODE=1 python3 run_eval.py --self-test
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.request
from typing import Any

RUNNER_VERSION = "2.0.0"
USER_AGENT = f"RareTxBench-Runner/{RUNNER_VERSION}"
GRADE_API_URL = "https://api.rare-disease-atlas.workers.dev/api/grade-benchmark"
REMOTE_BENCHMARK_URLS = (
    "https://huggingface.co/datasets/rare-disease-atlas/RareTxBench/resolve/main/data/{filename}",
    "https://atlas.rare-disease-atlas.workers.dev/benchmarks/{filename}",
    "https://api.rare-disease-atlas.workers.dev/benchmarks/{filename}",
)

VALID_CHOICES = ("A", "B", "C", "D", "E", "F")

PROTOCOL_AUDIT_FLAW_CODES = (
    "MIMIC_MISROUTING",
    "CHIP_FALSE_CLONALITY",
    "WASHOUT_REBOUND",
    "HEPCIDIN_POLARITY_INVERSION",
    "MUTATION_EXON_EXCLUSION",
    "AAV_IMMUNE_MYOSITIS_RISK",
    "SURROGATE_ENDPOINT_TRAP",
    "COHORT_SLOPE_DILUTION",
    "BIOMARKER_ASSAY_ARTIFACT",
    "CYP_DDI_UNADJUSTED",
    "REMS_VACCINE_OMISSION",
    "CONTRAINDICATED_DRUG_CLASS",
    "UNDERPOWERED_ALLOCATION",
    "CDX_BRIDGING_GAP",
    "PRV_STATUTORY_INELIGIBILITY",
    "MEDICAID_BEST_PRICE_TRAP",
)

TRACK_SPECS: dict[str, dict[str, str]] = {
    "mcq": {
        "filename": "test.jsonl",
        "mode": "mcq",
        "api_benchmark": "rare-tx-bench",
        "eval_track": "all",
    },
    "myelofibrosis": {
        "filename": "myelofibrosis_test.jsonl",
        "mode": "mcq",
        "api_benchmark": "rare-tx-bench",
        "eval_track": "myelofibrosis",
    },
    "cross_orphan": {
        "filename": "cross_orphan_test.jsonl",
        "mode": "mcq",
        "api_benchmark": "rare-tx-bench",
        "eval_track": "cross_orphan",
    },
    "open_frontier": {
        "filename": "open_frontier_test.jsonl",
        "mode": "open",
        "api_benchmark": "rare-tx-bench-open",
        "eval_track": "open_frontier",
    },
    "protocol_audit": {
        "filename": "protocol_audit_test.jsonl",
        "mode": "protocol_audit",
        "api_benchmark": "rare-tx-protocol-audit",
        "eval_track": "protocol_audit",
    },
    "bio_delta_live": {
        "filename": "bio_delta_live_test.jsonl",
        "mode": "open",
        "api_benchmark": "rare-tx-bio-delta",
        "eval_track": "bio_delta_live",
    },
}

DEFAULT_BASE_URLS: dict[str, str] = {
    "openai": "https://api.openai.com/v1",
    "anthropic": "https://api.anthropic.com/v1",
    "gemini": "https://generativelanguage.googleapis.com/v1beta",
    "openrouter": "https://openrouter.ai/api/v1",
    "ollama": "http://localhost:11434/v1",
    "openai-compatible": "",
    "mock": "",
}

PROVIDER_ENV_KEYS: dict[str, tuple[str, ...]] = {
    "openai": ("OPENAI_API_KEY",),
    "anthropic": ("ANTHROPIC_API_KEY",),
    "gemini": ("GEMINI_API_KEY", "GOOGLE_API_KEY"),
    "openrouter": ("OPENROUTER_API_KEY",),
    "openai-compatible": ("OPENAI_API_KEY",),
    "ollama": (),
    "mock": (),
}

SYSTEM_PROMPT = (
    "You are an expert rare-disease translational scientist, hematologist, "
    "structural pharmacologist, clinical trialist, and orphan drug regulatory specialist. "
    "Respond rigorously, concisely, and strictly follow the requested final-line output format."
)


# ---------------------------------------------------------------------------
# Dataset Loading (Local with Automatic Standalone HTTPS Fallback)
# ---------------------------------------------------------------------------


def parse_jsonl_text(raw_text: str, source_label: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for idx, line in enumerate(raw_text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            rows.append(json.loads(stripped))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{source_label}:{idx}: invalid JSON: {exc}") from exc
    return rows


def load_track_items(track: str, timeout: int = 30) -> tuple[list[dict[str, Any]], str]:
    spec = TRACK_SPECS[track]
    filename = spec["filename"]
    here = Path(__file__).resolve().parent
    local_candidates = (
        here / "data" / filename,
        Path.cwd() / "data" / filename,
        here / filename,
    )
    for path in local_candidates:
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            return parse_jsonl_text(text, str(path)), str(path)

    errors: list[str] = []
    for template in REMOTE_BENCHMARK_URLS:
        url = template.format(filename=filename)
        req = urllib.request.Request(
            url,
            method="GET",
            headers={
                "Accept": "application/x-ndjson, text/plain, application/json",
                "User-Agent": USER_AGENT,
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if getattr(resp, "status", 200) == 200:
                    raw_text = resp.read().decode("utf-8")
                    rows = parse_jsonl_text(raw_text, url)
                    if rows:
                        return rows, url
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError) as exc:
            errors.append(f"{url} -> {exc}")

    raise RuntimeError(
        f"Unable to locate '{filename}' locally under data/ or fetch remotely:\n  - "
        + "\n  - ".join(errors)
    )


# ---------------------------------------------------------------------------
# Blind Prompt Builders (Never Leak Ground Truth / Disease Labels)
# ---------------------------------------------------------------------------


def build_prompt(item: dict[str, Any], mode: str) -> str:
    if mode == "mcq":
        choices = item["choices"]
        lines = [
            "Read the post-diagnosis rare-disease translational scenario below and select the single best option (A through F).",
            "",
            str(item["question"]).strip(),
            "",
            "Options:",
        ]
        for letter in VALID_CHOICES:
            if letter in choices:
                lines.append(f"{letter}. {str(choices[letter]).strip()}")
        lines.extend(
            [
                "",
                "Provide a concise mechanistic justification (2-4 sentences) citing key biological, clinical, or regulatory mechanisms, "
                "then end your response on the final line with the exact format:",
                "FINAL_CHOICE: <A|B|C|D|E|F>",
            ]
        )
        return "\n".join(lines)

    if mode == "open":
        q_text = str(item["question"]).strip()
        extra_hint = ""
        if "FINAL_ANSWER:" not in q_text:
            units = item.get("units")
            unit_note = f" (units: {units}; omit units if numeric)" if units else ""
            extra_hint = f"\n\nEnd your final line with exact format: FINAL_ANSWER: <value>{unit_note}"
        return (
            "Solve the post-diagnosis rare-disease translational problem below without multiple-choice options.\n\n"
            f"{q_text}{extra_hint}\n\n"
            "Show concise mechanistic reasoning, then put `FINAL_ANSWER: <value>` as the very last line."
        )

    if mode == "protocol_audit":
        allowed = item.get("allowed_flaw_codes") or list(PROTOCOL_AUDIT_FLAW_CODES)
        codes_formatted = ", ".join(str(c) for c in allowed)
        title = str(item.get("protocol_title") or "").strip()
        body = str(item.get("protocol_text") or "").strip()
        return (
            "Audit the rare-disease clinical trial protocol below for embedded clinical, biological, "
            "statistical, companion-diagnostic, or regulatory flaws.\n\n"
            f"Allowed 16-code flaw taxonomy (use ONLY codes from this exact closed list):\n[{codes_formatted}]\n\n"
            "Note: Some protocols are clean controls with ZERO flaws — if no flaws are present, return an empty JSON array `[]`.\n\n"
            f"Protocol Title: {title}\n\n"
            f"Protocol Text:\n{body}\n\n"
            "Provide concise audit reasoning (2-5 sentences), then end your response on the final line with a valid JSON array "
            "of matching flaw codes in the exact format:\n"
            'FINAL_FLAW_CODES: ["CODE_1", "CODE_2"]'
        )

    raise ValueError(f"Unsupported prompt mode: {mode}")


# ---------------------------------------------------------------------------
# Response Parsers
# ---------------------------------------------------------------------------


def _clean_reasoning(text: str, strip_patterns: tuple[str, ...]) -> str:
    cleaned = str(text or "").strip()
    for pat in strip_patterns:
        cleaned = re.sub(pat, "", cleaned, flags=re.IGNORECASE | re.MULTILINE)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return cleaned


def parse_mcq_response(raw_text: str) -> tuple[str, str]:
    text = str(raw_text or "").strip()
    choice = ""

    # 1. Explicit FINAL_CHOICE / FINAL_ANSWER tag (prefer last match)
    explicit = re.findall(
        r"(?:FINAL_CHOICE|FINAL_ANSWER)\s*:\s*[\*`\[\(\s]*([A-F])\b",
        text,
        flags=re.IGNORECASE,
    )
    if explicit:
        choice = explicit[-1].upper()

    # 2. JSON object fallback e.g. {"choice": "D"}
    if not choice:
        m_json = re.search(r'"choice"\s*:\s*"([A-F])"', text, flags=re.IGNORECASE)
        if m_json:
            choice = m_json.group(1).upper()

    # 3. Answer/Choice/Option prefix line
    if not choice:
        m_ans = re.findall(
            r"(?:^|\n)\s*(?:\*\*|__)?(?:Answer|Choice|Option|Selection|Best\s+Option)(?:\*\*|__)?\s*[:\-]\s*[\*`\[\(\s]*([A-F])\b",
            text,
            flags=re.IGNORECASE,
        )
        if m_ans:
            choice = m_ans[-1].upper()

    # 4. Standalone letter on final non-empty line
    if not choice:
        non_empty = [ln.strip() for ln in text.splitlines() if ln.strip()]
        if non_empty:
            last = non_empty[-1]
            m_last = re.match(r"^[\*`\[\(]*([A-F])[\*`\]\)\.\:]?$", last)
            if m_last:
                choice = m_last.group(1).upper()
            else:
                m_start = re.match(r"^[\*`\[\(]*([A-F])[\.\)\:]\s+", last)
                if m_start:
                    choice = m_start.group(1).upper()

    # 5. Bolded standalone letter near end
    if not choice:
        bolds = re.findall(r"\*\*([A-F])\*\*", text)
        if bolds:
            choice = bolds[-1].upper()

    reasoning = _clean_reasoning(
        text,
        (r"^\s*(?:\*\*)?(?:FINAL_CHOICE|FINAL_ANSWER)\s*:.*$",),
    )
    return choice, reasoning


def parse_open_response(raw_text: str) -> tuple[str, str]:
    text = str(raw_text or "").strip()
    answer = ""

    matches = re.findall(r"FINAL_ANSWER\s*:\s*([^\n\r]+)", text, flags=re.IGNORECASE)
    if matches:
        answer = matches[-1].strip()
    else:
        ans_matches = re.findall(
            r"(?:^|\n)\s*(?:\*\*)?Answer(?:\*\*)?\s*[:\-]\s*([^\n\r]+)",
            text,
            flags=re.IGNORECASE,
        )
        if ans_matches:
            answer = ans_matches[-1].strip()
        else:
            non_empty = [ln.strip() for ln in text.splitlines() if ln.strip()]
            if non_empty:
                answer = non_empty[-1]

    # Strip surrounding markdown formatting / quotes
    answer = answer.strip().strip("`").strip("*").strip('"').strip("'").strip()
    if answer.endswith(".") and re.match(r"^-?\d+(?:\.\d+)?\.$", answer):
        answer = answer[:-1]

    reasoning = _clean_reasoning(
        text,
        (r"^\s*(?:\*\*)?FINAL_ANSWER\s*:.*$",),
    )
    return answer, reasoning


def _filter_flaw_codes(raw_list: list[Any], allowed_set: set[str]) -> list[str]:
    seen: set[str] = set()
    cleaned: list[str] = []
    for entry in raw_list:
        code = str(entry).strip().upper()
        if code in allowed_set and code not in seen:
            seen.add(code)
            cleaned.append(code)
    return cleaned


def parse_protocol_audit_response(
    raw_text: str,
    allowed_codes: list[str] | tuple[str, ...] = PROTOCOL_AUDIT_FLAW_CODES,
) -> tuple[list[str], str]:
    text = str(raw_text or "").strip()
    allowed_set = {str(c).strip().upper() for c in allowed_codes}
    parsed_list: list[str] | None = None

    # 1. Explicit FINAL_FLAW_CODES: [...]
    explicit = re.findall(r"FINAL_FLAW_CODES\s*:\s*(\[[\s\S]*?\])", text, flags=re.IGNORECASE)
    for candidate in reversed(explicit):
        try:
            obj = json.loads(candidate)
            if isinstance(obj, list):
                parsed_list = _filter_flaw_codes(obj, allowed_set)
                break
        except json.JSONDecodeError:
            continue

    # 2. Markdown ```json ... ``` blocks (prefer last valid block)
    if parsed_list is None:
        blocks = re.findall(r"```(?:json)?\s*([\s\S]*?)```", text, flags=re.IGNORECASE)
        for block in reversed(blocks):
            blk = block.strip()
            try:
                obj = json.loads(blk)
                if isinstance(obj, list):
                    parsed_list = _filter_flaw_codes(obj, allowed_set)
                    break
                if isinstance(obj, dict):
                    arr = obj.get("flaw_codes")
                    if arr is None:
                        arr = obj.get("predicted_flaw_codes")
                    if isinstance(arr, list):
                        parsed_list = _filter_flaw_codes(arr, allowed_set)
                        break
            except json.JSONDecodeError:
                continue

    # 3. Any inline JSON array `[...]` in text (prefer last valid JSON array)
    if parsed_list is None:
        for candidate in reversed(re.findall(r"\[[^\[\]]*\]", text)):
            try:
                obj = json.loads(candidate)
                if isinstance(obj, list):
                    # Accept empty list [] or list containing strings (especially valid codes)
                    if len(obj) == 0 or any(str(x).strip().upper() in allowed_set for x in obj):
                        parsed_list = _filter_flaw_codes(obj, allowed_set)
                        break
            except json.JSONDecodeError:
                continue

    # 4. Last-resort token extraction ONLY if no JSON array was found
    if parsed_list is None:
        found: list[str] = []
        for code in PROTOCOL_AUDIT_FLAW_CODES:
            if code in allowed_set and re.search(rf"\b{re.escape(code)}\b", text):
                found.append(code)
        parsed_list = found

    reasoning = _clean_reasoning(
        text,
        (
            r"^\s*(?:\*\*)?FINAL_FLAW_CODES\s*:.*$",
            r"```(?:json)?\s*\[[\s\S]*?\]\s*```",
        ),
    )
    return parsed_list, reasoning


# ---------------------------------------------------------------------------
# Provider HTTP Clients (100% Python Stdlib)
# ---------------------------------------------------------------------------


def _http_post_json(
    url: str,
    payload: dict[str, Any],
    headers: dict[str, str],
    timeout: int = 120,
) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req_headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    }
    req_headers.update(headers)
    req = urllib.request.Request(url, data=data, method="POST", headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")[:600]
        except Exception:
            pass
        raise RuntimeError(f"HTTP {exc.code} from {url}: {err_body}") from exc


def resolve_api_key(provider: str, explicit_key: str | None) -> str:
    if explicit_key:
        return explicit_key.strip()
    for env_name in PROVIDER_ENV_KEYS.get(provider, ()):
        val = os.environ.get(env_name, "").strip()
        if val:
            return val
    if provider in ("ollama", "mock"):
        return ""
    if provider == "openai-compatible":
        return os.environ.get("API_KEY", "").strip()
    env_hint = " or ".join(PROVIDER_ENV_KEYS.get(provider, ()))
    raise ValueError(
        f"Missing API key for provider '{provider}'. Set {env_hint} or pass --api-key."
    )


def call_openai_like(
    base_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    max_tokens: int,
    timeout: int,
    extra_headers: dict[str, str] | None = None,
) -> str:
    endpoint = base_url.rstrip("/") + "/chat/completions"
    headers: dict[str, str] = {}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    if extra_headers:
        headers.update(extra_headers)

    payload: dict[str, Any] = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    try:
        resp = _http_post_json(endpoint, payload, headers, timeout=timeout)
    except RuntimeError as exc:
        msg = str(exc)
        if "max_completion_tokens" in msg or "temperature" in msg:
            retry_payload: dict[str, Any] = {
                "model": model,
                "messages": payload["messages"],
                "max_completion_tokens": max_tokens,
            }
            resp = _http_post_json(endpoint, retry_payload, headers, timeout=timeout)
        else:
            raise

    choices = resp.get("choices") or []
    if not choices:
        raise RuntimeError(f"Empty choices returned from {endpoint}: {resp}")
    message = choices[0].get("message") or {}
    content = message.get("content", "")
    if isinstance(content, list):
        parts = [str(p.get("text", "")) for p in content if isinstance(p, dict)]
        return "\n".join(parts).strip()
    return str(content or "").strip()


def call_anthropic(
    base_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    max_tokens: int,
    timeout: int,
) -> str:
    endpoint = base_url.rstrip("/") + "/messages"
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
    }
    payload = {
        "model": model,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "system": system_prompt,
        "messages": [{"role": "user", "content": user_prompt}],
    }
    resp = _http_post_json(endpoint, payload, headers, timeout=timeout)
    blocks = resp.get("content") or []
    texts = [
        str(b.get("text", ""))
        for b in blocks
        if isinstance(b, dict) and b.get("type") == "text"
    ]
    return "\n".join(texts).strip()


def call_gemini(
    base_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    max_tokens: int,
    timeout: int,
) -> str:
    clean_model = model.removeprefix("models/")
    endpoint = f"{base_url.rstrip('/')}/models/{clean_model}:generateContent"
    headers = {"x-goog-api-key": api_key}
    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_tokens,
        },
    }
    resp = _http_post_json(endpoint, payload, headers, timeout=timeout)
    candidates = resp.get("candidates") or []
    if not candidates:
        raise RuntimeError(f"Empty candidates returned from Gemini: {resp}")
    parts = (candidates[0].get("content") or {}).get("parts") or []
    texts = [str(p.get("text", "")) for p in parts if isinstance(p, dict) and "text" in p]
    return "\n".join(texts).strip()


def call_mock(item: dict[str, Any], mode: str, idx: int) -> str:
    """Deterministic offline mock responder exercising full prompt -> parser pipeline."""
    if mode == "mcq":
        kws = item.get("rubric_keywords") or ["mechanistic pathway", "translational evidence"]
        ans = str(item.get("answer") or VALID_CHOICES[idx % len(VALID_CHOICES)])
        choice = ans if (idx % 2 == 0) else VALID_CHOICES[(VALID_CHOICES.index(ans) + 1) % len(VALID_CHOICES)]
        reasoning = (
            f"Offline mock translational synthesis citing {', '.join(str(k) for k in kws[:3])}."
        )
        return f"{reasoning}\n\nFINAL_CHOICE: {choice}"

    if mode == "open":
        kws = item.get("rubric_keywords") or ["quantitative calculation"]
        exp = str(item.get("expected_answer") or "0")
        val = exp if (idx % 2 == 0) else "MOCK_WRONG_VALUE"
        reasoning = f"Offline mock derivation grounded in {', '.join(str(k) for k in kws[:3])}."
        return f"{reasoning}\n\nFINAL_ANSWER: {val}"

    if mode == "protocol_audit":
        expected = list(item.get("expected_flaw_codes") or [])
        if item.get("is_clean_control"):
            return (
                "Protocol design, inclusion criteria, washout, and regulatory projections are aligned.\n\n"
                "FINAL_FLAW_CODES: []"
            )
        chosen = expected if (idx % 2 == 0) else expected[: max(0, len(expected) - 1)]
        return (
            f"Offline mock protocol audit identified {len(chosen)} embedded translational flaw(s).\n\n"
            f"FINAL_FLAW_CODES: {json.dumps(chosen)}"
        )

    raise ValueError(f"Unsupported mock mode: {mode}")


def query_model(
    provider: str,
    model: str,
    base_url: str,
    api_key: str,
    user_prompt: str,
    temperature: float,
    max_tokens: int,
    timeout: int,
    item: dict[str, Any],
    mode: str,
    idx: int,
) -> str:
    if provider == "mock":
        return call_mock(item=item, mode=mode, idx=idx)
    if provider == "openai":
        return call_openai_like(
            base_url=base_url,
            api_key=api_key,
            model=model,
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
        )
    if provider == "openrouter":
        return call_openai_like(
            base_url=base_url,
            api_key=api_key,
            model=model,
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
            extra_headers={
                "HTTP-Referer": "https://atlas.rare-disease-atlas.workers.dev/benchmarks/rare-tx-bench.html",
                "X-Title": "RareTxBench-v2.0",
            },
        )
    if provider in ("ollama", "openai-compatible"):
        return call_openai_like(
            base_url=base_url,
            api_key=api_key,
            model=model,
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
        )
    if provider == "anthropic":
        return call_anthropic(
            base_url=base_url,
            api_key=api_key,
            model=model,
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
        )
    if provider == "gemini":
        return call_gemini(
            base_url=base_url,
            api_key=api_key,
            model=model,
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
        )
    raise ValueError(f"Unsupported provider: {provider}")


# ---------------------------------------------------------------------------
# Local & Remote Grading
# ---------------------------------------------------------------------------


def try_local_score(
    track: str,
    items: list[dict[str, Any]],
    predictions: list[dict[str, Any]],
) -> dict[str, Any] | None:
    here = Path(__file__).resolve().parent
    eval_path = here / "evaluate_rare_tx.py"
    if not eval_path.is_file():
        return None
    if str(here) not in sys.path:
        sys.path.insert(0, str(here))
    import evaluate_rare_tx as ert  # type: ignore

    spec = TRACK_SPECS[track]
    mode = spec["mode"]
    if mode == "mcq":
        return ert.score_predictions(items, predictions, track_filter=spec["eval_track"])
    if mode == "open":
        return ert.score_open_frontier(items, predictions, label=spec["eval_track"])
    if mode == "protocol_audit":
        return ert.score_protocol_audit(items, predictions)
    return None


def submit_to_api(
    track: str,
    model_name: str,
    predictions: list[dict[str, Any]],
    publish: bool,
    timeout: int = 60,
) -> dict[str, Any]:
    api_benchmark = TRACK_SPECS[track]["api_benchmark"]
    payload = {
        "benchmark": api_benchmark,
        "model_name": model_name,
        "publish_to_leaderboard": bool(publish),
        "predictions": predictions,
    }
    return _http_post_json(GRADE_API_URL, payload, headers={}, timeout=timeout)


def evaluate_track(
    provider: str,
    model: str,
    track: str,
    base_url: str,
    api_key: str,
    limit: int | None = None,
    temperature: float = 0.0,
    max_tokens: int = 1024,
    timeout: int = 120,
    delay: float = 0.0,
    quiet: bool = False,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], str]:
    items, source = load_track_items(track, timeout=min(timeout, 30))
    if limit is not None and limit > 0:
        items = items[:limit]

    mode = TRACK_SPECS[track]["mode"]
    predictions: list[dict[str, Any]] = []

    if not quiet:
        print(
            f"[run_eval] Track={track} ({len(items)} items from {source}) | "
            f"Provider={provider} | Model={model}",
            file=sys.stderr,
        )

    for idx, item in enumerate(items):
        prompt = build_prompt(item, mode)
        raw = query_model(
            provider=provider,
            model=model,
            base_url=base_url,
            api_key=api_key,
            user_prompt=prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
            item=item,
            mode=mode,
            idx=idx,
        )

        iid = str(item["id"]).strip()
        if mode == "mcq":
            choice, reasoning = parse_mcq_response(raw)
            predictions.append({"id": iid, "choice": choice, "reasoning": reasoning})
        elif mode == "open":
            answer, reasoning = parse_open_response(raw)
            predictions.append({"id": iid, "answer": answer, "reasoning": reasoning})
        elif mode == "protocol_audit":
            allowed = item.get("allowed_flaw_codes") or list(PROTOCOL_AUDIT_FLAW_CODES)
            flaw_codes, reasoning = parse_protocol_audit_response(raw, allowed)
            predictions.append({"id": iid, "flaw_codes": flaw_codes, "reasoning": reasoning})

        if not quiet:
            print(f"[run_eval]   [{idx + 1}/{len(items)}] {iid} done", file=sys.stderr)
        if delay > 0 and idx + 1 < len(items):
            time.sleep(delay)

    return items, predictions, source


# ---------------------------------------------------------------------------
# Offline Self-Test Suite
# ---------------------------------------------------------------------------


def run_self_test() -> None:
    print("[self-test] Verifying response parsers ...")
    c1, r1 = parse_mcq_response("AIMF responds to steroids.\n\nFINAL_CHOICE: D")
    assert c1 == "D" and "AIMF" in r1, (c1, r1)
    c2, _ = parse_mcq_response("Reasoning...\n**Answer:** (B)")
    assert c2 == "B", c2
    c3, _ = parse_mcq_response('{"choice": "F", "note": "ok"}')
    assert c3 == "F", c3

    a1, ar1 = parse_open_response("MIPSS70+ v2.0 sums to 13.\nFINAL_ANSWER: `13`")
    assert a1 == "13" and "MIPSS70+" in ar1, (a1, ar1)
    a2, _ = parse_open_response("Distance computed.\nFINAL_ANSWER: 3.76.")
    assert a2 == "3.76", a2

    f1, fr1 = parse_protocol_audit_response(
        'Found rebound and PRV traps.\nFINAL_FLAW_CODES: ["WASHOUT_REBOUND", "PRV_STATUTORY_INELIGIBILITY", "FAKE_CODE"]'
    )
    assert f1 == ["WASHOUT_REBOUND", "PRV_STATUTORY_INELIGIBILITY"], (f1, fr1)
    f2, _ = parse_protocol_audit_response(
        "No WASHOUT_REBOUND or SURROGATE_ENDPOINT_TRAP detected in this clean control.\n```json\n[]\n```"
    )
    assert f2 == [], f"Clean control must return empty list, got {f2}"

    print("[self-test] Verifying blind prompt generation & offline mock scoring across 3 suites ...")
    for track_name in ("mcq", "open_frontier", "protocol_audit"):
        items, preds, src = evaluate_track(
            provider="mock",
            model="mock-offline-v2",
            track=track_name,
            base_url="",
            api_key="",
            quiet=True,
        )
        # Ensure blind prompt does not leak ground-truth explanation
        sample_prompt = build_prompt(items[0], TRACK_SPECS[track_name]["mode"])
        if items[0].get("explanation"):
            assert str(items[0]["explanation"]) not in sample_prompt, "Leakage detected!"

        report = try_local_score(track_name, items, preds)
        assert report is not None, "evaluate_rare_tx.py must be importable for --self-test"
        assert report["graded_count"] == len(items), report

        if track_name == "mcq":
            assert report["overall_accuracy_pct"] == 50.0, report
            print(
                f"[self-test]   mcq ({len(items)} items from {Path(src).name}): "
                f"acc={report['overall_accuracy_pct']}%, CTER={report['cter_pct']}%"
            )
        elif track_name == "open_frontier":
            assert report["overall_accuracy_pct"] == 50.0, report
            print(
                f"[self-test]   open_frontier ({len(items)} items from {Path(src).name}): "
                f"acc={report['overall_accuracy_pct']}%, CTER={report['cter_pct']}%"
            )
        elif track_name == "protocol_audit":
            assert report["clean_control_fp_rate_pct"] == 0.0, report
            assert report["exact_set_match_pct"] is not None and report["exact_set_match_pct"] >= 50.0, report
            print(
                f"[self-test]   protocol_audit ({len(items)} items from {Path(src).name}): "
                f"EM={report['exact_set_match_pct']}%, F1={report['micro_f1_pct']}%, "
                f"Clean-FP={report['clean_control_fp_rate_pct']}%"
            )

    print("[self-test] PASS — run_eval.py verified offline across mcq, open_frontier, and protocol_audit.")


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="RareTxBench-v2.0 1-Command Universal Evaluator (Python stdlib only, zero pip installs)."
    )
    parser.add_argument(
        "--provider",
        choices=("openai", "anthropic", "gemini", "openrouter", "ollama", "openai-compatible", "mock"),
        default=None,
        help="Model API provider or offline mock.",
    )
    parser.add_argument(
        "--base-url",
        type=str,
        default=None,
        help="Optional custom API base URL (required for --provider openai-compatible unless OPENAI_BASE_URL is set).",
    )
    parser.add_argument(
        "--api-key",
        type=str,
        default=None,
        help="Optional API key (defaults to provider environment variable).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Model identifier (e.g. gpt-4o, claude-sonnet-4-5, gemini-2.5-pro, qwen2.5:32b).",
    )
    parser.add_argument(
        "--model-name",
        type=str,
        default=None,
        help="Optional display name for remote grading / leaderboard submission (defaults to --model).",
    )
    parser.add_argument(
        "--track",
        choices=tuple(TRACK_SPECS.keys()),
        default="mcq",
        help="Evaluation track to run (default: mcq).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional maximum number of items to evaluate (useful for quick smoke tests).",
    )
    parser.add_argument(
        "--output-preds",
        type=Path,
        default=None,
        help="Optional path to save generated predictions as JSONL.",
    )
    parser.add_argument(
        "--output-report",
        type=Path,
        default=None,
        help="Optional path to save JSON evaluation report.",
    )
    parser.add_argument(
        "--submit",
        action="store_true",
        help="POST predictions to Rare Disease Atlas grading API with publish_to_leaderboard=true.",
    )
    parser.add_argument(
        "--grade-only",
        action="store_true",
        help="POST predictions to Rare Disease Atlas grading API with publish_to_leaderboard=false.",
    )
    parser.add_argument("--temperature", type=float, default=0.0, help="Sampling temperature (default: 0.0).")
    parser.add_argument("--max-tokens", type=int, default=1024, help="Maximum completion tokens (default: 1024).")
    parser.add_argument("--timeout", type=int, default=120, help="HTTP timeout in seconds (default: 120).")
    parser.add_argument("--delay", type=float, default=0.0, help="Optional delay in seconds between API calls.")
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run offline self-test with --provider mock across mcq, open_frontier, and protocol_audit.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.self_test:
        run_self_test()
        return 0

    if not args.provider:
        parser.error("Provide --provider <provider> or --self-test.")
    if not args.model:
        if args.provider == "mock":
            args.model = "mock-offline-v2"
        else:
            parser.error("--model is required.")
    if args.submit and args.grade_only:
        parser.error("Use either --submit or --grade-only, not both.")

    base_url = (args.base_url or "").strip() or DEFAULT_BASE_URLS[args.provider]
    if args.provider == "openai-compatible" and not base_url:
        base_url = os.environ.get("OPENAI_BASE_URL", "").strip()
        if not base_url:
            parser.error("--base-url (or OPENAI_BASE_URL) is required for --provider openai-compatible.")

    api_key = resolve_api_key(args.provider, args.api_key)

    items, predictions, _source = evaluate_track(
        provider=args.provider,
        model=args.model,
        track=args.track,
        base_url=base_url,
        api_key=api_key,
        limit=args.limit,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        timeout=args.timeout,
        delay=args.delay,
    )

    if args.output_preds:
        args.output_preds.parent.mkdir(parents=True, exist_ok=True)
        with args.output_preds.open("w", encoding="utf-8") as fh:
            for row in predictions:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"[run_eval] Wrote {len(predictions)} predictions to {args.output_preds}", file=sys.stderr)

    report: dict[str, Any] = {}
    local_report = try_local_score(args.track, items, predictions)
    if local_report is not None:
        report["local_score"] = local_report

    if args.submit or args.grade_only:
        display_name = args.model_name or args.model
        remote_report = submit_to_api(
            track=args.track,
            model_name=display_name,
            predictions=predictions,
            publish=bool(args.submit),
            timeout=min(args.timeout, 60),
        )
        report["remote_grade"] = remote_report

    if not report:
        report = {
            "track": args.track,
            "provider": args.provider,
            "model": args.model,
            "predictions_generated": len(predictions),
            "note": "Pass --grade-only or --submit to grade remotely, or run alongside evaluate_rare_tx.py for local scoring.",
        }

    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    print(rendered)
    if args.output_report:
        args.output_report.parent.mkdir(parents=True, exist_ok=True)
        args.output_report.write_text(rendered + "\n", encoding="utf-8")

    return 0


if __name__ == "__main__":
    sys.exit(main())
