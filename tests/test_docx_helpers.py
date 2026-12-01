"""Unit tests for skills/_hc_pleading_base docx rendering helpers."""
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm

REPO_ROOT = Path(__file__).resolve().parent.parent
BASE_SKILL_DIR = REPO_ROOT / "skills" / "_hc_pleading_base"
if str(BASE_SKILL_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_SKILL_DIR))

import build_reference_docx  # noqa: E402
import fix_docx_tables  # noqa: E402
import pair_md_to_docx  # noqa: E402


def test_build_reference_docx_styles_and_top_center_pagination(tmp_path, monkeypatch):
    out_path = tmp_path / "reference.docx"
    monkeypatch.setattr(build_reference_docx, "OUT_PATH", out_path)
    build_reference_docx.main()

    assert out_path.is_file()
    doc = Document(str(out_path))

    section = doc.sections[0]
    assert abs(section.page_width.cm - 21.0) < 0.05
    assert abs(section.left_margin.cm - 4.0) < 0.05
    assert abs(section.right_margin.cm - 2.5) < 0.05

    h1 = doc.styles["Heading 1"]
    assert h1.font.bold is True
    assert h1.font.underline is not True
    assert h1.paragraph_format.alignment == WD_ALIGN_PARAGRAPH.CENTER

    h2 = doc.styles["Heading 2"]
    assert h2.font.bold is True
    assert h2.font.underline is True
    assert h2.paragraph_format.alignment == WD_ALIGN_PARAGRAPH.CENTER

    h3 = doc.styles["Heading 3"]
    assert h3.font.bold is True
    assert h3.font.underline is True
    assert h3.paragraph_format.alignment == WD_ALIGN_PARAGRAPH.CENTER

    h4 = doc.styles["Heading 4"]
    assert h4.font.bold is True
    assert h4.font.underline is True
    assert h4.paragraph_format.alignment == WD_ALIGN_PARAGRAPH.LEFT

    header_texts = [el.text for el in section.header._element.iter() if el.text]
    assert any("PAGE" in text for text in header_texts)


def test_get_usable_width_cm_respects_section_dimensions():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.59)
    section.left_margin = Cm(5.08)
    section.right_margin = Cm(2.54)

    usable = fix_docx_tables.get_usable_width_cm(doc)
    assert abs(usable - 13.97) < 0.05


def test_fix_table_handles_zero_columns_without_zero_division():
    empty_table = SimpleNamespace(columns=[], rows=[])
    fix_docx_tables.fix_table(empty_table, usable_width_cm=14.5)


def test_fix_docx_tables_main_uses_dynamic_width_and_locks_layout(tmp_path, monkeypatch):
    in_path = tmp_path / "in.docx"
    out_path = tmp_path / "out.docx"

    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(20.0)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.0)  # usable width = 15.0 cm

    table = doc.add_table(rows=2, cols=5)
    for idx, label in enumerate(["Sr.No", "Annx", "Particulars", "Date", "Pgs"]):
        table.rows[0].cells[idx].text = label
        table.rows[1].cells[idx].text = f"val-{idx}"
    doc.save(str(in_path))

    monkeypatch.setattr(
        sys, "argv", ["fix_docx_tables.py", str(in_path), str(out_path)]
    )
    fix_docx_tables.main()

    fixed = Document(str(out_path))
    tbl = fixed.tables[0]
    layouts = tbl._tbl.tblPr.findall(qn("w:tblLayout"))
    assert len(layouts) == 1
    assert layouts[0].get(qn("w:type")) == "fixed"

    # 15.0 cm * [8%, 8%, 60%, 14%, 10%] = [1.2, 1.2, 9.0, 2.1, 1.5] cm
    expected_cm = [1.2, 1.2, 9.0, 2.1, 1.5]
    for idx, exp in enumerate(expected_cm):
        assert abs(tbl.rows[0].cells[idx].width.cm - exp) < 0.05

    assert tbl.rows[0].cells[0].paragraphs[0].runs[0].bold is True


def test_pair_md_to_docx_missing_input_and_missing_pandoc(tmp_path, monkeypatch):
    assert pair_md_to_docx.main([]) == 1

    ref_docx = tmp_path / "ref.docx"
    Document().save(str(ref_docx))

    missing_md = tmp_path / "does-not-exist.md"
    with pytest.raises(FileNotFoundError):
        pair_md_to_docx.pair_md_to_docx(missing_md, ref_docx=ref_docx)

    sample_md = tmp_path / "sample.md"
    sample_md.write_text("# Heading\n", encoding="utf-8")

    monkeypatch.setattr(pair_md_to_docx.shutil, "which", lambda _cmd: None)
    with pytest.raises(RuntimeError, match="pandoc"):
        pair_md_to_docx.pair_md_to_docx(sample_md, ref_docx=ref_docx)


def test_pair_md_to_docx_invokes_pandoc_and_fix_script(tmp_path, monkeypatch):
    sample_md = tmp_path / "draft-v1.md"
    sample_md.write_text("# Heading\n", encoding="utf-8")
    ref_docx = tmp_path / "ref.docx"
    Document().save(str(ref_docx))
    out_docx = tmp_path / "draft-v1.docx"

    calls = []

    def fake_run(cmd, check=False):
        calls.append((cmd, check))
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(pair_md_to_docx.shutil, "which", lambda _cmd: "/usr/bin/pandoc")
    monkeypatch.setattr(pair_md_to_docx.subprocess, "run", fake_run)

    result = pair_md_to_docx.pair_md_to_docx(
        sample_md, ref_docx=ref_docx, output_docx=out_docx
    )
    assert result == out_docx
    assert len(calls) == 2
    assert calls[0][0][0] == "pandoc"
    assert f"--reference-doc={ref_docx}" in calls[0][0]
    assert calls[1][0][0] == sys.executable
    assert calls[1][0][1].endswith("fix_docx_tables.py")
    assert calls[1][0][2] == str(out_docx)
