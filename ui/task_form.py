"""Dialog form untuk menambah dan mengedit tugas."""

import tkinter as tk
from datetime import date

import customtkinter as ctk

from core import task_manager as tm
from core.storage import StorageError

GRAY_TEXT = ("gray40", "gray60")


class TaskForm(ctk.CTkToplevel):
    """Jendela form tugas.

    Args:
        parent: jendela induk.
        on_submit: fungsi(values: dict) yang dipanggil saat Save ditekan.
            Jika fungsi ini melempar ValueError/TaskNotFoundError/StorageError,
            pesannya ditampilkan di form dan dialog tidak ditutup.
        task: dict tugas untuk mode edit; None untuk mode tambah.
    """

    def __init__(self, parent, on_submit, task=None):
        super().__init__(parent)
        self.on_submit = on_submit
        self.task = task

        self.title("Edit Task" if task else "New Task")
        self.geometry("480x660")
        self.resizable(False, False)
        self.transient(parent)

        self._build_form()
        self.after(150, self._make_modal)

    # ------------------------------------------------------------------
    def _make_modal(self):
        """Membuat dialog modal (dipanggil setelah jendela tampil)."""
        try:
            self.grab_set()
            self.focus()
        except tk.TclError:
            pass  # abaikan jika jendela belum siap

    def _field_label(self, parent, text):
        ctk.CTkLabel(parent, text=text, text_color=GRAY_TEXT, anchor="w").pack(
            fill="x", pady=(10, 2))

    def _build_form(self):
        defaults = self.task or {
            "title": "", "description": "",
            "task_date": date.today().strftime(tm.DATE_FORMAT), "deadline": "",
            "priority": "Medium", "category": "General", "status": "Pending",
        }

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=28, pady=(20, 10))

        heading = "Edit Task" if self.task else "New Task"
        ctk.CTkLabel(body, text=heading, anchor="w",
                     font=ctk.CTkFont(size=22, weight="bold")).pack(fill="x")

        # Title
        self._field_label(body, "Title *")
        self.title_entry = ctk.CTkEntry(body, placeholder_text="Judul tugas")
        self.title_entry.insert(0, defaults["title"])
        self.title_entry.pack(fill="x")

        # Description
        self._field_label(body, "Description")
        self.description_box = ctk.CTkTextbox(body, height=80, border_width=2)
        self.description_box.insert("1.0", defaults["description"])
        self.description_box.pack(fill="x")

        # Dates (dua kolom)
        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x")
        row.grid_columnconfigure((0, 1), weight=1, uniform="dates")

        left = ctk.CTkFrame(row, fg_color="transparent")
        left.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self._field_label(left, "Task date (YYYY-MM-DD)")
        self.task_date_entry = ctk.CTkEntry(left, placeholder_text="2026-11-24")
        self.task_date_entry.insert(0, defaults["task_date"])
        self.task_date_entry.pack(fill="x")

        right = ctk.CTkFrame(row, fg_color="transparent")
        right.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        self._field_label(right, "Deadline (YYYY-MM-DD) *")
        self.deadline_entry = ctk.CTkEntry(right, placeholder_text="2026-11-27")
        self.deadline_entry.insert(0, defaults["deadline"])
        self.deadline_entry.pack(fill="x")

        # Priority & Status (dua kolom)
        row2 = ctk.CTkFrame(body, fg_color="transparent")
        row2.pack(fill="x")
        row2.grid_columnconfigure((0, 1), weight=1, uniform="choices")

        left2 = ctk.CTkFrame(row2, fg_color="transparent")
        left2.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self._field_label(left2, "Priority")
        self.priority_menu = ctk.CTkOptionMenu(left2, values=list(tm.VALID_PRIORITIES))
        self.priority_menu.set(defaults["priority"])
        self.priority_menu.pack(fill="x")

        right2 = ctk.CTkFrame(row2, fg_color="transparent")
        right2.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        self._field_label(right2, "Status")
        self.status_menu = ctk.CTkOptionMenu(right2, values=list(tm.VALID_STATUSES))
        self.status_menu.set(defaults["status"])
        self.status_menu.pack(fill="x")

        # Category
        self._field_label(body, "Category")
        self.category_entry = ctk.CTkEntry(body, placeholder_text="General")
        self.category_entry.insert(0, defaults["category"])
        self.category_entry.pack(fill="x")

        # Pesan error
        self.error_label = ctk.CTkLabel(body, text="", text_color="#E5484D",
                                        wraplength=420, justify="left", anchor="w")
        self.error_label.pack(fill="x", pady=(14, 0))

        # Tombol
        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.pack(fill="x", padx=28, pady=(0, 22))
        ctk.CTkButton(buttons, text="Cancel", width=110,
                      fg_color=("gray75", "gray30"), hover_color=("gray65", "gray25"),
                      text_color=("gray10", "gray90"),
                      command=self.destroy).pack(side="right", padx=(10, 0))
        ctk.CTkButton(buttons, text="Save", width=110,
                      command=self._submit).pack(side="right")

    # ------------------------------------------------------------------
    def _collect_values(self):
        """Mengumpulkan isi form menjadi dictionary."""
        return {
            "title": self.title_entry.get(),
            "description": self.description_box.get("1.0", "end").strip(),
            "task_date": self.task_date_entry.get(),
            "deadline": self.deadline_entry.get(),
            "priority": self.priority_menu.get(),
            "category": self.category_entry.get(),
            "status": self.status_menu.get(),
        }

    def _submit(self):
        """Mengirim data ke pemanggil; tampilkan error di form jika gagal."""
        try:
            self.on_submit(self._collect_values())
        except (ValueError, tm.TaskNotFoundError, StorageError) as err:
            self.error_label.configure(text=str(err))
            return
        self.destroy()
