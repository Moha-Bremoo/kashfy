"""
main.py
-------
Entry point: Arabic Academic Scheduler Desktop Application

UI Layout:
  ┌───────────────────────────────────────────────────────────────────┐
  │  [Header: App Title]                                              │
  ├──────────────────────────────┬────────────────────────────────────┤
  │  LEFT PANEL                  │  RIGHT PANEL (Scrollable)          │
  │  ─────────────────           │  ─────────────────────────         │
  │  ملف قالب الوورد  [استعراض] │  [✓] الأحد، 01 يونيو              │
  │  ─────────────────           │  [✓] الاثنين، 02 يونيو            │
  │  السنة / الشهر dropdowns     │  ...                               │
  │  [احسب أيام العمل]           │                                    │
  │  ─────────────────           │                                    │
  │  ▾ إضافة إجازة يدوية         │                                    │
  │    من: dd/mm/yyyy            │                                    │
  │    إلى: dd/mm/yyyy           │                                    │
  │    [+ أضف]  [قائمة الإجازات] │                                    │
  │  ─────────────────           │                                    │
  │  [تصدير ملف الوورد]          │                                    │
  └──────────────────────────────┴────────────────────────────────────┘
"""

import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, timedelta
from pathlib import Path


# ── Add project root to sys.path so src.* imports work ──────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.calendar_engine import (
    get_working_days,
    format_date_arabic,
    ARABIC_MONTH_NAMES,
)
from src.docx_injector import inject_and_export


# ─────────────────────────────────────────────────────────────
# Theme / colour constants
# ─────────────────────────────────────────────────────────────
NAVY        = "#0F2557"
NAVY_LIGHT  = "#1A376C"
IVORY       = "#F5F0E8"
IVORY_DARK  = "#E8E0CE"
GOLD        = "#C8A951"
WHITE       = "#FFFFFF"
TEXT_DARK   = "#0A1A40"
TEXT_MID    = "#3A4A6A"
RED_ERR     = "#B71C1C"
ROW_EVEN    = "#EEF2FF"
ROW_ODD     = "#F8F9FF"
HOL_BG      = "#FFF3E0"     # Warm tint for holiday list rows

FONT_ARABIC = "Traditional Arabic"
FONT_UI     = "Helvetica Neue"


# ─────────────────────────────────────────────────────────────
# Main Application Window
# ─────────────────────────────────────────────────────────────

class AcademicSchedulerApp(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("Arabic Academic Scheduler — جدول الدوام الأكاديمي")
        self.geometry("980x720")
        self.minsize(820, 580)
        self.configure(bg=IVORY)
        self.resizable(True, True)

        # ── Internal state ──────────────────────────────────────────────
        self._day_entries: list[dict] = []

        # Holiday ranges added manually by the user: list of (start, end) date tuples
        self._manual_holidays: list[tuple[date, date]] = []

        # ── Word template path ──────────────────────────────────────────
        # Auto-detect: prefer the user's uploaded كشف الحضور.docx
        _uploaded = PROJECT_ROOT / "templates" / "كشف الحضور.docx"
        _fallback = PROJECT_ROOT / "templates" / "formal_template.docx"
        if _uploaded.exists():
            _default_tmpl = _uploaded
        elif _fallback.exists():
            _default_tmpl = _fallback
        else:
            _default_tmpl = Path("")
        self._tmpl_path_var = tk.StringVar(value=str(_default_tmpl))

        # ── Build UI ────────────────────────────────────────────────────
        self._build_styles()
        self._build_header()
        self._build_panels()
        self._build_status_bar()

    # ─── ttk Style Sheet ─────────────────────────────────────────────────

    def _build_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("Navy.TFrame",   background=NAVY)
        style.configure("Ivory.TFrame",  background=IVORY)
        style.configure("Panel.TFrame",  background=IVORY_DARK, relief="flat", borderwidth=0)
        style.configure("Hol.TFrame",    background=HOL_BG,     relief="flat", borderwidth=0)

        style.configure("Header.TLabel",    background=NAVY,       foreground=WHITE,    font=(FONT_ARABIC, 20, "bold"))
        style.configure("SubHeader.TLabel", background=NAVY,       foreground=GOLD,     font=(FONT_ARABIC, 11))
        style.configure("PanelTitle.TLabel",background=IVORY_DARK, foreground=NAVY,     font=(FONT_ARABIC, 13, "bold"))
        style.configure("SectionLbl.TLabel",background=IVORY_DARK, foreground=NAVY_LIGHT,font=(FONT_ARABIC, 11, "bold"))
        style.configure("FieldLabel.TLabel",background=IVORY_DARK, foreground=TEXT_DARK, font=(FONT_ARABIC, 11))
        style.configure("Status.TLabel",    background=NAVY,       foreground=GOLD,     font=(FONT_UI, 9))
        style.configure("Count.TLabel",     background=IVORY_DARK, foreground=TEXT_MID, font=(FONT_ARABIC, 10))
        style.configure("HolLabel.TLabel",  background=HOL_BG,     foreground=TEXT_DARK,font=(FONT_ARABIC, 10))

        style.configure("TCombobox", fieldbackground=WHITE, background=IVORY,
                        foreground=TEXT_DARK, font=(FONT_ARABIC, 11))
        style.map("TCombobox", fieldbackground=[("readonly", WHITE)])

        style.configure("Calc.TButton",   background=NAVY_LIGHT, foreground=WHITE,
                        font=(FONT_ARABIC, 12, "bold"), relief="flat", padding=(10, 7))
        style.map("Calc.TButton",
                  background=[("active", GOLD), ("pressed", NAVY)],
                  foreground=[("active", NAVY)])

        style.configure("Export.TButton", background=GOLD, foreground=NAVY,
                        font=(FONT_ARABIC, 12, "bold"), relief="flat", padding=(10, 7))
        style.map("Export.TButton",
                  background=[("active", NAVY_LIGHT), ("pressed", NAVY)],
                  foreground=[("active", WHITE)])

        style.configure("Mini.TButton",   background=IVORY,      foreground=NAVY,
                        font=(FONT_ARABIC, 10), relief="flat", padding=(4, 2))
        style.map("Mini.TButton", background=[("active", IVORY_DARK)])

        style.configure("Add.TButton",    background="#2E7D32",   foreground=WHITE,
                        font=(FONT_ARABIC, 10, "bold"), relief="flat", padding=(5, 3))
        style.map("Add.TButton",  background=[("active", "#1B5E20")])

        style.configure("Del.TButton",    background=RED_ERR,    foreground=WHITE,
                        font=(FONT_UI, 9, "bold"), relief="flat", padding=(3, 2))
        style.map("Del.TButton",  background=[("active", "#7F0000")])

        style.configure("Gold.TSeparator", background=GOLD)

    # ─── Header ──────────────────────────────────────────────────────────

    def _build_header(self) -> None:
        hf = ttk.Frame(self, style="Navy.TFrame", height=76)
        hf.pack(fill="x", side="top")
        hf.pack_propagate(False)
        ttk.Label(hf, text="جدول الدوام الأكاديمي", style="Header.TLabel").pack(pady=(12, 0))
        ttk.Label(hf, text="تصفية أيام العمل وتصدير كشف الحضور الرسمي", style="SubHeader.TLabel").pack(pady=(2, 10))
        ttk.Separator(self, orient="horizontal", style="Gold.TSeparator").pack(fill="x")

    # ─── Main two-panel layout ────────────────────────────────────────────

    def _build_panels(self) -> None:
        body = ttk.Frame(self, style="Ivory.TFrame")
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=0, minsize=310)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        self._build_left_panel(body)
        self._build_right_panel(body)

    # ─── LEFT PANEL ──────────────────────────────────────────────────────

    def _build_left_panel(self, parent) -> None:
        left = ttk.Frame(parent, style="Panel.TFrame", width=310)
        left.grid(row=0, column=0, sticky="nsew", padx=(10, 6), pady=10)
        left.pack_propagate(False)

        ttk.Label(left, text="إعدادات الجدول", style="PanelTitle.TLabel").pack(
            pady=(14, 4), padx=16, anchor="e"
        )
        ttk.Separator(left, orient="horizontal").pack(fill="x", padx=16, pady=2)

        # ── Word template picker ──────────────────────────────────────
        ttk.Label(left, text="ملف قالب الوورد (.docx):", style="FieldLabel.TLabel").pack(
            anchor="e", padx=16, pady=(10, 2)
        )
        tmpl_row = ttk.Frame(left, style="Panel.TFrame")
        tmpl_row.pack(fill="x", padx=16, pady=(0, 4))
        ttk.Button(tmpl_row, text="استعراض", style="Mini.TButton",
                   command=self._browse_template).pack(side="left", padx=(0, 6))
        self._tmpl_name_var = tk.StringVar(value=self._short_name(self._tmpl_path_var.get()))
        tk.Label(tmpl_row, textvariable=self._tmpl_name_var,
                 bg=IVORY_DARK, fg=TEXT_MID, font=(FONT_ARABIC, 9),
                 anchor="e", justify="right").pack(side="right", fill="x", expand=True)

        ttk.Separator(left, orient="horizontal").pack(fill="x", padx=16, pady=6)

        # ── Year / Month selectors ────────────────────────────────────
        ttk.Label(left, text="السنة الميلادية:", style="FieldLabel.TLabel").pack(
            anchor="e", padx=16, pady=(2, 2)
        )
        current_year = date.today().year
        self._year_var = tk.StringVar(value=str(current_year))
        ttk.Combobox(left, textvariable=self._year_var,
                     values=[str(y) for y in range(current_year - 3, current_year + 5)],
                     state="readonly", justify="center", width=16).pack(padx=16, pady=(0, 6))

        ttk.Label(left, text="الشهر:", style="FieldLabel.TLabel").pack(
            anchor="e", padx=16, pady=(2, 2)
        )
        month_display = [f"{ARABIC_MONTH_NAMES[m]} ({m:02d})" for m in range(1, 13)]
        self._month_var = tk.StringVar(value=month_display[date.today().month - 1])
        ttk.Combobox(left, textvariable=self._month_var, values=month_display,
                     state="readonly", justify="center", width=22).pack(padx=16, pady=(0, 6))

        ttk.Button(left, text="احسب أيام العمل  🗓", style="Calc.TButton",
                   command=self._on_calculate).pack(fill="x", padx=16, pady=(4, 4))

        self._count_var = tk.StringVar(value="لم يتم الحساب بعد")
        ttk.Label(left, textvariable=self._count_var, style="Count.TLabel").pack(
            anchor="e", padx=16, pady=(0, 2)
        )

        ttk.Separator(left, orient="horizontal").pack(fill="x", padx=16, pady=6)

        # ── Manual holiday entry section ──────────────────────────────
        self._build_holiday_section(left)

        # Spacer
        ttk.Frame(left, style="Panel.TFrame").pack(fill="both", expand=True)
        ttk.Separator(left, orient="horizontal").pack(fill="x", padx=16, pady=6)

        ttk.Button(left, text="تصدير ملف الوورد  📄", style="Export.TButton",
                   command=self._on_export).pack(fill="x", padx=16, pady=(0, 14))

    def _build_holiday_section(self, parent) -> None:
        """
        Collapsible manual holiday section.
        Lets the user type a start and end date (dd/mm/yyyy) and add holiday
        ranges to be excluded from the working-day calculation, since the
        university calendar is an image/PDF rather than a machine-readable file.
        """
        # Section label
        ttk.Label(parent, text="الإجازات والعطل الرسمية:", style="SectionLbl.TLabel").pack(
            anchor="e", padx=16, pady=(0, 4)
        )

        # Date entry row
        entry_frame = ttk.Frame(parent, style="Panel.TFrame")
        entry_frame.pack(fill="x", padx=16, pady=(0, 4))

        # "من" (from) label + entry
        tk.Label(entry_frame, text="من:", bg=IVORY_DARK, fg=TEXT_DARK,
                 font=(FONT_ARABIC, 10)).pack(side="right", padx=(4, 2))
        self._hol_from_var = tk.StringVar()
        from_entry = tk.Entry(entry_frame, textvariable=self._hol_from_var,
                              width=11, justify="center", font=(FONT_UI, 10),
                              bg=WHITE, fg=TEXT_DARK, relief="solid", bd=1)
        from_entry.pack(side="right", padx=(0, 6))
        from_entry.insert(0, "dd/mm/yyyy")
        from_entry.bind("<FocusIn>",  lambda e: self._clear_placeholder(from_entry, "dd/mm/yyyy"))
        from_entry.bind("<FocusOut>", lambda e: self._restore_placeholder(from_entry, "dd/mm/yyyy"))

        # "إلى" (to) label + entry
        tk.Label(entry_frame, text="إلى:", bg=IVORY_DARK, fg=TEXT_DARK,
                 font=(FONT_ARABIC, 10)).pack(side="right", padx=(4, 2))
        self._hol_to_var = tk.StringVar()
        to_entry = tk.Entry(entry_frame, textvariable=self._hol_to_var,
                            width=11, justify="center", font=(FONT_UI, 10),
                            bg=WHITE, fg=TEXT_DARK, relief="solid", bd=1)
        to_entry.pack(side="right", padx=(0, 4))
        to_entry.insert(0, "dd/mm/yyyy")
        to_entry.bind("<FocusIn>",  lambda e: self._clear_placeholder(to_entry, "dd/mm/yyyy"))
        to_entry.bind("<FocusOut>", lambda e: self._restore_placeholder(to_entry, "dd/mm/yyyy"))

        # Add button
        ttk.Button(entry_frame, text="+ أضف", style="Add.TButton",
                   command=self._add_holiday).pack(side="left", padx=(4, 0))

        # Holiday list canvas (scrollable, max ~120px tall)
        self._hol_list_frame = tk.Frame(parent, bg=HOL_BG)
        self._hol_list_frame.pack(fill="x", padx=16, pady=(2, 0))

        # Initial hint label
        self._hol_hint = tk.Label(
            self._hol_list_frame,
            text="لا توجد إجازات مُضافة — سيتم حذف الجمعة والسبت فقط",
            bg=HOL_BG, fg=TEXT_MID, font=(FONT_ARABIC, 9),
            wraplength=240, justify="right",
        )
        self._hol_hint.pack(anchor="e", padx=4, pady=4)

    # ─── RIGHT PANEL (Scrollable checklist) ──────────────────────────────

    def _build_right_panel(self, parent) -> None:
        right_outer = ttk.Frame(parent, style="Ivory.TFrame")
        right_outer.grid(row=0, column=1, sticky="nsew", padx=(6, 10), pady=10)

        top_bar = ttk.Frame(right_outer, style="Ivory.TFrame")
        top_bar.pack(fill="x")
        ttk.Label(top_bar, text="أيام العمل المحسوبة", style="PanelTitle.TLabel").pack(
            side="right", padx=12, pady=(12, 4)
        )
        btn_frame = ttk.Frame(top_bar, style="Ivory.TFrame")
        btn_frame.pack(side="left", padx=8, pady=(12, 4))
        ttk.Button(btn_frame, text="تحديد الكل",  style="Mini.TButton", command=self._select_all).pack(side="left", padx=2)
        ttk.Button(btn_frame, text="إلغاء الكل",  style="Mini.TButton", command=self._deselect_all).pack(side="left", padx=2)

        ttk.Separator(right_outer, orient="horizontal").pack(fill="x", padx=8)

        canvas_frame = ttk.Frame(right_outer, style="Ivory.TFrame")
        canvas_frame.pack(fill="both", expand=True, padx=8, pady=6)

        self._canvas = tk.Canvas(canvas_frame, bg=IVORY, highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="left", fill="y")
        self._canvas.pack(side="right", fill="both", expand=True)

        self._scroll_frame = ttk.Frame(self._canvas, style="Ivory.TFrame")
        self._canvas_window = self._canvas.create_window((0, 0), window=self._scroll_frame, anchor="nw")

        self._scroll_frame.bind("<Configure>", lambda e: self._canvas.configure(
            scrollregion=self._canvas.bbox("all")))
        self._canvas.bind("<Configure>", lambda e: self._canvas.itemconfig(
            self._canvas_window, width=e.width))
        self._canvas.bind_all("<MouseWheel>", self._on_mouse_wheel)
        self._canvas.bind_all("<Button-4>",   self._on_mouse_wheel)
        self._canvas.bind_all("<Button-5>",   self._on_mouse_wheel)

        self._placeholder_lbl = tk.Label(
            self._scroll_frame,
            text="اضغط على 'احسب أيام العمل'\nلعرض قائمة أيام الدوام",
            bg=IVORY, fg=TEXT_MID, font=(FONT_ARABIC, 13),
            justify="center", wraplength=360,
        )
        self._placeholder_lbl.pack(pady=80)

    def _build_status_bar(self) -> None:
        ttk.Separator(self, orient="horizontal", style="Gold.TSeparator").pack(fill="x")
        sf = ttk.Frame(self, style="Navy.TFrame", height=26)
        sf.pack(fill="x", side="bottom")
        sf.pack_propagate(False)
        self._status_var = tk.StringVar(value="جاهز")
        ttk.Label(sf, textvariable=self._status_var, style="Status.TLabel").pack(side="right", padx=14, pady=4)
        ttk.Label(sf, text="v1.1 — Arabic Academic Scheduler", style="Status.TLabel").pack(side="left", padx=14, pady=4)

    # ─── Scroll helpers ───────────────────────────────────────────────────

    def _on_mouse_wheel(self, event) -> None:
        if event.num == 4:
            self._canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self._canvas.yview_scroll(1, "units")
        else:
            self._canvas.yview_scroll(-1 if event.delta > 0 else 1, "units")

    # ─── Placeholder helpers ──────────────────────────────────────────────

    @staticmethod
    def _clear_placeholder(entry: tk.Entry, placeholder: str) -> None:
        if entry.get() == placeholder:
            entry.delete(0, "end")
            entry.config(fg=TEXT_DARK)

    @staticmethod
    def _restore_placeholder(entry: tk.Entry, placeholder: str) -> None:
        if not entry.get().strip():
            entry.insert(0, placeholder)
            entry.config(fg=TEXT_MID)

    # ─── File-picker helpers ──────────────────────────────────────────────

    @staticmethod
    def _short_name(path_str: str, max_len: int = 26) -> str:
        if not path_str:
            return "— لم يُحدَّد —"
        name = Path(path_str).name
        return name if len(name) <= max_len else "…" + name[-(max_len - 1):]

    def _browse_template(self) -> None:
        chosen = filedialog.askopenfilename(
            title="اختر ملف قالب الوورد",
            initialdir=str(PROJECT_ROOT / "templates"),
            filetypes=[("Word documents", "*.docx"), ("All files", "*.*")],
        )
        if chosen:
            self._tmpl_path_var.set(chosen)
            self._tmpl_name_var.set(self._short_name(chosen))
            self._status_var.set(f"تم تحديد القالب: {Path(chosen).name}")

    # ─── Holiday management ───────────────────────────────────────────────

    def _parse_date_entry(self, value: str) -> date | None:
        """Parse dd/mm/yyyy → date, returns None on failure."""
        value = value.strip()
        if value == "dd/mm/yyyy" or not value:
            return None
        for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"):
            try:
                from datetime import datetime
                return datetime.strptime(value, fmt).date()
            except ValueError:
                continue
        return None

    def _add_holiday(self) -> None:
        """Validate inputs and add a holiday range to the list."""
        from_val = self._hol_from_var.get().strip()
        to_val   = self._hol_to_var.get().strip()

        start = self._parse_date_entry(from_val)
        end   = self._parse_date_entry(to_val)

        if start is None or end is None:
            messagebox.showwarning(
                "تنبيه",
                "يرجى إدخال التواريخ بالصيغة الصحيحة: dd/mm/yyyy\n"
                "مثال:  01/09/2025"
            )
            return

        if end < start:
            messagebox.showwarning("تنبيه", "تاريخ النهاية يجب أن يكون بعد تاريخ البداية.")
            return

        self._manual_holidays.append((start, end))
        self._refresh_holiday_list()
        # Clear entries
        self._hol_from_var.set("dd/mm/yyyy")
        self._hol_to_var.set("dd/mm/yyyy")
        self._status_var.set(f"تمت إضافة إجازة: {start} → {end}")

    def _remove_holiday(self, index: int) -> None:
        """Remove a holiday range by index."""
        if 0 <= index < len(self._manual_holidays):
            removed = self._manual_holidays.pop(index)
            self._refresh_holiday_list()
            self._status_var.set(f"تم حذف الإجازة: {removed[0]} → {removed[1]}")

    def _refresh_holiday_list(self) -> None:
        """Rebuild the holiday list display inside _hol_list_frame."""
        for widget in self._hol_list_frame.winfo_children():
            widget.destroy()

        if not self._manual_holidays:
            tk.Label(
                self._hol_list_frame,
                text="لا توجد إجازات مُضافة — سيتم حذف الجمعة والسبت فقط",
                bg=HOL_BG, fg=TEXT_MID, font=(FONT_ARABIC, 9),
                wraplength=240, justify="right",
            ).pack(anchor="e", padx=4, pady=4)
            return

        for i, (start, end) in enumerate(self._manual_holidays):
            row = tk.Frame(self._hol_list_frame, bg=HOL_BG)
            row.pack(fill="x", padx=2, pady=1)

            # Delete button on the left
            ttk.Button(row, text="✕", style="Del.TButton",
                       command=lambda idx=i: self._remove_holiday(idx)).pack(side="left", padx=(2, 4))

            # Date range label on the right
            label = f"{start.strftime('%d/%m/%Y')}  →  {end.strftime('%d/%m/%Y')}"
            days  = (end - start).days + 1
            tk.Label(row, text=f"{label}  ({days} أيام)",
                     bg=HOL_BG, fg=TEXT_DARK, font=(FONT_ARABIC, 9),
                     anchor="e", justify="right").pack(side="right", fill="x", expand=True, padx=4)

    # ─── Calculate event ──────────────────────────────────────────────────

    def _get_selected_year_month(self) -> tuple[int, int]:
        year      = int(self._year_var.get())
        month_raw = self._month_var.get()
        month     = int(month_raw.split("(")[-1].rstrip(")"))
        return year, month

    def _on_calculate(self) -> None:
        """
        1. Reads Year/Month from dropdowns.
        2. Gets working days (Fri+Sat removed) from the engine.
        3. Applies any manually-entered holiday ranges.
        4. Populates the right panel checklist.
        """
        try:
            year, month = self._get_selected_year_month()
            self._status_var.set(f"جاري الحساب للشهر {month}/{year} ...")
            self.update_idletasks()

            # Get base working days (weekends stripped, no JSON needed)
            # We pass no json path → engine uses its default; we then
            # additionally filter with our in-memory manual holidays.
            working_days = get_working_days(year, month, holiday_ranges=self._manual_holidays)

            self._populate_checklist(working_days)

            count = len(working_days)
            hol_count = len(self._manual_holidays)
            hol_note  = f" (مع {hol_count} إجازة مُضافة)" if hol_count else ""
            self._count_var.set(f"إجمالي أيام الدوام: {count} يوم{hol_note}")
            self._status_var.set(f"تم الحساب بنجاح — {count} يوم دوام لشهر {month}/{year}")

        except Exception as exc:
            messagebox.showerror("خطأ", f"حدث خطأ أثناء الحساب:\n{exc}")
            self._status_var.set("خطأ أثناء الحساب")

    # ─── Checklist population ─────────────────────────────────────────────

    def _populate_checklist(self, working_days: list) -> None:
        for widget in self._scroll_frame.winfo_children():
            widget.destroy()
        self._day_entries.clear()

        if not working_days:
            tk.Label(
                self._scroll_frame,
                text="لا توجد أيام دوام في هذا الشهر\n(كله إجازات أو عطل)",
                bg=IVORY, fg=RED_ERR, font=(FONT_ARABIC, 13), justify="center",
            ).pack(pady=60)
            return

        for i, d in enumerate(working_days):
            row_bg = ROW_EVEN if i % 2 == 0 else ROW_ODD
            row_frame = tk.Frame(self._scroll_frame, bg=row_bg)
            row_frame.pack(fill="x", padx=4, pady=1)

            var = tk.BooleanVar(value=True)

            tk.Label(row_frame, text=f"{i+1:02d}",
                     bg=NAVY_LIGHT, fg=WHITE, font=(FONT_UI, 10, "bold"),
                     width=3, relief="flat").pack(side="left", padx=(6, 0), pady=4)

            chk = tk.Checkbutton(
                row_frame, text=format_date_arabic(d), variable=var,
                onvalue=True, offvalue=False,
                bg=row_bg, fg=TEXT_DARK, selectcolor=WHITE,
                activebackground=row_bg, activeforeground=TEXT_DARK,
                font=(FONT_ARABIC, 12), anchor="e", justify="right",
                padx=8, pady=4, relief="flat", cursor="hand2",
            )
            chk.pack(side="right", fill="x", expand=True)
            self._day_entries.append({"date": d, "var": var})

        self._canvas.yview_moveto(0.0)

    def _select_all(self)   -> None:
        for e in self._day_entries: e["var"].set(True)

    def _deselect_all(self) -> None:
        for e in self._day_entries: e["var"].set(False)

    # ─── Export event ─────────────────────────────────────────────────────

    def _on_export(self) -> None:
        if not self._day_entries:
            messagebox.showwarning("تنبيه", "يرجى حساب أيام العمل أولاً.")
            return

        tmpl_path_str = self._tmpl_path_var.get().strip()
        if not tmpl_path_str:
            messagebox.showwarning("تنبيه", "يرجى تحديد ملف قالب الوورد أولاً.")
            return
        template_path = Path(tmpl_path_str)
        if not template_path.exists():
            messagebox.showerror("خطأ", f"ملف القالب غير موجود:\n{template_path}")
            return

        confirmed_days = [e["date"] for e in self._day_entries if e["var"].get()]
        if not confirmed_days:
            messagebox.showwarning("تنبيه", "لم تقم بتحديد أي يوم للتصدير.")
            return

        out_dir = filedialog.askdirectory(
            title="اختر مجلد الحفظ",
            initialdir=str(template_path.parent),
        )
        if not out_dir:
            return

        try:
            self._status_var.set("جاري تصدير ملف الوورد...")
            self.update_idletasks()

            output_path = inject_and_export(
                working_days  = confirmed_days,
                template_path = template_path,
                output_dir    = Path(out_dir),
            )

            self._status_var.set(f"تم التصدير بنجاح: {output_path.name}")
            messagebox.showinfo(
                "تم التصدير بنجاح ✅",
                f"تم حفظ الجدول في:\n{output_path}\n\n"
                f"عدد الأيام المُدرجة: {len(confirmed_days)} يوم"
            )

        except Exception as exc:
            messagebox.showerror("خطأ", f"حدث خطأ:\n{exc}")
            self._status_var.set("خطأ أثناء التصدير")


# ─────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────

def main():
    app = AcademicSchedulerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
