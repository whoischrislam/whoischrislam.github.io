#!/usr/bin/env python3
"""Guard public career facts that must stay aligned across publication surfaces."""

from __future__ import annotations

import json
import pathlib
import re
import shutil
import subprocess
import sys


ROOT = pathlib.Path(__file__).resolve().parent.parent
TEXT_SURFACES = ["index.html", "resume.json", "llms.txt", "candidate.html", "epoch-ai-application.html"]
OPTIONAL_DRAFTS = ["work/y30.html"]

BANNED = {
    "1,400 commits": "y30 code-volume count is not a public claim",
    "product shipped July 2025": "PlaySesh's live Discord product launched November 2025",
    "100% on-time payouts": "StartPlaying has no verified percentage outcome",
    "6,750 active users": "Discord authorizations are not active users",
    "6,750 installs": "Discord authorizations are not installs",
    "127 test files": "the old y30 test-file count is stale",
    "pre-production, in pilot": "y30 was tested live but never entered a senior pilot",
    "no elder has ever evaluated": "at least one senior tried y30 by phone; sustained at-home evaluation did not happen",
    "owned the dev documentation and the ci pipeline": "Modus used the team's existing CI/CD pipeline",
    "hand-built without ai": "the site is AI-assisted on hand-coded 2023-24 foundations (git history shows it)",
    "7-8x": "Clover 7-8x has no written source; removed 2026-09-23",
    "7 to 8x": "Clover 7-8x has no written source; removed 2026-09-23",
    "coding bootcamp": "engineering is self-taught (Scrimba + side projects), never a bootcamp",
    "about two hours a day": "Clover: the source (NP post) says 1-2 hours, reported; retired 2026-09-23",
    "strong revenue lift": "Clover revenue impact is unmeasured (7-8x was the PM's verbal estimate); interview-only",
    "30 minutes - 1 hour": "Clover visit-length figure has no source; cut 2026-09-23",
    "voice and tone": "Clover brand/voice was the agency's; retired 2026-09-23",
    "back on track": "doc.ai: Omix was canceled after the Sharecare acquisition, never got back on track (2026-11-20)",
    "contributed to 1M": "Amazon 1M+ subscribers was a projection; say projected (canonical title-drift note)",
    "helped increase the product subscription": "Amazon 1M+ subscribers was a projection; say projected",
    "did the 2014 TaskRabbit rebrand": "TaskRabbit: he helped with the rebrand (started as contractor); never 'did' it",
    "did the TaskRabbit rebrand": "TaskRabbit: he helped with the rebrand; never 'did' it",
    "Lead Design Engineer": "not a target title; targets are Design Engineer, Product Design Engineer, Product Designer (2026-11-20)",
}

# Private application packets reuse surface copy, and corrections do not survive copy-paste
# (learning #8, approved 2026-09-23). Scanned for the same banned phrases; reported as WARN so an
# old, already-sent packet never blocks an unrelated commit, but a reused one is caught before sending.
APPLICATIONS_DIR = ".jobhunt/applications"
APPLICATION_SUFFIXES = {".json", ".md", ".txt", ".html"}

PLAYSESH_REQUIRED = [
    "authorized",
    "174",
    "server install",
    "89",
    "individual-user install",
    "1,035",
]


def normalize_dashes(text: str) -> str:
    # "7–8x" (en dash) slipped past a "7-8x" needle on 2026-09-24. Fold every dash
    # form, character and HTML entity, to a hyphen before matching banned phrases.
    for form in ("\u2010", "\u2011", "\u2012", "\u2013", "\u2014", "\u2212",
                 "&ndash;", "&mdash;", "&#8211;", "&#8212;", "&minus;"):
        text = text.replace(form, "-")
    return text


def pdf_text(path: pathlib.Path) -> str:
    executable = shutil.which("pdftotext")
    if not executable:
        raise RuntimeError("pdftotext is required to verify the generated résumé PDF")
    result = subprocess.run(
        [executable, str(path), "-"], capture_output=True, text=True, check=True
    )
    # Collapse every run of whitespace (pdftotext inserts a newline at each visual
    # line wrap) so a required phrase that wraps across two lines still matches.
    # A check that only tests the unwrapped form gives false confidence.
    return re.sub(r"\s+", " ", result.stdout)


def main() -> int:
    failures: list[str] = []
    surfaces: dict[str, str] = {}

    for relative in TEXT_SURFACES:
        path = ROOT / relative
        if not path.is_file():
            failures.append(f"missing public fact surface: {relative}")
            continue
        surfaces[relative] = path.read_text(encoding="utf-8", errors="replace")

    for relative in OPTIONAL_DRAFTS:
        path = ROOT / relative
        if path.is_file():
            surfaces[relative] = path.read_text(encoding="utf-8", errors="replace")

    try:
        json.loads(surfaces.get("resume.json", ""))
    except json.JSONDecodeError as error:
        failures.append(f"resume.json is invalid JSON: {error}")

    resume_pdf = ROOT / "chris-lam-resume.pdf"
    if not resume_pdf.is_file():
        failures.append("missing public fact surface: chris-lam-resume.pdf")
    else:
        try:
            surfaces["chris-lam-resume.pdf"] = pdf_text(resume_pdf)
        except (RuntimeError, subprocess.CalledProcessError) as error:
            failures.append(str(error))

    for name, content in surfaces.items():
        lowered = normalize_dashes(content.lower())
        for needle, reason in BANNED.items():
            if needle.lower() in lowered:
                failures.append(f'{name}: banned phrase "{needle}" — {reason}')

    # These five surfaces carry the PlaySesh adoption summary. The hidden agent
    # catalog is checked separately in portfolio-voice-backend/test-facts.mjs.
    for name in (
        "index.html",
        "resume.json",
        "llms.txt",
        "candidate.html",
        "chris-lam-resume.pdf",
    ):
        content = surfaces.get(name, "").lower()
        for needle in PLAYSESH_REQUIRED:
            if needle not in content:
                failures.append(
                    f'{name}: missing separately labelled PlaySesh fact "{needle}"'
                )

    warnings: list[str] = []
    apps = ROOT / APPLICATIONS_DIR
    if apps.is_dir():
        for path in sorted(apps.rglob("*")):
            if path.suffix.lower() not in APPLICATION_SUFFIXES or not path.is_file():
                continue
            lowered = normalize_dashes(path.read_text(encoding="utf-8", errors="replace").lower())
            for needle, reason in BANNED.items():
                if needle.lower() in lowered:
                    warnings.append(f'{path.relative_to(ROOT)}: banned phrase "{needle}" — {reason}')
    for warning in warnings:
        print(f"WARN  {warning}")

    if failures:
        for failure in failures:
            print(f"FAIL  {failure}")
        print(f"\nFAIL  public facts have {len(failures)} blocking problem(s).")
        return 1

    print("PASS  public facts align across five core surfaces and available supporting evidence.")
    print("NOTE  agent surfaces 6-7 (facts.js, grounding.js) are checked by test-facts.mjs, run from verify.sh.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
