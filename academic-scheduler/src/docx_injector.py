"""
docx_injector.py
----------------
Module C: Word Template Injection

Reads the real كشف الحضور.docx structure:
  - Table 0 (header): fills in month name (col 3) and year (col 5)
  - Table 1 (attendance grid, rows 2–23):
      Col 1 → Arabic day name  (اليوم)
      Col 2 → day number       (e.g. 05)
      Col 3 → month number     (e.g. 06)
      Col 4 → year             (already has 2026م — we leave it intact)

The original template is never modified; output is saved as a new file.
"""

from datetime import date
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.text import WD_ALIGN_PARAGRAPH

from src.calendar_engine import format_date_arabic, ARABIC_MONTH_NAMES


# ─────────────────────────────────────────────────────────────
# Low-level cell helpers
# ─────────────────────────────────────────────────────────────

def _set_cell_text(cell, text: str, *, rtl: bool = True) -> None:
    """
    Replace ALL text in a cell with `text`, preserving the existing
    paragraph's run formatting (font, size, bold) as closely as possible.

    If `rtl=True`, the paragraph direction is set to Right-to-Left.
    """
    para = cell.paragraphs[0] if cell.paragraphs else cell.add_paragraph()

    # ── Grab formatting from the first existing run (if any) ─────────
    ref_font_name = None
    ref_font_size = None
    ref_bold      = None

    if para.runs:
        ref = para.runs[0].font
        ref_font_name = ref.name
        ref_font_size = ref.size
        ref_bold      = ref.bold

    # ── Clear every paragraph in the cell, rewrite only the first ───
    for p in cell.paragraphs:
        for run in p.runs:
            run.text = ""

    # ── Write text into the first run (or a new one) ─────────────────
    if para.runs:
        run = para.runs[0]
        run.text = text
    else:
        run = para.add_run(text)

    # Restore inherited font properties
    if ref_font_name:
        run.font.name = ref_font_name
    if ref_font_size:
        run.font.size = ref_font_size
    if ref_bold is not None:
        run.font.bold = ref_bold

    # ── RTL paragraph direction ────────────────────────────────────
    if rtl:
        pPr = para._p.get_or_add_pPr()
        # Remove any existing bidi element first to avoid duplicates
        for existing in pPr.findall(qn("w:bidi")):
            pPr.remove(existing)
        bidi = OxmlElement("w:bidi")
        pPr.append(bidi)
        para.alignment = WD_ALIGN_PARAGRAPH.RIGHT


# ─────────────────────────────────────────────────────────────
# Public export function
# ─────────────────────────────────────────────────────────────

def inject_and_export(
    working_days: list[date],
    template_path: Path,
    output_dir: Path,
) -> Path:
    """
    Inject the finalized working days into the كشف الحضور template.

    Table mapping
    ─────────────
    Table 0  (header row):
        Row 0, Col 3  →  Arabic month name  (e.g. "يونيو")
        Row 0, Col 5  →  year string        (e.g. "2026م")   [left as-is if already correct]

    Table 1  (attendance grid):
        Header rows  → rows 0 & 1  (skipped)
        Data rows    → rows 2 – 23 (up to 22 working days)
            Col 1  → Arabic day name  ("الأحد", "الاثنين", …)
            Col 2  → day number       ("05")
            Col 3  → month number     ("06")
            Col 4  → year             (leave as-is — already "2026م")
        Last row (الإجمالي) → left untouched

    Parameters
    ----------
    working_days  : confirmed list of date objects from the UI
    template_path : path to the read-only .docx template
    output_dir    : where to save the output file

    Returns
    -------
    Path  – absolute path of the written output file
    """
    if not working_days:
        raise ValueError("قائمة أيام العمل فارغة. لا يوجد شيء لتصديره.")

    if not template_path.exists():
        raise FileNotFoundError(f"ملف القالب غير موجود: {template_path}")

    # Open a fresh copy (Document() always works on a copy in memory)
    doc = Document(str(template_path))

    if len(doc.tables) < 2:
        raise ValueError(
            "الملف لا يحتوي على الجداول المطلوبة (يجب أن يكون هناك جدولان على الأقل)."
        )

    first_date   = working_days[0]
    arabic_month = ARABIC_MONTH_NAMES[first_date.month]
    year_str     = f"{first_date.year}م"

    # ── Table 0: fill header (month + year) ─────────────────────────
    header_table = doc.tables[0]
    try:
        # Row 0, Col 3 → month name; Col 5 → year
        _set_cell_text(header_table.rows[0].cells[3], arabic_month)
        _set_cell_text(header_table.rows[0].cells[5], year_str)
    except IndexError:
        pass  # Header shape differs — skip gracefully

    # ── Table 1: attendance grid ─────────────────────────────────────
    att_table = doc.tables[1]

    # Data rows start at index 2 (rows 0 & 1 are the double header)
    # The last row (الإجمالي) must stay untouched, so we only touch rows 2..23
    DATA_START = 2
    DATA_END   = len(att_table.rows) - 1   # exclude the إجمالي row

    for slot_idx in range(DATA_END - DATA_START):
        row_idx = DATA_START + slot_idx
        row     = att_table.rows[row_idx]

        if slot_idx < len(working_days):
            # ── We have a date for this slot ──────────────────────────
            d = working_days[slot_idx]

            day_name   = _weekday_arabic(d)       # e.g. "الأحد"
            day_num    = f"{d.day:02d}"            # e.g. "05"
            month_num  = f"{d.month:02d}"          # e.g. "06"

            _set_cell_text(row.cells[1], day_name)    # اليوم
            _set_cell_text(row.cells[2], day_num)     # day
            _set_cell_text(row.cells[3], month_num)   # month
            # Col 4 already contains the year ("2026م") — leave it intact

        else:
            # ── More slots than dates — clear the day/date fields ─────
            _set_cell_text(row.cells[1], "")
            _set_cell_text(row.cells[2], "")
            _set_cell_text(row.cells[3], "")

    # ── Build output filename ─────────────────────────────────────────
    filename = f"جدول_دوام_{arabic_month}_{first_date.year}.docx"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / filename

    doc.save(str(output_path))
    return output_path


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────

def _weekday_arabic(d: date) -> str:
    """Return the Arabic weekday name for a date (no comma or number)."""
    NAMES = {
        0: "الاثنين",
        1: "الثلاثاء",
        2: "الأربعاء",
        3: "الخميس",
        4: "الجمعة",
        5: "السبت",
        6: "الأحد",
    }
    return NAMES[d.weekday()]
