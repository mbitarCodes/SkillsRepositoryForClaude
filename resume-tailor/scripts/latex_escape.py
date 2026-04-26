#!/usr/bin/env python3
"""
latex_escape.py — Escape LaTeX special characters in user content.

Usage as a module:
    from latex_escape import escape
    safe = escape("50% improvement in $ revenue & margin")

Usage as a filter:
    python latex_escape.py < input.txt > output.txt

Handles: & % $ # _ { } ~ ^ \ and smart-quote / dash normalization.
"""

import sys

# Order matters: backslash first, otherwise it escapes itself.
_REPLACEMENTS = [
    ("\\", r"\textbackslash{}"),
    ("&",  r"\&"),
    ("%",  r"\%"),
    ("$",  r"\$"),
    ("#",  r"\#"),
    ("_",  r"\_"),
    ("{",  r"\{"),
    ("}",  r"\}"),
    ("~",  r"\textasciitilde{}"),
    ("^",  r"\textasciicircum{}"),
]

# Unicode normalizations — ATS parsers choke on smart quotes/dashes.
_UNICODE_FIX = {
    "\u2018": "'",
    "\u2019": "'",
    "\u201c": '"',
    "\u201d": '"',
    "\u2013": "-",   # en dash
    "\u2014": "-",   # em dash
    "\u2026": "...",
    "\u00a0": " ",   # nbsp
    "\u200b": "",    # zero-width space
}


def escape(text: str) -> str:
    """Return a LaTeX-safe version of text."""
    if text is None:
        return ""
    out = text
    for bad, good in _UNICODE_FIX.items():
        out = out.replace(bad, good)
    for bad, good in _REPLACEMENTS:
        out = out.replace(bad, good)
    return out


def main() -> int:
    data = sys.stdin.read()
    sys.stdout.write(escape(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
