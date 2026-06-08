'use client';

import { useState, useRef, useCallback } from 'react';
import {
  getWorkingDays,
  formatDate,
  parseDateInput,
  formatInputDate,
  ARABIC_MONTH_NAMES,
  ENGLISH_MONTH_NAMES,
} from '@/lib/calendarEngine';
import { buildAndDownloadDocx } from '@/lib/docxExporter';
import { t } from '@/lib/i18n';

// ─────────────────────────────────────────────────────────────
// Language Toggle
// ─────────────────────────────────────────────────────────────

function LanguageToggle({ lang, setLang }) {
  const toggle = (newLang) => {
    setLang(newLang);
    document.documentElement.setAttribute('lang', newLang);
    document.documentElement.setAttribute('dir', newLang === 'ar' ? 'rtl' : 'ltr');
    document.body.setAttribute('data-lang', newLang);
  };
  return (
    <div className="lang-toggle" role="group" aria-label="Language selector">
      <button
        id="lang-ar"
        className={`lang-btn${lang === 'ar' ? ' active' : ''}`}
        onClick={() => toggle('ar')}
        aria-pressed={lang === 'ar'}
      >
        AR
      </button>
      <button
        id="lang-en"
        className={`lang-btn${lang === 'en' ? ' active' : ''}`}
        onClick={() => toggle('en')}
        aria-pressed={lang === 'en'}
      >
        EN
      </button>
    </div>
  );
}

// ─────────────────────────────────────────────────────────────
// Holiday Manager
// ─────────────────────────────────────────────────────────────

function HolidayManager({ lang, holidays, onAdd, onRemove }) {
  const [fromVal, setFromVal] = useState('');
  const [toVal,   setToVal]   = useState('');

  const handleAdd = () => {
    const start = parseDateInput(fromVal);
    const end   = parseDateInput(toVal);
    if (!start || !end) {
      alert(t('invalidDate', lang));
      return;
    }
    if (end < start) {
      alert(t('endBeforeStart', lang));
      return;
    }
    onAdd({ start, end });
    setFromVal('');
    setToVal('');
  };

  return (
    <div>
      <span className="section-label">{t('holidaysTitle', lang)}</span>

      <div className="holiday-inputs">
        <div className="holiday-date-group">
          <span className="holiday-date-label">{t('fromLabel', lang)}</span>
          <input
            id="holiday-from"
            type="text"
            className="date-input"
            placeholder="dd/mm/yyyy"
            value={fromVal}
            onChange={e => setFromVal(e.target.value)}
            maxLength={10}
            aria-label={t('fromLabel', lang)}
          />
        </div>
        <div className="holiday-date-group">
          <span className="holiday-date-label">{t('toLabel', lang)}</span>
          <input
            id="holiday-to"
            type="text"
            className="date-input"
            placeholder="dd/mm/yyyy"
            value={toVal}
            onChange={e => setToVal(e.target.value)}
            maxLength={10}
            aria-label={t('toLabel', lang)}
          />
        </div>
        <button id="add-holiday-btn" className="btn btn-add" onClick={handleAdd}>
          {t('addBtn', lang)}
        </button>
      </div>

      <div className="holiday-list" role="list" aria-label="Holiday list">
        {holidays.length === 0 ? (
          <p className="holiday-hint">{t('noHolidays', lang)}</p>
        ) : (
          holidays.map((h, i) => {
            const days = Math.round((h.end - h.start) / 86400000) + 1;
            return (
              <div key={i} className="holiday-row" role="listitem">
                <button
                  id={`del-holiday-${i}`}
                  className="btn btn-del"
                  onClick={() => onRemove(i)}
                  aria-label="Delete holiday"
                >
                  ✕
                </button>
                <span className="holiday-label">
                  {formatInputDate(h.start)} → {formatInputDate(h.end)} ({days} {t('daysUnit', lang)})
                </span>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}

// ─────────────────────────────────────────────────────────────
// Day Checklist
// ─────────────────────────────────────────────────────────────

function DayChecklist({ lang, dayEntries, onToggle, onSelectAll, onDeselectAll }) {
  if (dayEntries === null) {
    return (
      <p className="checklist-placeholder">{t('placeholder', lang)}</p>
    );
  }
  if (dayEntries.length === 0) {
    return (
      <p className="no-days-msg">{t('noWorkingDays', lang)}</p>
    );
  }
  return (
    <div role="list" aria-label={t('workingDaysTitle', lang)}>
      {dayEntries.map((entry, i) => (
        <label
          key={i}
          id={`day-row-${i}`}
          className="day-row"
          role="listitem"
          htmlFor={`day-chk-${i}`}
        >
          <span className="day-num">{String(i + 1).padStart(2, '0')}</span>
          <span className="day-label">{formatDate(entry.date, lang)}</span>
          <input
            id={`day-chk-${i}`}
            type="checkbox"
            className="day-checkbox"
            checked={entry.checked}
            onChange={() => onToggle(i)}
            aria-label={formatDate(entry.date, lang)}
          />
        </label>
      ))}
    </div>
  );
}

// ─────────────────────────────────────────────────────────────
// Main Page
// ─────────────────────────────────────────────────────────────

export default function HomePage() {
  const currentYear  = new Date().getFullYear();
  const currentMonth = new Date().getMonth() + 1;

  const [lang,          setLang]         = useState('ar');
  const [year,          setYear]         = useState(currentYear);
  const [month,         setMonth]        = useState(currentMonth);
  const [holidays,      setHolidays]     = useState([]);
  const [dayEntries,    setDayEntries]   = useState(null);  // null = not calculated yet
  const [countLabel,    setCountLabel]   = useState('');
  const [status,        setStatus]       = useState('ready');
  const [statusMsg,     setStatusMsg]    = useState(() => t('ready', 'ar'));
  const [templateFile,  setTemplateFile] = useState(null);   // ArrayBuffer of uploaded .docx
  const [templateName,  setTemplateName] = useState('');     // display name
  const templateInputRef = useRef(null);

  // ── Year options ──────────────────────────────────────────────
  const years = [];
  for (let y = currentYear - 3; y <= currentYear + 5; y++) years.push(y);

  // ── Month display ─────────────────────────────────────────────
  const monthNames = lang === 'ar' ? ARABIC_MONTH_NAMES : ENGLISH_MONTH_NAMES;
  const monthOptions = Object.entries(monthNames).map(([m, name]) => ({
    value: Number(m),
    label: `${name} (${String(m).padStart(2, '0')})`,
  }));

  // ── Calculate ─────────────────────────────────────────────────
  const handleCalculate = () => {
    setStatusMsg(t('calculating', lang));
    setTimeout(() => {
      const working = getWorkingDays(year, month, holidays);
      const entries = working.map(d => ({ date: d, checked: true }));
      setDayEntries(entries);
      const n = working.length;
      const h = holidays.length;
      setCountLabel(typeof t('totalDays', lang) === 'function'
        ? t('totalDays', lang, n, h)
        : t('totalDays', lang));
      setStatusMsg(t('calcDone', lang, n, month, year));
    }, 50);
  };

  // ── Holiday management ────────────────────────────────────────
  const handleAddHoliday = (range) => {
    const next = [...holidays, range];
    setHolidays(next);
    setStatusMsg(t('holidayAdded', lang, formatInputDate(range.start), formatInputDate(range.end)));
  };

  const handleRemoveHoliday = (i) => {
    const h = holidays[i];
    const next = holidays.filter((_, idx) => idx !== i);
    setHolidays(next);
    setStatusMsg(t('holidayRemoved', lang, formatInputDate(h.start), formatInputDate(h.end)));
  };

  // ── Checklist ─────────────────────────────────────────────────
  const handleToggle = (i) => {
    setDayEntries(prev => {
      const next = [...prev];
      next[i] = { ...next[i], checked: !next[i].checked };
      return next;
    });
  };

  const handleSelectAll   = () => setDayEntries(prev => prev.map(e => ({ ...e, checked: true  })));
  const handleDeselectAll = () => setDayEntries(prev => prev.map(e => ({ ...e, checked: false })));

  // ── Template upload ───────────────────────────────────────
  const handleTemplateChange = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (ev) => {
      setTemplateFile(ev.target.result);
      setTemplateName(file.name);
      setStatusMsg(lang === 'ar'
        ? `✅ تم تحميل القالب: ${file.name}`
        : `✅ Template loaded: ${file.name}`);
    };
    reader.readAsArrayBuffer(file);
  };

  // ── Export ────────────────────────────────────────────────
  const handleExport = async () => {
    if (!dayEntries) { alert(t('exportNoData', lang)); return; }
    if (!templateFile) {
      alert(lang === 'ar'
        ? 'الرجاء رفع ملف القالب (.docx) أولاً'
        : 'Please upload a .docx template file first');
      return;
    }
    const confirmed = dayEntries.filter(e => e.checked).map(e => e.date);
    if (confirmed.length === 0) { alert(t('exportNoneSelected', lang)); return; }
    setStatusMsg(t('exporting', lang));
    try {
      const filename = await buildAndDownloadDocx(confirmed, templateFile);
      setStatusMsg(t('exportSuccess', lang, filename));
    } catch (err) {
      alert(`Error: ${err.message}`);
      setStatusMsg(t('ready', lang));
    }
  };

  // ── Render ────────────────────────────────────────────────────
  return (
    <div className="app-shell">
      {/* ── Header ─────────────────────────────────────── */}
      <header className="header">
        <div className="header-inner">
          <LanguageToggle lang={lang} setLang={setLang} />
          <div className="header-titles">
            <h1 className="header-title">{t('appTitle', lang)}</h1>
            <p className="header-subtitle">{t('appSubtitle', lang)}</p>
          </div>
          {/* spacer to balance flex */}
          <div style={{ width: 72 }} />
        </div>
        <div className="header-gold-bar" />
      </header>

      {/* ── Main Body ──────────────────────────────────── */}
      <main className="main-body" id="main-content">

        {/* ── LEFT PANEL ──────────────────────────────── */}
        <aside className="panel" aria-label={t('settingsTitle', lang)}>
          <div className="panel-header">
            <span className="panel-title">{t('settingsTitle', lang)}</span>
          </div>
          <div className="panel-body">

            {/* Year */}
            <div className="field-group">
              <label className="field-label" htmlFor="year-select">{t('yearLabel', lang)}</label>
              <select
                id="year-select"
                className="select-input"
                value={year}
                onChange={e => setYear(Number(e.target.value))}
              >
                {years.map(y => <option key={y} value={y}>{y}</option>)}
              </select>
            </div>

            {/* Month */}
            <div className="field-group">
              <label className="field-label" htmlFor="month-select">{t('monthLabel', lang)}</label>
              <select
                id="month-select"
                className="select-input"
                value={month}
                onChange={e => setMonth(Number(e.target.value))}
              >
                {monthOptions.map(o => (
                  <option key={o.value} value={o.value}>{o.label}</option>
                ))}
              </select>
            </div>

            {/* Calculate */}
            <button id="calculate-btn" className="btn btn-primary" onClick={handleCalculate}>
              {t('calculateBtn', lang)}
            </button>

            {countLabel && (
              <div className="count-badge" role="status" aria-live="polite">
                {countLabel}
              </div>
            )}

            <hr className="divider" />

            {/* Template Upload */}
            <div className="field-group">
              <span className="section-label">
                {lang === 'ar' ? 'قالب الكشف (.docx)' : 'Attendance Template (.docx)'}
              </span>
              <div className="template-upload-area" onClick={() => templateInputRef.current?.click()}>
                <input
                  id="template-upload"
                  ref={templateInputRef}
                  type="file"
                  accept=".docx,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                  style={{ display: 'none' }}
                  onChange={handleTemplateChange}
                />
                <span className="upload-icon">📄</span>
                <span className="upload-text">
                  {templateName
                    ? templateName
                    : (lang === 'ar' ? 'انقر لرفع القالب' : 'Click to upload template')}
                </span>
              </div>
              {templateFile && (
                <div className="template-badge">
                  ✅ {lang === 'ar' ? 'القالب جاهز' : 'Template ready'}
                </div>
              )}
            </div>

            <hr className="divider" />

            {/* Holidays */}
            <HolidayManager
              lang={lang}
              holidays={holidays}
              onAdd={handleAddHoliday}
              onRemove={handleRemoveHoliday}
            />

            <hr className="divider" />

            {/* Export */}
            <button id="export-btn" className="btn btn-gold" onClick={handleExport}>
              {t('exportBtn', lang)}
            </button>

          </div>
        </aside>

        {/* ── RIGHT PANEL ─────────────────────────────── */}
        <section className="panel right-panel" aria-label={t('workingDaysTitle', lang)}>
          <div className="panel-header">
            <span className="panel-title">{t('workingDaysTitle', lang)}</span>
            {dayEntries && dayEntries.length > 0 && (
              <div className="checklist-toolbar">
                <button id="select-all-btn" className="btn btn-mini" onClick={handleSelectAll}>
                  {t('selectAll', lang)}
                </button>
                <button id="deselect-all-btn" className="btn btn-mini" onClick={handleDeselectAll}>
                  {t('deselectAll', lang)}
                </button>
              </div>
            )}
          </div>
          <div className="panel-body" style={{ flex: 1, display: 'flex', flexDirection: 'column', padding: '8px' }}>
            <div className="checklist-scroll">
              <DayChecklist
                lang={lang}
                dayEntries={dayEntries}
                onToggle={handleToggle}
                onSelectAll={handleSelectAll}
                onDeselectAll={handleDeselectAll}
              />
            </div>
          </div>
        </section>

      </main>

      {/* ── Status Bar ─────────────────────────────────── */}
      <footer className="status-bar" role="status" aria-live="polite">
        <span className="status-version">{t('version', lang)}</span>
        <span className="status-msg">{statusMsg}</span>
      </footer>
    </div>
  );
}
