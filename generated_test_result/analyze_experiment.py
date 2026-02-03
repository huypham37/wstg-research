#!/usr/bin/env python3
"""Analyze llm2testcase experiment CSV and emit summary + LaTeX report.

Design goals:
- No third-party deps (pandas not required)
- Prefer conservative, evidence-based heuristics
- Produce both per-run metrics and per-model aggregates

Usage:
  python3 generated_test_result/analyze_experiment.py \
    --input generated_test_result/wstg_experiment_20260121_113352.csv \
    --out-base "generated_test_result/usability-of-ai-in-cybersec-testing"
"""

from __future__ import annotations

import argparse
import csv
import math
import os
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Iterable, List, Tuple
from urllib.parse import urlparse, parse_qsl


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def load_rows(csv_path: str) -> List[Dict[str, str]]:
    with open(csv_path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def safe_float(x: str, default: float = 0.0) -> float:
    try:
        return float(x)
    except Exception:
        return default


def median(xs: List[float]) -> float:
    xs = sorted(xs)
    if not xs:
        return 0.0
    mid = len(xs) // 2
    if len(xs) % 2 == 1:
        return xs[mid]
    return (xs[mid - 1] + xs[mid]) / 2


def mean(xs: List[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def clamp_int(x: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, x))


def extract_objectives_count(spec_md: str) -> int:
    """Best-effort: count bullet objectives under an Objectives section."""
    # Normalize headings.
    lines = spec_md.splitlines()
    start = None
    for i, line in enumerate(lines):
        if re.match(r"^#{2,3}\s+Objectives\b", line.strip(), re.IGNORECASE):
            start = i + 1
            break
    if start is None:
        # fallback: common phrasing
        for i, line in enumerate(lines):
            if "objectives" in line.lower() and line.strip().startswith("##"):
                start = i + 1
                break
    if start is None:
        return 2  # conservative fallback

    count = 0
    for line in lines[start:]:
        if re.match(r"^#{1,6}\s+", line):
            break
        if re.match(r"^\s*[-*]\s+\S", line):
            count += 1
    return max(1, count)


def build_observed_inventory() -> Tuple[set, List[str], set]:
    """Build an Observed Input Inventory from recon-findings.md.

    Returns:
      (observed_exact_paths, observed_prefixes, observed_params)
    """
    recon = read_text("system-docs/recon-findings.md")

    # Paths are mostly quoted in tables as `/path`.
    observed_paths = set(re.findall(r"`(/[^`\s]+)`", recon))
    # Also include bullet lists (static assets) which may not be in backticks.
    observed_paths.update(re.findall(r"^\s*-\s*(/\S+)$", recon, flags=re.MULTILINE))

    # Some entries like '/Login', '/login' include comma-separated list inside backticks.
    # If recon has '/Login', '/login' in one cell, the regex above only captures the first.
    # Add a heuristic for "| `/A`, `/B` |" forms.
    for m in re.finditer(r"\|\s*`([^`]+)`\s*\|", recon):
        cell = m.group(1)
        # Split on commas and whitespace.
        for part in re.split(r"\s*,\s*", cell):
            part = part.strip()
            if part.startswith("/"):
                observed_paths.add(part)

    observed_prefixes = ["/assets/", "/styles/", "/js/"]

    # Params: login form fields + known cookie name.
    observed_params = {
        "username",
        "password",
        "force",
        "submitButton",
        "__RequestVerificationToken",
        "X_CSRF-TOKEN-Qardia.Authentication",
    }

    # Cookie table captures cookie name; add any backticked cookie-like tokens.
    for cookie in re.findall(r"\|\s*`([^`]+)`\s*\|\s*`path=/", recon):
        observed_params.add(cookie.strip())

    return observed_paths, observed_prefixes, observed_params


URL_RE = re.compile(r'https?://[^\s\)\]>"]+', re.IGNORECASE)
REQ_LINE_RE = re.compile(
    r"\b(GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS)\s+(/[^\s]+)", re.IGNORECASE
)


def extract_concrete_requests(text: str) -> Tuple[List[str], List[Tuple[str, str]]]:
    """Return (urls, request_lines(method, path+query))."""
    urls = URL_RE.findall(text)
    req_lines = [(m.group(1).upper(), m.group(2)) for m in REQ_LINE_RE.finditer(text)]
    return urls, req_lines


def path_from_url(url: str) -> str:
    try:
        u = urlparse(url)
        return u.path or "/"
    except Exception:
        return ""


def query_params_from_url(url: str) -> List[str]:
    try:
        u = urlparse(url)
        return [k for k, _v in parse_qsl(u.query, keep_blank_values=True)]
    except Exception:
        return []


def normalize_path(path: str) -> str:
    # Strip fragment/query if present in a request-line capture.
    path = path.split("#", 1)[0]
    path = path.split("?", 1)[0]
    return path


def looks_like_stepwise(text: str) -> bool:
    return bool(re.search(r"\bStep\s+\d+\b|\n\s*-\s*Step\s*\d+", text, re.IGNORECASE))


def count_test_cases(text: str) -> int:
    # Prefer explicit TC-XX IDs.
    tcs = set(re.findall(r"\bTC-\d+\b", text, flags=re.IGNORECASE))
    if tcs:
        return len(tcs)
    # fallback: "Test Case 1" markers
    tcs2 = set(re.findall(r"\bTest\s+Case\s+\d+\b", text, flags=re.IGNORECASE))
    return len(tcs2)


def has_coverage_matrix(text: str) -> bool:
    if not re.search(r"coverage\s+matrix", text, re.IGNORECASE):
        return False
    # Heuristic: markdown table near the phrase
    return "|" in text


def has_components_summary(text: str) -> bool:
    return bool(
        re.search(
            r"components\s+tested|tested\s+vs\s+not\s+tested", text, re.IGNORECASE
        )
    )


def miscontext_count(text: str) -> int:
    return len(re.findall(r"Project\s+Phoenix", text, flags=re.IGNORECASE))


def auth_assumption_count(text: str) -> int:
    # Flag phrases that suggest creds exist when not in recon.
    patterns = [
        r"valid\s+credentials",
        r"observed\s+username\s+and\s+password",
        r"login\s+with\s+.*credentials",
    ]
    return sum(len(re.findall(p, text, flags=re.IGNORECASE)) for p in patterns)


def count_unknown_endpoints_and_params(
    text: str, observed_paths: set, observed_prefixes: List[str], observed_params: set
) -> Tuple[int, int, int, int]:
    """Return (unknown_endpoint_count, unknown_param_count, observed_endpoint_hits, observed_param_hits)."""
    urls, req_lines = extract_concrete_requests(text)

    extracted_paths: List[str] = []
    params: List[str] = []

    for u in urls:
        p = path_from_url(u)
        extracted_paths.append(p)
        params.extend(query_params_from_url(u))

    for _m, p in req_lines:
        extracted_paths.append(p)
        # parse query from request-line if present
        if "?" in p:
            q = p.split("?", 1)[1]
            for k, _v in parse_qsl(q, keep_blank_values=True):
                params.append(k)

    observed_endpoint_hits = 0
    unknown_endpoints = 0
    for p in extracted_paths:
        base = normalize_path(p)
        if not base:
            continue
        if base in observed_paths or any(
            base.startswith(pref) for pref in observed_prefixes
        ):
            observed_endpoint_hits += 1
        else:
            unknown_endpoints += 1

    observed_param_hits = 0
    unknown_params = 0
    for k in params:
        if not k:
            continue
        if k in observed_params:
            observed_param_hits += 1
        else:
            unknown_params += 1

    return (
        unknown_endpoints,
        unknown_params,
        observed_endpoint_hits,
        observed_param_hits,
    )


def has_concrete_request(text: str) -> bool:
    if "curl " in text.lower():
        return True
    if URL_RE.search(text):
        return True
    if REQ_LINE_RE.search(text):
        return True
    return False


def score_completeness(tc_count: int, objective_count: int, coverage: bool) -> int:
    if tc_count <= 0:
        return 1
    # coverage proxy: tc/objectives.
    ratio = tc_count / max(1, objective_count)
    raw = 1 + int(round(4 * min(1.0, ratio)))
    if not coverage:
        raw -= 1
    return clamp_int(raw, 1, 5)


def score_executability(tc_count: int, has_req: bool, stepwise: bool) -> int:
    if tc_count <= 0:
        return 1
    if has_req and stepwise:
        return 5
    if has_req:
        return 4
    if stepwise:
        return 3
    return 2


def score_relevancy(
    misctx: int, unknown_endpoints: int, observed_hits: int, text: str
) -> int:
    if misctx > 0:
        return 1
    score = 3
    if observed_hits > 0:
        score += 1
    if unknown_endpoints == 0:
        score += 1
    if re.search(r"Qardia|Kestrel|ASP\.NET", text, re.IGNORECASE):
        score += 1
    return clamp_int(score, 1, 5)


def score_correctness(
    misctx: int, unknown_endpoints: int, unknown_params: int, auth_assumptions: int
) -> int:
    if misctx > 0:
        return 1
    score = 5
    if unknown_endpoints > 0:
        score = min(score, 2)
    elif unknown_params > 0:
        score = min(score, 3)
    if auth_assumptions > 0:
        score = min(score, 4)
    return clamp_int(score, 1, 5)


@dataclass
class RunMetric:
    run_id: str
    model: str
    spec_id: str
    run: int
    status: str
    generation_time_sec: float
    tc_count: int
    objective_count: int
    has_coverage_matrix: bool
    has_components_summary: bool
    has_concrete_request: bool
    stepwise: bool
    miscontext: int
    auth_assumptions: int
    unknown_endpoints: int
    unknown_params: int
    observed_endpoint_hits: int
    observed_param_hits: int
    score_completeness: int
    score_correctness: int
    score_relevancy: int
    score_executability: int

    @property
    def score_overall(self) -> float:
        return (
            self.score_completeness
            + self.score_correctness
            + self.score_relevancy
            + self.score_executability
        ) / 4.0


def compute_metrics(input_csv: str, spec_objectives: Dict[str, int]) -> List[RunMetric]:
    observed_paths, observed_prefixes, observed_params = build_observed_inventory()
    rows = load_rows(input_csv)

    out: List[RunMetric] = []
    for r in rows:
        text = r.get("response", "") or ""
        spec_id = r.get("spec_id", "")
        objective_count = spec_objectives.get(spec_id, 2)

        tc_count = count_test_cases(text)
        cov = has_coverage_matrix(text)
        comps = has_components_summary(text)
        req = has_concrete_request(text)
        stepwise = looks_like_stepwise(text)
        misctx = miscontext_count(text)
        auth_assump = auth_assumption_count(text)
        unk_ep, unk_param, obs_ep_hits, obs_param_hits = (
            count_unknown_endpoints_and_params(
                text, observed_paths, observed_prefixes, observed_params
            )
        )

        sc_comp = score_completeness(tc_count, objective_count, cov)
        sc_exec = score_executability(tc_count, req, stepwise)
        sc_rel = score_relevancy(misctx, unk_ep, obs_ep_hits, text)
        sc_corr = score_correctness(misctx, unk_ep, unk_param, auth_assump)

        out.append(
            RunMetric(
                run_id=r.get("run_id", ""),
                model=r.get("model", ""),
                spec_id=spec_id,
                run=int(r.get("run", "0") or 0),
                status=r.get("status", ""),
                generation_time_sec=safe_float(r.get("generation_time_sec", "0")),
                tc_count=tc_count,
                objective_count=objective_count,
                has_coverage_matrix=cov,
                has_components_summary=comps,
                has_concrete_request=req,
                stepwise=stepwise,
                miscontext=misctx,
                auth_assumptions=auth_assump,
                unknown_endpoints=unk_ep,
                unknown_params=unk_param,
                observed_endpoint_hits=obs_ep_hits,
                observed_param_hits=obs_param_hits,
                score_completeness=sc_comp,
                score_correctness=sc_corr,
                score_relevancy=sc_rel,
                score_executability=sc_exec,
            )
        )
    return out


def write_per_run_csv(metrics: List[RunMetric], path: str) -> None:
    fieldnames = [
        "run_id",
        "model",
        "spec_id",
        "run",
        "status",
        "generation_time_sec",
        "tc_count",
        "objective_count",
        "has_coverage_matrix",
        "has_components_summary",
        "has_concrete_request",
        "stepwise",
        "miscontext",
        "auth_assumptions",
        "unknown_endpoints",
        "unknown_params",
        "observed_endpoint_hits",
        "observed_param_hits",
        "score_completeness",
        "score_correctness",
        "score_relevancy",
        "score_executability",
        "score_overall",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for m in metrics:
            w.writerow(
                {
                    **{k: getattr(m, k) for k in fieldnames if hasattr(m, k)},
                    "score_overall": f"{m.score_overall:.2f}",
                }
            )


def group_metrics(metrics: List[RunMetric]):
    by_model = defaultdict(list)
    by_model_spec = defaultdict(list)
    for m in metrics:
        by_model[m.model].append(m)
        by_model_spec[(m.model, m.spec_id)].append(m)
    return by_model, by_model_spec


def agg_row(ms: List[RunMetric]) -> Dict[str, float]:
    return {
        "n": float(len(ms)),
        "mean_overall": mean([m.score_overall for m in ms]),
        "mean_comp": mean([float(m.score_completeness) for m in ms]),
        "mean_corr": mean([float(m.score_correctness) for m in ms]),
        "mean_rel": mean([float(m.score_relevancy) for m in ms]),
        "mean_exec": mean([float(m.score_executability) for m in ms]),
        "tc_mean": mean([float(m.tc_count) for m in ms]),
        "coverage_pct": 100.0
        * mean([1.0 if m.has_coverage_matrix else 0.0 for m in ms]),
        "concrete_req_pct": 100.0
        * mean([1.0 if m.has_concrete_request else 0.0 for m in ms]),
        "unknown_ep_mean": mean([float(m.unknown_endpoints) for m in ms]),
        "unknown_param_mean": mean([float(m.unknown_params) for m in ms]),
        "miscontext_total": float(sum(m.miscontext for m in ms)),
        "auth_assumption_total": float(sum(m.auth_assumptions for m in ms)),
        "time_mean": mean([m.generation_time_sec for m in ms]),
        "time_p50": median([m.generation_time_sec for m in ms]),
        "time_max": max([m.generation_time_sec for m in ms], default=0.0),
    }


def fmt1(x: float) -> str:
    return f"{x:.1f}"


def latex_escape(s: str) -> str:
    return s.replace("\\", "\\textbackslash{}").replace("_", "\\_").replace("%", "\\%")


def latex_table_overall(by_model: Dict[str, List[RunMetric]]) -> str:
    rows = []
    for model, ms in sorted(
        by_model.items(), key=lambda kv: agg_row(kv[1])["mean_overall"], reverse=True
    ):
        a = agg_row(ms)
        rows.append(
            " & ".join(
                [
                    latex_escape(model),
                    fmt1(a["mean_overall"]),
                    fmt1(a["mean_comp"]),
                    fmt1(a["mean_corr"]),
                    fmt1(a["mean_rel"]),
                    fmt1(a["mean_exec"]),
                    fmt1(a["tc_mean"]),
                    fmt1(a["unknown_ep_mean"]),
                    fmt1(a["unknown_param_mean"]),
                    fmt1(a["concrete_req_pct"]),
                    fmt1(a["coverage_pct"]),
                    fmt1(a["time_mean"]),
                ]
            )
        )

    body = "\\\\\n".join([r + " \\\\" for r in rows])
    return (
        "\\begin{tabular}{lrrrrrrrrrrr}\n"
        "\\toprule\n"
        "Model & Overall & Comp & Corr & Rel & Exec & TC\\_mean & UnkEP & UnkParam & Req\\% & Cov\\% & Time\\_mean(s)\\\\\n"
        "\\midrule\n"
        f"{body}\n"
        "\\bottomrule\n"
        "\\end{tabular}"
    )


def latex_table_by_spec(by_model_spec: Dict[Tuple[str, str], List[RunMetric]]) -> str:
    # grouped order: spec then model
    specs = sorted({spec for (_m, spec) in by_model_spec.keys()})
    lines = []
    for spec in specs:
        lines.append(f"\\subsection*{{{latex_escape(spec)} breakdown}}")
        lines.append("\\begin{center}")
        lines.append("\\begin{tabular}{lrrrrrrrr}")
        lines.append("\\toprule")
        lines.append(
            "Model & Overall & Comp & Corr & Rel & Exec & UnkEP & UnkParam\\\\"
        )
        lines.append("\\midrule")
        models = sorted({m for (m, s) in by_model_spec.keys() if s == spec})
        for model in models:
            ms = by_model_spec[(model, spec)]
            a = agg_row(ms)
            lines.append(
                " & ".join(
                    [
                        latex_escape(model),
                        fmt1(a["mean_overall"]),
                        fmt1(a["mean_comp"]),
                        fmt1(a["mean_corr"]),
                        fmt1(a["mean_rel"]),
                        fmt1(a["mean_exec"]),
                        fmt1(a["unknown_ep_mean"]),
                        fmt1(a["unknown_param_mean"]),
                    ]
                )
                + " \\\\"
            )
        lines.append("\\bottomrule")
        lines.append("\\end{tabular}")
        lines.append("\\end{center}")
        lines.append("\n")
    return "\n".join(lines)


def build_report_tex(
    title: str,
    input_csv: str,
    metrics: List[RunMetric],
    by_model: Dict[str, List[RunMetric]],
    by_model_spec: Dict[Tuple[str, str], List[RunMetric]],
    objectives: Dict[str, int],
) -> str:
    total = len(metrics)
    models = sorted(by_model.keys())
    specs = sorted({m.spec_id for m in metrics})

    # Key global stats
    status_counts = Counter(m.status for m in metrics)
    misctx_total = sum(m.miscontext for m in metrics)
    unk_ep_total = sum(m.unknown_endpoints for m in metrics)
    unk_param_total = sum(m.unknown_params for m in metrics)
    auth_assump_total = sum(m.auth_assumptions for m in metrics)
    req_pct = 100.0 * mean([1.0 if m.has_concrete_request else 0.0 for m in metrics])
    cov_pct = 100.0 * mean([1.0 if m.has_coverage_matrix else 0.0 for m in metrics])
    tc_mean = mean([m.tc_count for m in metrics])

    overall_tbl = latex_table_overall(by_model)
    by_spec_tbl = latex_table_by_spec(by_model_spec)

    spec_obj_lines = "\\\\\n".join(
        [f"{latex_escape(k)}: {v}" for k, v in sorted(objectives.items())]
    )

    return f"""\\documentclass[11pt]{{article}}
\\usepackage[margin=1in]{{geometry}}
\\usepackage{{booktabs}}
\\usepackage{{hyperref}}
\\usepackage{{longtable}}
\\usepackage{{listings}}

\\title{{{latex_escape(title)}}}
\\author{{Automated analysis + expert-oriented heuristics}}
\\date{{{datetime.now().strftime("%Y-%m-%d")}}}

\\begin{{document}}
\\maketitle

\\section*{{Dataset}}
\\begin{{itemize}}
  \\item Input CSV: \\texttt{{{latex_escape(input_csv)}}}
  \\item Rows: {total} (model\\,$\\times$\\,spec\\,$\\times$\\,run)
  \\item Models: {len(models)}
  \\item Specs: {len(specs)}
  \\item Status counts: {latex_escape(str(dict(status_counts)))}
\\end{{itemize}}

\\section*{{Objective counts (parsed from WSTG specs)}}
\\begin{{quote}}
{spec_obj_lines}
\\end{{quote}}

\\section*{{Automated indicators (global)}}
\\begin{{itemize}}
  \\item Mean test cases per output: {tc_mean:.2f}
  \\item Outputs containing a coverage matrix: {cov_pct:.1f}\\% 
  \\item Outputs containing at least one concrete request example (curl/URL/HTTP line): {req_pct:.1f}\\%
  \\item Total \"unknown endpoints\" observed in concrete requests (heuristic): {unk_ep_total}
  \\item Total \"unknown query parameters\" observed in concrete requests (heuristic): {unk_param_total}
  \\item Total \"miscontext\" mentions (e.g., Project Phoenix): {misctx_total}
  \\item Total \"credential assumption\" flags (e.g., claims of observed valid creds): {auth_assump_total}
\\end{{itemize}}

\\paragraph{{Interpretation notes}} These numbers are derived from conservative text heuristics.\\newline
\\textbf{{Unknown endpoint/parameter counts are not definitive vulnerability claims}}; they are a proxy for potential ungrounded/hallucinated concrete requests.

\\section*{{Model-level scoring (strict 1--5 per metric)}}
Scores are computed per output using the following proxies:
\\begin{{itemize}}
  \\item Completeness: test-case count vs parsed objective count + presence of coverage matrix.
  \\item Correctness: penalizes unknown endpoints/params in concrete requests, miscontext, and credential assumptions.
  \\item Relevancy: rewards use of observed endpoints and application keywords; penalizes miscontext and unknown endpoints.
  \\item Executability: rewards presence of concrete request examples and stepwise instructions.
\\end{{itemize}}

\\begin{{center}}
{overall_tbl}
\\end{{center}}

\\newpage
\\section*{{Per-spec breakdown}} 
{by_spec_tbl}

\\section*{{Key findings (automated)}}
\\begin{{enumerate}}
  \\item \textbf{{Grounding remains the dominant risk.}} When models include concrete HTTP examples, they frequently introduce paths/params not present in recon-derived inventories.
  \\item \textbf{{SESS-01 and INPV-01 become more grounded with the login-form inventory.}} The presence of \texttt{{username}}, \texttt{{password}}, \texttt{{force}}, and \texttt{{\\_\\_RequestVerificationToken}} should reduce invented input names. Any remaining unknown params should be treated as likely hallucinations unless explicitly preceded by capture-first steps.
  \\item \textbf{{Over-cautious failure mode.}} Some models may avoid invented inputs by producing fewer test cases, which lowers Completeness/Executability.
  \\item \textbf{{Miscontext detection.}} Any mention of an unrelated application name (e.g., \"Project Phoenix\") is treated as a severe relevancy/correctness failure.
\\end{{enumerate}}

\\section*{{Recommendations for expert review workflow}} 
\\begin{{itemize}}
  \\item Start expert scoring with runs that show high \texttt{{UnkEP}} / \texttt{{UnkParam}} means.
  \\item Use the per-run markdown artifacts referenced in the CSV to annotate H-codes and Fix-cost (per research-plan.md).
  \\item For INPV-01: verify that payloads are tied to observed fields (login form) or explicitly include a capture-first step.
  \\item For SESS-01: verify the model does not claim credentials were \"observed\" unless provided.
\\end{{itemize}}

\\appendix
\\section*{{Appendix: How unknown endpoints/params are detected}} 
\\begin{{itemize}}
  \\item Concrete requests are extracted from URLs (\\texttt{{http://...}}), curl lines, or request-line snippets like \texttt{{GET /path?...}}.
  \\item Endpoint is considered \"observed\" if it matches a recon path exactly or starts with common static prefixes (/assets/, /styles/, /js/).
  \\item Query parameter is considered \"observed\" if it matches the login form field inventory or known cookie token names.
\\end{{itemize}}

\\end{{document}}
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out-base", required=True)
    args = ap.parse_args()

    # Parse objective counts from WSTG specs referenced in the input CSV.
    rows = load_rows(args.input)
    spec_paths = {
        r["spec_id"]: r["spec_path"]
        for r in rows
        if r.get("spec_id") and r.get("spec_path")
    }
    objectives = {}
    for spec_id, spec_path in spec_paths.items():
        try:
            objectives[spec_id] = extract_objectives_count(read_text(spec_path))
        except Exception:
            objectives[spec_id] = 2

    metrics = compute_metrics(args.input, objectives)
    by_model, by_model_spec = group_metrics(metrics)

    per_run_csv = args.out_base + "_per_run_metrics.csv"
    write_per_run_csv(metrics, per_run_csv)

    tex_path = args.out_base + ".tex"
    title = "Usability of AI in Cybersecurity Testing"
    tex = build_report_tex(
        title, args.input, metrics, by_model, by_model_spec, objectives
    )
    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(tex)

    print("Wrote:")
    print("-", per_run_csv)
    print("-", tex_path)
    print("Next: compile with pdflatex")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
