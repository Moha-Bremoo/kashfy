/**
 * i18n.js
 * -------
 * All UI strings in Arabic and English.
 * Usage: t('key', lang)
 */

const translations = {
  // Header
  appTitle: {
    ar: 'جدول الدوام الأكاديمي',
    en: 'Academic Attendance Scheduler',
  },
  appSubtitle: {
    ar: 'تصفية أيام العمل وتصدير كشف الحضور الرسمي',
    en: 'Filter working days and export the official attendance sheet',
  },

  // Left panel
  settingsTitle: {
    ar: 'إعدادات الجدول',
    en: 'Schedule Settings',
  },
  yearLabel: {
    ar: 'السنة الميلادية:',
    en: 'Year:',
  },
  monthLabel: {
    ar: 'الشهر:',
    en: 'Month:',
  },
  calculateBtn: {
    ar: 'احسب أيام العمل  🗓',
    en: 'Calculate Working Days  🗓',
  },
  notCalculated: {
    ar: 'لم يتم الحساب بعد',
    en: 'Not yet calculated',
  },
  totalDays: {
    ar: (n, h) => `إجمالي أيام الدوام: ${n} يوم${h ? ` (مع ${h} إجازة)` : ''}`,
    en: (n, h) => `Total working days: ${n}${h ? ` (with ${h} holiday${h > 1 ? 's' : ''})` : ''}`,
  },

  // Holidays
  holidaysTitle: {
    ar: 'الإجازات والعطل الرسمية:',
    en: 'Official Holidays & Vacations:',
  },
  fromLabel: { ar: 'من:', en: 'From:' },
  toLabel:   { ar: 'إلى:', en: 'To:' },
  addBtn:    { ar: '+ أضف', en: '+ Add' },
  noHolidays: {
    ar: 'لا توجد إجازات مُضافة — سيتم حذف الجمعة والسبت فقط',
    en: 'No holidays added — only Friday & Saturday will be removed',
  },
  daysUnit: { ar: 'أيام', en: 'days' },
  invalidDate: {
    ar: 'يرجى إدخال التواريخ بالصيغة الصحيحة: dd/mm/yyyy\nمثال: 01/09/2025',
    en: 'Please enter dates in the correct format: dd/mm/yyyy\nExample: 01/09/2025',
  },
  endBeforeStart: {
    ar: 'تاريخ النهاية يجب أن يكون بعد تاريخ البداية.',
    en: 'End date must be after start date.',
  },

  // Right panel
  workingDaysTitle: {
    ar: 'أيام العمل المحسوبة',
    en: 'Calculated Working Days',
  },
  selectAll:   { ar: 'تحديد الكل',  en: 'Select All'   },
  deselectAll: { ar: 'إلغاء الكل',  en: 'Deselect All' },
  placeholder: {
    ar: "اضغط على 'احسب أيام العمل'\nلعرض قائمة أيام الدوام",
    en: "Press 'Calculate Working Days'\nto show the list",
  },
  noWorkingDays: {
    ar: 'لا توجد أيام دوام في هذا الشهر\n(كله إجازات أو عطل)',
    en: 'No working days in this month\n(all holidays or weekends)',
  },

  // Export
  exportBtn: { ar: 'تصدير ملف الوورد  📄', en: 'Export Word File  📄' },
  exportNoData: {
    ar: 'يرجى حساب أيام العمل أولاً.',
    en: 'Please calculate working days first.',
  },
  exportNoneSelected: {
    ar: 'لم تقم بتحديد أي يوم للتصدير.',
    en: 'No days selected for export.',
  },
  exportSuccess: {
    ar: (name) => `تم التصدير بنجاح: ${name}`,
    en: (name) => `Exported successfully: ${name}`,
  },

  // Status bar
  ready:       { ar: 'جاهز', en: 'Ready' },
  calculating: { ar: 'جاري الحساب...', en: 'Calculating...' },
  exporting:   { ar: 'جاري التصدير...', en: 'Exporting...' },
  calcDone: {
    ar: (n, m, y) => `تم الحساب بنجاح — ${n} يوم دوام لشهر ${m}/${y}`,
    en: (n, m, y) => `Calculated successfully — ${n} working days for ${m}/${y}`,
  },
  holidayAdded: {
    ar: (s, e) => `تمت إضافة إجازة: ${s} → ${e}`,
    en: (s, e) => `Holiday added: ${s} → ${e}`,
  },
  holidayRemoved: {
    ar: (s, e) => `تم حذف الإجازة: ${s} → ${e}`,
    en: (s, e) => `Holiday removed: ${s} → ${e}`,
  },

  // Version
  version: { ar: 'v2.0 — Arabic Academic Scheduler', en: 'v2.0 — Academic Scheduler' },
};

/**
 * Get a translated string.
 * @param {string} key  - Key from translations
 * @param {string} lang - 'ar' | 'en'
 * @param {...any} args - Optional args for function-valued translations
 */
export function t(key, lang, ...args) {
  const entry = translations[key];
  if (!entry) return key;
  const val = entry[lang] ?? entry['en'];
  return typeof val === 'function' ? val(...args) : val;
}
