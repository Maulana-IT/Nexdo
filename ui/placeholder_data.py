"""Data contoh (placeholder) agar UI bisa dilihat tanpa logic.

Strukturnya sama persis dengan data tugas di core. Tanggal dibuat relatif
terhadap hari ini supaya penanda deadline selalu muncul di kalender bulan ini.
Beberapa tugas sengaja memiliki deadline yang sama untuk menguji tooltip.

File ini TIDAK dipakai lagi setelah controller asli menggantikan PlaceholderController.
"""

from datetime import date, datetime, timedelta

DATE_FORMAT = "%Y-%m-%d"


def _day(offset):
    """Tanggal hari ini + offset hari, dalam format YYYY-MM-DD."""
    return (date.today() + timedelta(days=offset)).strftime(DATE_FORMAT)


def get_sample_tasks():
    """Mengembalikan list tugas contoh (list of dict)."""
    created = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    rows = [
        # (title, description, plan_offset, deadline_offset, priority, category, status)
        ("Mengerjakan tugas Python", "Membuat aplikasi task management", -2, 3, "High", "College", "Pending"),
        ("Laporan praktikum basis data", "Bab 1 sampai Bab 3", -1, 3, "Medium", "College", "In Progress"),
        ("Rapat tim NEXDO", "Bahas pembagian fitur", 0, 3, "High", "Project", "Pending"),
        ("Review kode rekan", "Cek modul storage", 0, 3, "Medium", "Project", "Pending"),
        ("Belanja bulanan", "", 1, 6, "Low", "Personal", "Pending"),
        ("Presentasi kelompok", "Siapkan slide dan demo", 2, 10, "High", "College", "In Progress"),
        ("Bayar tagihan internet", "", 5, 10, "Medium", "Personal", "Pending"),
        ("Latihan soal algoritma", "Latihan 10 soal", -6, -2, "Low", "College", "Completed"),
    ]
    tasks = []
    for index, (title, desc, plan, due, priority, category, status) in enumerate(rows, start=1):
        tasks.append({
            "id": index,
            "title": title,
            "description": desc,
            "task_date": _day(plan),
            "deadline": _day(due),
            "priority": priority,
            "category": category,
            "status": status,
            "created_at": created,
        })
    return tasks
