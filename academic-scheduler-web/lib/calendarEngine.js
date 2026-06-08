/**
 * calendarEngine.js
 * -----------------
 * JavaScript port of src/calendar_engine.py
 * Exact same filtering pipeline:
 *   1. Generate every day in the requested month
 *   2. Remove Saudi weekends: Friday (5) and Saturday (6) in JS Date
 *   3. Remove dates in any holiday range
 *
 * Note: JS Date.getDay() → 0=Sun, 1=Mon, 2=Tue, 3=Wed, 4=Thu, 5=Fri, 6=Sat
 * Python weekday()       → 0=Mon, 1=Tue, 2=Wed, 3=Thu, 4=Fri, 5=Sat, 6=Sun
 */

// ─────────────────────────────────────────────────────────────
// Arabic / English locale helpers
// ─────────────────────────────────────────────────────────────

export const ARABIC_WEEKDAY_NAMES = {
  0: 'الأحد',     // Sunday
  1: 'الاثنين',   // Monday
  2: 'الثلاثاء',  // Tuesday
  3: 'الأربعاء',  // Wednesday
  4: 'الخميس',    // Thursday
  5: 'الجمعة',    // Friday  — Saudi weekend
  6: 'السبت',     // Saturday — Saudi weekend
};

export const ENGLISH_WEEKDAY_NAMES = {
  0: 'Sunday',
  1: 'Monday',
  2: 'Tuesday',
  3: 'Wednesday',
  4: 'Thursday',
  5: 'Friday',
  6: 'Saturday',
};

export const ARABIC_MONTH_NAMES = {
  1:  'يناير',
  2:  'فبراير',
  3:  'مارس',
  4:  'أبريل',
  5:  'مايو',
  6:  'يونيو',
  7:  'يوليو',
  8:  'أغسطس',
  9:  'سبتمبر',
  10: 'أكتوبر',
  11: 'نوفمبر',
  12: 'ديسمبر',
};

export const ENGLISH_MONTH_NAMES = {
  1:  'January',
  2:  'February',
  3:  'March',
  4:  'April',
  5:  'May',
  6:  'June',
  7:  'July',
  8:  'August',
  9:  'September',
  10: 'October',
  11: 'November',
  12: 'December',
};

/**
 * Return a human-readable label for a date.
 * Arabic: "الأحد، 05 أكتوبر"
 * English: "Sunday, 05 October"
 */
export function formatDateArabic(dateObj) {
  const day = dateObj.getDay();         // 0=Sun … 6=Sat
  const d   = String(dateObj.getDate()).padStart(2, '0');
  const m   = dateObj.getMonth() + 1;   // 0-indexed → 1-indexed
  return `${ARABIC_WEEKDAY_NAMES[day]}، ${d} ${ARABIC_MONTH_NAMES[m]}`;
}

export function formatDateEnglish(dateObj) {
  const day = dateObj.getDay();
  const d   = String(dateObj.getDate()).padStart(2, '0');
  const m   = dateObj.getMonth() + 1;
  return `${ENGLISH_WEEKDAY_NAMES[day]}, ${d} ${ENGLISH_MONTH_NAMES[m]}`;
}

export function formatDate(dateObj, lang) {
  return lang === 'ar' ? formatDateArabic(dateObj) : formatDateEnglish(dateObj);
}

// ─────────────────────────────────────────────────────────────
// Holiday range check
// ─────────────────────────────────────────────────────────────

/** Returns true if dateObj falls within any [start, end] holiday range */
function isHoliday(dateObj, holidayRanges) {
  const t = dateObj.getTime();
  return holidayRanges.some(({ start, end }) => {
    return t >= start.getTime() && t <= end.getTime();
  });
}

// ─────────────────────────────────────────────────────────────
// Core filter — public API
// ─────────────────────────────────────────────────────────────

/**
 * Return the ordered array of valid working days for year/month.
 *
 * @param {number} year          - Four-digit year
 * @param {number} month         - Month 1–12
 * @param {Array}  holidayRanges - Array of { start: Date, end: Date }
 * @returns {Date[]} Sorted working days
 */
export function getWorkingDays(year, month, holidayRanges = []) {
  const daysInMonth = new Date(year, month, 0).getDate(); // month is 1-based

  const allDays = [];
  for (let d = 1; d <= daysInMonth; d++) {
    allDays.push(new Date(year, month - 1, d));
  }

  // Step 2: Remove Saudi weekends — Friday (5) and Saturday (6)
  const working = allDays.filter(d => {
    const dow = d.getDay();
    return dow !== 5 && dow !== 6;
  });

  // Step 3: Remove holiday dates
  return working.filter(d => !isHoliday(d, holidayRanges));
}

/**
 * Parse a dd/mm/yyyy string into a Date object at midnight local time.
 * Returns null if invalid.
 */
export function parseDateInput(str) {
  if (!str || str === 'dd/mm/yyyy') return null;
  const parts = str.trim().split(/[\/\-]/);
  if (parts.length !== 3) return null;
  let day, month, year;
  // Support dd/mm/yyyy and yyyy-mm-dd
  if (parts[0].length === 4) {
    [year, month, day] = parts.map(Number);
  } else {
    [day, month, year] = parts.map(Number);
  }
  if (!day || !month || !year) return null;
  const d = new Date(year, month - 1, day);
  if (isNaN(d.getTime())) return null;
  return d;
}

/** Format a Date as dd/mm/yyyy */
export function formatInputDate(dateObj) {
  const d = String(dateObj.getDate()).padStart(2, '0');
  const m = String(dateObj.getMonth() + 1).padStart(2, '0');
  return `${d}/${m}/${dateObj.getFullYear()}`;
}
