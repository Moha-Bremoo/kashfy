"""
create_template.py
------------------
Utility script: generates a sample formal_template.docx with an Arabic
scheduling table. Run this ONCE to create the template if you don't have
an existing one:

    python create_template.py

The script creates templates/formal_template.docx with:
  - A university letterhead-style header
  - A scheduling table with 30 rows (date + subject + notes columns)
"""

from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


def set_rtl_paragraph(paragraph):
    """Force RTL direction on a paragraph."""
    pPr = paragraph._p.get_or_add_pPr()
    bidi = OxmlElement("w:bidi")
    pPr.append(bidi)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT


def set_rtl_run(run, font_size=12, bold=False, color=None):
    """Apply Arabic-compatible font settings to a run."""
    run.font.name = "Traditional Arabic"
    run.font.size = Pt(font_size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    # Hint the run as Arabic/RTL
    rPr = run._r.get_or_add_rPr()
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:cs"), "Traditional Arabic")
    rPr.insert(0, rFonts)


def create_template():
    project_root = Path(__file__).resolve().parent
    output_path  = project_root / "templates" / "formal_template.docx"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = Document()

    # ── Page margins (A4-friendly) ──────────────────────────────────────
    section = doc.sections[0]
    section.top_margin    = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin   = Cm(2.5)
    section.right_margin  = Cm(2.5)

    # ── Document-level RTL direction ────────────────────────────────────
    doc_settings = doc.settings.element
    bidi_el = OxmlElement("w:bidi")
    doc_settings.append(bidi_el)

    # ── Header / Letterhead ─────────────────────────────────────────────
    header_para = doc.add_paragraph()
    set_rtl_paragraph(header_para)
    hr = header_para.add_run("المملكة العربية السعودية")
    set_rtl_run(hr, font_size=14, bold=True, color=RGBColor(0x1A, 0x37, 0x6C))

    uni_para = doc.add_paragraph()
    set_rtl_paragraph(uni_para)
    ur = uni_para.add_run("جامعة الملك عبدالعزيز")
    set_rtl_run(ur, font_size=16, bold=True, color=RGBColor(0x1A, 0x37, 0x6C))

    dept_para = doc.add_paragraph()
    set_rtl_paragraph(dept_para)
    dr = dept_para.add_run("الكلية / القسم: ___________________________")
    set_rtl_run(dr, font_size=13)

    doc.add_paragraph()  # Blank spacer

    # ── Title ───────────────────────────────────────────────────────────
    title_para = doc.add_paragraph()
    set_rtl_paragraph(title_para)
    tr = title_para.add_run("جدول الدوام الشهري")
    set_rtl_run(tr, font_size=18, bold=True, color=RGBColor(0x1A, 0x37, 0x6C))

    doc.add_paragraph()  # Blank spacer

    # ── Scheduling Table ─────────────────────────────────────────────────
    # Columns: رقم (No.) | التاريخ (Date) | الموضوع (Subject) | ملاحظات (Notes)
    NUM_ROWS = 31  # 1 header + 30 data rows
    table = doc.add_table(rows=NUM_ROWS, cols=4)
    table.style = "Table Grid"

    # Set column widths
    col_widths = [Cm(1.5), Cm(5.0), Cm(7.0), Cm(4.0)]
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            cell.width = col_widths[idx]

    # ── Header row ───────────────────────────────────────────────────────
    header_row   = table.rows[0]
    header_texts = ["ملاحظات", "الموضوع / البند", "التاريخ", "م"]  # RTL visual order
    header_bg    = "1A376C"  # Dark navy blue

    for col_idx, (cell, text) in enumerate(zip(header_row.cells, header_texts)):
        # Background colour via XML shading
        tc_pr = cell._tc.get_or_add_tcPr()
        shd   = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), header_bg)
        tc_pr.append(shd)

        para = cell.paragraphs[0]
        set_rtl_paragraph(para)
        run = para.add_run(text)
        set_rtl_run(run, font_size=12, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))

    # ── Data rows ────────────────────────────────────────────────────────
    for row_idx in range(1, NUM_ROWS):
        row_cells = table.rows[row_idx].cells

        # Column 0 (rightmost visually): Notes placeholder
        set_rtl_paragraph(row_cells[0].paragraphs[0])
        r0 = row_cells[0].paragraphs[0].add_run("")
        set_rtl_run(r0, font_size=11)

        # Column 1: Subject placeholder
        set_rtl_paragraph(row_cells[1].paragraphs[0])
        r1 = row_cells[1].paragraphs[0].add_run("")
        set_rtl_run(r1, font_size=11)

        # Column 2: Date — this is where calendar_engine data will be injected
        set_rtl_paragraph(row_cells[2].paragraphs[0])
        r2 = row_cells[2].paragraphs[0].add_run("")   # placeholder — will be replaced
        set_rtl_run(r2, font_size=11)

        # Column 3 (leftmost visually): Row number
        set_rtl_paragraph(row_cells[3].paragraphs[0])
        r3 = row_cells[3].paragraphs[0].add_run(str(row_idx))
        set_rtl_run(r3, font_size=11, bold=True)

        # Alternate row shading for readability
        if row_idx % 2 == 0:
            for cell in row_cells:
                tc_pr = cell._tc.get_or_add_tcPr()
                shd   = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear")
                shd.set(qn("w:color"), "auto")
                shd.set(qn("w:fill"), "EEF2FF")   # Light lavender stripe
                tc_pr.append(shd)

    doc.add_paragraph()  # Spacer after table

    # ── Signature Section ────────────────────────────────────────────────
    sig_para = doc.add_paragraph()
    set_rtl_paragraph(sig_para)
    sr = sig_para.add_run("توقيع المسؤول: ___________________________")
    set_rtl_run(sr, font_size=12)

    date_para = doc.add_paragraph()
    set_rtl_paragraph(date_para)
    dtr = date_para.add_run("التاريخ: ___________________________")
    set_rtl_run(dtr, font_size=12)

    # ── Save ─────────────────────────────────────────────────────────────
    doc.save(str(output_path))
    print(f"✅ القالب تم إنشاؤه بنجاح: {output_path}")


if __name__ == "__main__":
    create_template()
