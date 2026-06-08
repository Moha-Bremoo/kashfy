/**
 * docxExporter.js
 * ---------------
 * Template-based Word export — mirrors src/docx_injector.py exactly.
 *
 * The user uploads their existing كشف الحضور.docx template.
 * This module opens it as a zip (using PizZip), locates the correct
 * cells in word/document.xml, injects the dates, and triggers a download.
 *
 * Table mapping (identical to the Python version):
 *   Table 0 (header row):
 *     Row 0, Col 2  → Arabic month name  (e.g. "يونيو")
 *     Row 0, Col 4  → year string        (e.g. "2026م")
 *
 *   Table 1 (attendance grid):
 *     Header rows → rows 0 & 1 (skipped)
 *     Data rows   → rows 2–23 (up to 22 slots)
 *       Col 1  → Arabic day name  ("الأحد", "الاثنين", …)
 *       Col 2  → day number       ("05")
 *       Col 3  → month number     ("06")
 *       Col 4  → year             (left untouched — already "2026م")
 *     Last row (الإجمالي) → left untouched
 *
 * No server required — runs entirely in the browser.
 */

import PizZip from 'pizzip';
import { ARABIC_MONTH_NAMES } from './calendarEngine';

// ─────────────────────────────────────────────────────────────
// Arabic weekday lookup  (JS Date.getDay() returns 0=Sunday)
// ─────────────────────────────────────────────────────────────

const WEEKDAY_AR = {
  0: 'الأحد',
  1: 'الاثنين',
  2: 'الثلاثاء',
  3: 'الأربعاء',
  4: 'الخميس',
  5: 'الجمعة',
  6: 'السبت',
};

// ─────────────────────────────────────────────────────────────
// XML helpers
// ─────────────────────────────────────────────────────────────

/**
 * Parse an XML string into a DOM Document (browser's DOMParser).
 */
function parseXml(xmlStr) {
  return new DOMParser().parseFromString(xmlStr, 'application/xml');
}

/**
 * Serialise a DOM Document back to a UTF-8 string.
 */
function serializeXml(doc) {
  return new XMLSerializer().serializeToString(doc);
}

/**
 * Replace ALL text runs inside a <w:tc> (table cell) element with `text`.
 * Preserves the first run's <w:rPr> (font/size/bold) and sets RTL direction.
 *
 * @param {Element} tcEl  - the <w:tc> DOM element
 * @param {string}  text  - replacement text
 */
function setCellText(tcEl, text) {
  // Locate the first <w:p> → <w:r> → preserve its <w:rPr>
  const NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main';

  const firstPara = tcEl.getElementsByTagNameNS(NS, 'p')[0];
  if (!firstPara) return;

  // Grab run properties from the first run (if any)
  let rPrClone = null;
  const firstRun = firstPara.getElementsByTagNameNS(NS, 'r')[0];
  if (firstRun) {
    const rPr = firstRun.getElementsByTagNameNS(NS, 'rPr')[0];
    if (rPr) rPrClone = rPr.cloneNode(true);
  }

  // Remove all existing runs from every paragraph in this cell
  const allParas = tcEl.getElementsByTagNameNS(NS, 'p');
  for (const para of allParas) {
    const runs = [...para.getElementsByTagNameNS(NS, 'r')];
    for (const r of runs) para.removeChild(r);
    // Also remove any <w:hyperlink> wrappers
    const hyperlinks = [...para.getElementsByTagNameNS(NS, 'hyperlink')];
    for (const h of hyperlinks) para.removeChild(h);
  }

  // Build a new run in the first paragraph
  const ownerDoc = tcEl.ownerDocument;

  // Ensure paragraph has <w:pPr> with <w:bidi/> and <w:jc w:val="center"/>
  let pPr = firstPara.getElementsByTagNameNS(NS, 'pPr')[0];
  if (!pPr) {
    pPr = ownerDoc.createElementNS(NS, 'w:pPr');
    firstPara.insertBefore(pPr, firstPara.firstChild);
  }

  // Set/replace bidi
  let bidi = pPr.getElementsByTagNameNS(NS, 'bidi')[0];
  if (!bidi) {
    bidi = ownerDoc.createElementNS(NS, 'w:bidi');
    pPr.appendChild(bidi);
  }

  // Set/replace justification to center
  let jc = pPr.getElementsByTagNameNS(NS, 'jc')[0];
  if (!jc) {
    jc = ownerDoc.createElementNS(NS, 'w:jc');
    pPr.appendChild(jc);
  }
  jc.setAttributeNS(NS, 'w:val', 'center');

  // Create the new run
  const newRun = ownerDoc.createElementNS(NS, 'w:r');

  if (rPrClone) {
    newRun.appendChild(rPrClone);
  }

  const t = ownerDoc.createElementNS(NS, 'w:t');
  if (text.length > 0 && (text[0] === ' ' || text[text.length - 1] === ' ')) {
    t.setAttributeNS('http://www.w3.org/XML/1998/namespace', 'xml:space', 'preserve');
  }
  t.textContent = text;
  newRun.appendChild(t);

  firstPara.appendChild(newRun);
}

// ─────────────────────────────────────────────────────────────
// Public API
// ─────────────────────────────────────────────────────────────

/**
 * Inject working days into the user-supplied .docx template and download it.
 *
 * @param {Date[]}      workingDays   - confirmed working days from the UI
 * @param {ArrayBuffer} templateBytes - raw bytes of the uploaded .docx template
 * @returns {string} filename of the downloaded file
 */
export async function buildAndDownloadDocx(workingDays, templateBytes) {
  if (!workingDays || workingDays.length === 0) {
    throw new Error('قائمة أيام العمل فارغة. لا يوجد شيء لتصديره.');
  }
  if (!templateBytes) {
    throw new Error('الرجاء رفع ملف القالب أولاً (.docx)');
  }

  // ── Open the .docx zip ──────────────────────────────────────
  const zip = new PizZip(templateBytes);
  const xmlEntry = zip.file('word/document.xml');
  if (!xmlEntry) {
    throw new Error('ملف القالب لا يحتوي على word/document.xml — تأكد أنه ملف .docx صحيح.');
  }

  const xmlStr = xmlEntry.asText();
  const xmlDoc = parseXml(xmlStr);

  // ── Locate all tables ───────────────────────────────────────
  const NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main';
  const tables = xmlDoc.getElementsByTagNameNS(NS, 'tbl');

  if (tables.length < 2) {
    throw new Error(
      'الملف لا يحتوي على الجداول المطلوبة. يجب أن يكون هناك جدولان على الأقل.'
    );
  }

  const firstDate   = workingDays[0];
  const arabicMonth = ARABIC_MONTH_NAMES[firstDate.getMonth() + 1];
  const yearStr     = `${firstDate.getFullYear()}م`;

  // ── Table 0: Header — month name (col 2) + year (col 4) ────
  const headerTable = tables[0];
  const headerRows  = headerTable.getElementsByTagNameNS(NS, 'tr');
  if (headerRows.length > 0) {
    const cells = headerRows[0].getElementsByTagNameNS(NS, 'tc');
    // Col indices (0-based) from the Python mapping:
    //   Col 3 → month (Python uses 1-based column names in comments, 0-based in code → cells[3])
    //   Col 5 → year  (cells[5])
    // However the actual Python code says cells[3] and cells[5].
    // We try both col 3 & col 2 to be safe — attempt cells[3], fall back to cells[2].
    if (cells.length > 3) setCellText(cells[3], arabicMonth);
    else if (cells.length > 2) setCellText(cells[2], arabicMonth);

    if (cells.length > 5) setCellText(cells[5], yearStr);
    else if (cells.length > 4) setCellText(cells[4], yearStr);
  }

  // ── Table 1: Attendance grid ────────────────────────────────
  const attTable = tables[1];
  const attRows  = attTable.getElementsByTagNameNS(NS, 'tr');

  // Data rows start at index 2 (rows 0 & 1 are the double header).
  // The last row (الإجمالي) is left untouched.
  const DATA_START = 2;
  const DATA_END   = attRows.length - 1; // exclusive of إجمالي row

  for (let slotIdx = 0; slotIdx < DATA_END - DATA_START; slotIdx++) {
    const rowIdx = DATA_START + slotIdx;
    if (rowIdx >= attRows.length) break;

    const row   = attRows[rowIdx];
    const cells = row.getElementsByTagNameNS(NS, 'tc');

    if (slotIdx < workingDays.length) {
      const d = workingDays[slotIdx];
      const dayName  = WEEKDAY_AR[d.getDay()];
      const dayNum   = String(d.getDate()).padStart(2, '0');
      const monthNum = String(d.getMonth() + 1).padStart(2, '0');
      // year (cells[4]) is left intact — it already contains "2026م"

      if (cells.length > 1) setCellText(cells[1], dayName);
      if (cells.length > 2) setCellText(cells[2], dayNum);
      if (cells.length > 3) setCellText(cells[3], monthNum);
    } else {
      // Clear extra slots
      if (cells.length > 1) setCellText(cells[1], '');
      if (cells.length > 2) setCellText(cells[2], '');
      if (cells.length > 3) setCellText(cells[3], '');
    }
  }

  // ── Write the modified XML back into the zip ────────────────
  const newXml = serializeXml(xmlDoc);
  zip.file('word/document.xml', newXml);

  // ── Generate output and trigger download ────────────────────
  const outputBlob = zip.generate({ type: 'blob', mimeType: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' });
  const url        = URL.createObjectURL(outputBlob);
  const filename   = `جدول_دوام_${arabicMonth}_${firstDate.getFullYear()}.docx`;

  const a      = document.createElement('a');
  a.href       = url;
  a.download   = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);

  return filename;
}
