"""Cross-platform Python wrapper to convert a Markdown output artifact to a paired .docx.

Works on Windows, macOS, and Linux without requiring bash or a `python3` symlink.
Uses pandoc with the shipped (or override) reference.docx, then runs
fix_docx_tables.py to force table column widths.

Usage:
    python pair_md_to_docx.py <input.md> [<reference.docx>] [<output.docx>]
"""
import shutil
import subprocess
import sys
from pathlib import Path


def pair_md_to_docx(input_md, ref_docx=None, output_docx=None):
    """Convert input_md to output_docx using ref_docx and apply table fixes."""
    input_path = Path(input_md)
    script_dir = Path(__file__).resolve().parent
    ref_path = Path(ref_docx) if ref_docx else script_dir / "reference.docx"
    out_path = Path(output_docx) if output_docx else input_path.with_suffix(".docx")

    if not input_path.is_file():
        raise FileNotFoundError(f"input markdown not found at {input_path}")
    if not ref_path.is_file():
        raise FileNotFoundError(f"reference.docx not found at {ref_path}")
    if shutil.which("pandoc") is None:
        raise RuntimeError("pandoc is required but was not found on PATH.")

    subprocess.run(
        [
            "pandoc",
            str(input_path),
            "-o",
            str(out_path),
            f"--reference-doc={ref_path}",
            "--from=markdown+pipe_tables+raw_tex",
        ],
        check=True,
    )

    fix_script = script_dir / "fix_docx_tables.py"
    if fix_script.is_file():
        subprocess.run(
            [sys.executable, str(fix_script), str(out_path)],
            check=True,
        )

    return out_path


def main(argv=None):
    args = argv if argv is not None else sys.argv[1:]
    if not args:
        print(
            "Usage: pair_md_to_docx.py <input.md> [<reference.docx>] [<output.docx>]",
            file=sys.stderr,
        )
        return 1

    input_md = args[0]
    ref_docx = args[1] if len(args) >= 2 else None
    output_docx = args[2] if len(args) >= 3 else None

    try:
        out_path = pair_md_to_docx(input_md, ref_docx=ref_docx, output_docx=output_docx)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 3
    except subprocess.CalledProcessError as exc:
        print(f"ERROR: command failed with exit code {exc.returncode}", file=sys.stderr)
        return exc.returncode or 1

    print(f"OK · paired {input_md} → {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
