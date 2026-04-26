#!/usr/bin/env python3
"""
compile.py — Compile a .tex file to PDF using Tectonic (preferred) or
pdflatex/latexmk as fallbacks.

Usage:
    python compile.py <input.tex> <output.pdf>

Tectonic is a self-contained LaTeX engine that auto-downloads packages.
It's the easiest thing to get running in a sandbox: one binary, no TeX
Live install. If Tectonic is missing we try pdflatex (run twice for
cross-references), then latexmk, then fail loudly.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path


TECTONIC_URL_LINUX_X86 = (
    "https://github.com/tectonic-typesetting/tectonic/releases/download/"
    "tectonic%400.15.0/tectonic-0.15.0-x86_64-unknown-linux-musl.tar.gz"
)


def which(cmd: str) -> str | None:
    """Return full path to cmd if on PATH, else None."""
    return shutil.which(cmd)


def try_install_tectonic() -> str | None:
    """
    Install tectonic into ~/.local/bin if possible. Returns path to binary
    or None on failure. Non-fatal — caller falls back to pdflatex.
    """
    import platform
    if platform.system() != "Linux" or platform.machine() not in ("x86_64", "AMD64"):
        # We ship one install URL; on other platforms rely on system LaTeX.
        return None

    target_dir = Path.home() / ".local" / "bin"
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "tectonic"
    if target.exists():
        return str(target)

    print("[compile] Tectonic not found. Attempting to download...", file=sys.stderr)
    try:
        with tempfile.NamedTemporaryFile(suffix=".tar.gz", delete=False) as tmp:
            urllib.request.urlretrieve(TECTONIC_URL_LINUX_X86, tmp.name)
            subprocess.run(
                ["tar", "-xzf", tmp.name, "-C", str(target_dir), "tectonic"],
                check=True,
            )
        os.chmod(target, 0o755)
        print(f"[compile] Tectonic installed to {target}", file=sys.stderr)
        return str(target)
    except Exception as e:
        print(f"[compile] Tectonic install failed: {e}", file=sys.stderr)
        return None


def compile_with_tectonic(tectonic: str, tex_path: Path, out_pdf: Path) -> bool:
    """Compile with tectonic. Returns True on success."""
    with tempfile.TemporaryDirectory() as workdir:
        workdir = Path(workdir)
        # Copy tex into workdir so tectonic writes output there.
        local_tex = workdir / tex_path.name
        shutil.copy(tex_path, local_tex)

        result = subprocess.run(
            [tectonic, "--keep-logs", "--chatter", "minimal", str(local_tex)],
            capture_output=True,
            text=True,
            cwd=str(workdir),
        )
        if result.returncode != 0:
            print("[compile] Tectonic failed:", file=sys.stderr)
            print(result.stdout, file=sys.stderr)
            print(result.stderr, file=sys.stderr)
            return False

        produced = local_tex.with_suffix(".pdf")
        if not produced.exists():
            print("[compile] Tectonic reported success but no PDF produced.", file=sys.stderr)
            return False

        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(produced, out_pdf)
        return True


def compile_with_pdflatex(tex_path: Path, out_pdf: Path) -> bool:
    """Fallback using pdflatex. Runs twice for cross-references."""
    pdflatex = which("pdflatex")
    if not pdflatex:
        return False

    with tempfile.TemporaryDirectory() as workdir:
        workdir = Path(workdir)
        local_tex = workdir / tex_path.name
        shutil.copy(tex_path, local_tex)

        for pass_num in (1, 2):
            result = subprocess.run(
                [pdflatex, "-interaction=nonstopmode", "-halt-on-error", str(local_tex)],
                capture_output=True,
                text=True,
                cwd=str(workdir),
            )
            if result.returncode != 0:
                print(f"[compile] pdflatex pass {pass_num} failed:", file=sys.stderr)
                print(result.stdout, file=sys.stderr)
                return False

        produced = local_tex.with_suffix(".pdf")
        if not produced.exists():
            return False

        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(produced, out_pdf)
        return True


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: python compile.py <input.tex> <output.pdf>", file=sys.stderr)
        return 2

    tex_path = Path(sys.argv[1]).resolve()
    out_pdf = Path(sys.argv[2]).resolve()

    if not tex_path.exists():
        print(f"[compile] Input not found: {tex_path}", file=sys.stderr)
        return 1

    # 1) Try tectonic on PATH
    tectonic = which("tectonic")
    # 2) Try installed-to-home tectonic
    if not tectonic:
        maybe = Path.home() / ".local" / "bin" / "tectonic"
        if maybe.exists():
            tectonic = str(maybe)
    # 3) Install tectonic
    if not tectonic:
        tectonic = try_install_tectonic()

    if tectonic and compile_with_tectonic(tectonic, tex_path, out_pdf):
        print(f"[compile] PDF written to {out_pdf}")
        return 0

    print("[compile] Trying pdflatex fallback...", file=sys.stderr)
    if compile_with_pdflatex(tex_path, out_pdf):
        print(f"[compile] PDF written to {out_pdf} (pdflatex)")
        return 0

    print(
        "[compile] No working LaTeX engine available.\n"
        "  - Tectonic install failed (no network or unsupported platform).\n"
        "  - pdflatex not on PATH.\n"
        "Options:\n"
        "  1) Install TeX Live / MacTeX / MiKTeX locally.\n"
        "  2) Paste the generated .tex into Overleaf (free, browser-based)\n"
        "     and click Recompile to get the PDF.",
        file=sys.stderr,
    )
    return 3


if __name__ == "__main__":
    sys.exit(main())
