"""Widget kalender bulanan dengan penanda deadline dan tooltip saat hover.

- Setiap tanggal yang punya deadline menampilkan titik berwarna (maks. 3,
  warna sesuai priority; jika lebih dari 3 tugas, titik ketiga menjadi "+").
- Arahkan kursor ke tanggal itu untuk melihat nama tugasnya.

Widget ini murni tampilan: data dimasukkan lewat set_tasks(tasks).
"""

import calendar
import tkinter as tk
from datetime import date

import customtkinter as ctk

from .theme import DEFAULT_COLOR, PRIORITY_COLORS

GRAY_TEXT = ("gray40", "gray60")
TEXT_COLOR = ("gray10", "gray90")
CARD_COLOR = ("gray90", "gray17")
CELL_COLOR = ("gray86", "gray21")
CELL_HOVER = ("gray78", "gray28")
TODAY_COLOR = "#3E63DD"
TODAY_HOVER = "#5573E6"

MONTH_NAMES = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
               "Agustus", "September", "Oktober", "November", "Desember"]
WEEKDAYS = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
MAX_DOTS = 3
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}


class Tooltip:
    """Kotak kecil berisi teks yang muncul di dekat kursor."""

    HIDE_DELAY_MS = 60

    def __init__(self, parent):
        self.parent = parent
        self.window = None
        self.text = None
        self._hide_job = None

    def show(self, text, x_root, y_root):
        self._cancel_hide()
        if self.window is not None and self.text == text:
            self.window.wm_geometry(f"+{x_root + 16}+{y_root + 18}")
            return
        self.hide_now()

        window = tk.Toplevel(self.parent)
        window.wm_overrideredirect(True)  # tanpa judul/border jendela
        try:
            window.attributes("-topmost", True)
        except tk.TclError:
            pass
        tk.Label(window, text=text, justify="left", anchor="w",
                 bg="#1F1F23", fg="#FFFFFF", padx=12, pady=8,
                 borderwidth=1, relief="solid").pack()
        window.wm_geometry(f"+{x_root + 16}+{y_root + 18}")
        self.window = window
        self.text = text

    def schedule_hide(self):
        """Sembunyikan sebentar lagi (dibatalkan jika kursor masuk ke widget anak)."""
        self._cancel_hide()
        self._hide_job = self.parent.after(self.HIDE_DELAY_MS, self.hide_now)

    def hide_now(self):
        self._cancel_hide()
        if self.window is not None:
            try:
                self.window.destroy()
            except tk.TclError:
                pass
            self.window = None
            self.text = None

    def _cancel_hide(self):
        if self._hide_job is not None:
            try:
                self.parent.after_cancel(self._hide_job)
            except tk.TclError:
                pass
            self._hide_job = None


class CalendarView(ctk.CTkFrame):
    """Kalender bulanan.

    Args:
        parent: widget induk.
        on_date_click: fungsi(date_str) dipanggil saat tanggal diklik (YYYY-MM-DD).
    """

    def __init__(self, parent, on_date_click=None):
        super().__init__(parent, corner_radius=14, fg_color=CARD_COLOR)
        self.on_date_click = on_date_click

        today = date.today()
        self.year = today.year
        self.month = today.month
        self.tasks_by_date = {}   # {"YYYY-MM-DD": [task, ...]}
        self.tooltip = Tooltip(self)
        self._cells = []

        self._build_header()
        self._build_grid()
        self._build_legend()
        self._render_month()

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------
    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(16, 6))

        self.month_label = ctk.CTkLabel(header, text="", anchor="w",
                                        font=ctk.CTkFont(size=20, weight="bold"))
        self.month_label.pack(side="left")

        nav_style = dict(width=34, height=32, fg_color=("gray78", "gray28"),
                         hover_color=("gray70", "gray35"), text_color=TEXT_COLOR)
        ctk.CTkButton(header, text="›", command=lambda: self._shift_month(1),
                      **nav_style).pack(side="right")
        ctk.CTkButton(header, text="‹", command=lambda: self._shift_month(-1),
                      **nav_style).pack(side="right", padx=(0, 6))
        ctk.CTkButton(header, text="Today", width=64, height=32,
                      fg_color=("gray78", "gray28"), hover_color=("gray70", "gray35"),
                      text_color=TEXT_COLOR, command=self.go_to_today).pack(
            side="right", padx=(0, 10))

    def _build_grid(self):
        self.grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_frame.pack(fill="x", padx=14, pady=(0, 4))
        self.grid_frame.grid_columnconfigure(tuple(range(7)), weight=1, uniform="day")

        for col, name in enumerate(WEEKDAYS):
            ctk.CTkLabel(self.grid_frame, text=name, text_color=GRAY_TEXT,
                         font=ctk.CTkFont(size=12, weight="bold")).grid(
                row=0, column=col, pady=(0, 2))

        for index in range(42):  # 6 baris x 7 kolom, dibuat sekali lalu dipakai ulang
            row, col = divmod(index, 7)
            self._cells.append(self._make_cell(row + 1, col, index))

    def _make_cell(self, row, col, index):
        cell = ctk.CTkFrame(self.grid_frame, height=52, corner_radius=8,
                            fg_color="transparent")
        cell.grid(row=row, column=col, sticky="ew", padx=3, pady=3)
        cell.pack_propagate(False)  # tinggi sel tetap

        day_label = ctk.CTkLabel(cell, text="", anchor="w", text_color=TEXT_COLOR,
                                 font=ctk.CTkFont(size=13, weight="bold"))
        day_label.pack(anchor="w", padx=9, pady=(5, 0))

        dots_frame = ctk.CTkFrame(cell, fg_color="transparent", height=16)
        dots_frame.pack(anchor="w", padx=9)
        dots = []
        for _ in range(MAX_DOTS):
            dot = ctk.CTkLabel(dots_frame, text="", width=14, height=14,
                               text_color=DEFAULT_COLOR, font=ctk.CTkFont(size=11))
            dot.pack(side="left")
            dots.append(dot)

        state = {"cell": cell, "day_label": day_label, "dots": dots,
                 "date": None, "tooltip": None,
                 "base": "transparent", "hover": "transparent"}

        # Pasang event hover/klik pada sel DAN semua widget di dalamnya
        for widget in [cell, day_label, dots_frame, *dots]:
            widget.bind("<Enter>", lambda e, i=index: self._on_enter(i, e), add="+")
            widget.bind("<Leave>", lambda e, i=index: self._on_leave(i), add="+")
            widget.bind("<Button-1>", lambda e, i=index: self._on_click(i), add="+")
        return state

    def _build_legend(self):
        legend = ctk.CTkFrame(self, fg_color="transparent")
        legend.pack(fill="x", padx=20, pady=(2, 14))
        ctk.CTkLabel(legend, text="Deadline:", text_color=GRAY_TEXT,
                     font=ctk.CTkFont(size=12)).pack(side="left", padx=(0, 8))
        for priority in ("High", "Medium", "Low"):
            ctk.CTkLabel(legend, text="●", text_color=PRIORITY_COLORS[priority],
                         font=ctk.CTkFont(size=12)).pack(side="left")
            ctk.CTkLabel(legend, text=priority, text_color=GRAY_TEXT,
                         font=ctk.CTkFont(size=12)).pack(side="left", padx=(2, 12))

    # ------------------------------------------------------------------
    # Data & tampilan
    # ------------------------------------------------------------------
    def set_tasks(self, tasks):
        """Menerima daftar tugas (list of dict) dan menggambar ulang penanda deadline."""
        self.tasks_by_date = {}
        for task in tasks:
            self.tasks_by_date.setdefault(task.get("deadline", ""), []).append(task)
        self._render_month()

    def _render_month(self):
        self.tooltip.hide_now()
        self.month_label.configure(text=f"{MONTH_NAMES[self.month - 1]} {self.year}")

        weeks = calendar.Calendar(firstweekday=0).monthdayscalendar(self.year, self.month)
        while len(weeks) < 6:
            weeks.append([0] * 7)

        today = date.today()
        for row, week in enumerate(weeks):
            for col, day in enumerate(week):
                self._configure_cell(self._cells[row * 7 + col], day, today)

    def _configure_cell(self, state, day, today):
        if day == 0:  # sel kosong (di luar bulan ini)
            state.update(date=None, tooltip=None, base="transparent", hover="transparent")
            state["cell"].configure(fg_color="transparent")
            state["day_label"].configure(text="")
            for dot in state["dots"]:
                dot.configure(text="")
            return

        date_str = f"{self.year:04d}-{self.month:02d}-{day:02d}"
        is_today = (self.year, self.month, day) == (today.year, today.month, today.day)
        tasks = sorted(self.tasks_by_date.get(date_str, []),
                       key=lambda t: PRIORITY_ORDER.get(t.get("priority"), 3))

        base = TODAY_COLOR if is_today else CELL_COLOR
        hover = TODAY_HOVER if is_today else CELL_HOVER
        state.update(date=date_str, base=base, hover=hover,
                     tooltip="\n".join(f"•  {t['title']}" for t in tasks) or None)
        state["cell"].configure(fg_color=base)
        state["day_label"].configure(text=str(day),
                                     text_color="white" if is_today else TEXT_COLOR)

        for i, dot in enumerate(state["dots"]):
            if i >= len(tasks):
                dot.configure(text="")
            elif len(tasks) > MAX_DOTS and i == MAX_DOTS - 1:
                dot.configure(text="+", text_color="white" if is_today else GRAY_TEXT)
            else:
                dot.configure(text="●",
                              text_color=PRIORITY_COLORS.get(tasks[i].get("priority"),
                                                             DEFAULT_COLOR))

    # ------------------------------------------------------------------
    # Navigasi bulan
    # ------------------------------------------------------------------
    def _shift_month(self, delta):
        self.month += delta
        if self.month > 12:
            self.month, self.year = 1, self.year + 1
        elif self.month < 1:
            self.month, self.year = 12, self.year - 1
        self._render_month()

    def go_to_today(self):
        today = date.today()
        self.year, self.month = today.year, today.month
        self._render_month()

    # ------------------------------------------------------------------
    # Event hover & klik
    # ------------------------------------------------------------------
    def _on_enter(self, index, event):
        state = self._cells[index]
        if state["date"] is None:
            return
        state["cell"].configure(fg_color=state["hover"])
        if state["tooltip"]:
            self.tooltip.show(state["tooltip"], event.x_root, event.y_root)

    def _on_leave(self, index):
        state = self._cells[index]
        if state["date"] is None:
            return
        state["cell"].configure(fg_color=state["base"])
        self.tooltip.schedule_hide()

    def _on_click(self, index):
        date_str = self._cells[index]["date"]
        if date_str and self.on_date_click:
            self.on_date_click(date_str)
