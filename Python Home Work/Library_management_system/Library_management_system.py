import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
from pathlib import Path

# =========================
# Database
# =========================

db_path = Path(__file__).resolve().parent / "library.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Available',
        borrower TEXT DEFAULT ''
    )
""")

conn.commit()

# =========================
# Main Window
# =========================

root = tk.Tk()
root.title("Library Management System")
root.geometry("1050x680")
root.minsize(900, 580)

BG = "#0f172a"
PANEL = "#1e293b"
INPUT = "#334155"
BLUE = "#2563eb"
GREEN = "#16a34a"
RED = "#dc2626"
WHITE = "#f8fafc"
MUTED = "#94a3b8"

root.configure(bg=BG)

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Library.Treeview",
    background=PANEL,
    fieldbackground=PANEL,
    foreground=WHITE,
    rowheight=34,
    font=("Segoe UI", 11),
    borderwidth=0
)

style.configure(
    "Library.Treeview.Heading",
    background=INPUT,
    foreground=WHITE,
    font=("Segoe UI", 11, "bold"),
    padding=8
)

style.map(
    "Library.Treeview",
    background=[("selected", BLUE)],
    foreground=[("selected", WHITE)]
)

# =========================
# Functions
# =========================

def refresh_books():
    for item in tree.get_children():
        tree.delete(item)

    keyword = search_var.get().strip()

    cursor.execute("""
        SELECT id, title, author, status, borrower
        FROM books
        WHERE title LIKE ? OR author LIKE ?
        ORDER BY id DESC
    """, (f"%{keyword}%", f"%{keyword}%"))

    for row in cursor.fetchall():
        tag = (
            "available"
            if row[3] == "Available"
            else "borrowed"
        )
        tree.insert("", "end", values=row, tags=(tag,))

    cursor.execute("SELECT COUNT(*) FROM books")
    total_var.set(str(cursor.fetchone()[0]))

    cursor.execute("""
        SELECT COUNT(*) FROM books
        WHERE status = 'Available'
    """)
    available_var.set(str(cursor.fetchone()[0]))

    cursor.execute("""
        SELECT COUNT(*) FROM books
        WHERE status = 'Borrowed'
    """)
    borrowed_var.set(str(cursor.fetchone()[0]))


def clear_fields():
    title_entry.delete(0, tk.END)
    author_entry.delete(0, tk.END)


def add_book():
    title = title_entry.get().strip()
    author = author_entry.get().strip()

    if not title or not author:
        messagebox.showwarning(
            "Warning", "Enter title and author."
        )
        return

    cursor.execute("""
        INSERT INTO books (title, author)
        VALUES (?, ?)
    """, (title, author))

    conn.commit()
    clear_fields()
    search_var.set("")
    refresh_books()

    messagebox.showinfo("Success", "Book added!")


def get_selected():
    selected = tree.selection()

    if not selected:
        messagebox.showwarning(
            "Warning", "Select a book first."
        )
        return None

    return tree.item(selected[0], "values")


def update_book():
    book = get_selected()

    if book is None:
        return

    title = title_entry.get().strip()
    author = author_entry.get().strip()

    if not title or not author:
        messagebox.showwarning(
            "Warning", "Enter title and author."
        )
        return

    cursor.execute("""
        UPDATE books
        SET title = ?, author = ?
        WHERE id = ?
    """, (title, author, book[0]))

    conn.commit()
    clear_fields()
    refresh_books()

    messagebox.showinfo("Success", "Book updated!")


def delete_book():
    book = get_selected()

    if book is None:
        return

    if book[3] == "Borrowed":
        messagebox.showwarning(
            "Warning", "Return the book before deleting."
        )
        return

    if messagebox.askyesno(
        "Confirm", "Delete this book?"
    ):
        cursor.execute(
            "DELETE FROM books WHERE id = ?",
            (book[0],)
        )
        conn.commit()
        clear_fields()
        refresh_books()


def borrow_book():
    book = get_selected()

    if book is None:
        return

    if book[3] == "Borrowed":
        messagebox.showwarning(
            "Warning", "Book is already borrowed."
        )
        return

    name = simpledialog.askstring(
        "Borrow Book",
        "Enter borrower name:",
        parent=root
    )

    if not name or not name.strip():
        return

    cursor.execute("""
        UPDATE books
        SET status = 'Borrowed', borrower = ?
        WHERE id = ?
    """, (name.strip(), book[0]))

    conn.commit()
    refresh_books()

    messagebox.showinfo("Success", "Book borrowed!")


def return_book():
    book = get_selected()

    if book is None:
        return

    if book[3] == "Available":
        messagebox.showwarning(
            "Warning", "This book is already available."
        )
        return

    cursor.execute("""
        UPDATE books
        SET status = 'Available', borrower = ''
        WHERE id = ?
    """, (book[0],))

    conn.commit()
    refresh_books()

    messagebox.showinfo("Success", "Book returned!")


def on_select(event):
    selected = tree.selection()

    if not selected:
        return

    book = tree.item(selected[0], "values")

    clear_fields()
    title_entry.insert(0, book[1])
    author_entry.insert(0, book[2])


def close_app():
    conn.close()
    root.destroy()


# =========================
# Reusable Button
# =========================

def make_button(parent, text, command, color=BLUE):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg=WHITE,
        activebackground=color,
        activeforeground=WHITE,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        padx=16,
        pady=9,
        borderwidth=0
    )


# =========================
# Header
# =========================

header = tk.Frame(root, bg=BG)
header.pack(fill="x", padx=25, pady=(18, 8))

tk.Label(
    header,
    text="Library Management System",
    font=("Segoe UI", 23, "bold"),
    bg=BG,
    fg=WHITE
).pack(anchor="w")

tk.Label(
    header,
    text="Book Dashboard",
    font=("Segoe UI", 11),
    bg=BG,
    fg=MUTED
).pack(anchor="w")


# =========================
# Statistics Cards
# =========================

total_var = tk.StringVar(value="0")
available_var = tk.StringVar(value="0")
borrowed_var = tk.StringVar(value="0")

stats_frame = tk.Frame(root, bg=BG)
stats_frame.pack(fill="x", padx=25, pady=10)

def make_card(parent, label, variable, color):
    card = tk.Frame(parent, bg=PANEL)
    card.pack(
        side="left", fill="both",
        expand=True, padx=5
    )

    tk.Frame(card, bg=color, height=4).pack(fill="x")

    tk.Label(
        card,
        text=label,
        bg=PANEL,
        fg=MUTED,
        font=("Segoe UI", 11)
    ).pack(pady=(8, 0))

    tk.Label(
        card,
        textvariable=variable,
        bg=PANEL,
        fg=color,
        font=("Segoe UI", 22, "bold")
    ).pack(pady=(0, 8))


make_card(stats_frame, "Total Books", total_var, "#60a5fa")
make_card(stats_frame, "Available", available_var, "#4ade80")
make_card(stats_frame, "Borrowed", borrowed_var, "#fbbf24")


# =========================
# Book Form
# =========================

form = tk.Frame(root, bg=PANEL)
form.pack(fill="x", padx=30, pady=10)

tk.Label(
    form, text="Book Title",
    bg=PANEL, fg=WHITE,
    font=("Segoe UI", 10)
).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 3))

tk.Label(
    form, text="Author Name",
    bg=PANEL, fg=WHITE,
    font=("Segoe UI", 10)
).grid(row=0, column=1, sticky="w", padx=12, pady=(10, 3))

title_entry = tk.Entry(
    form, bg=INPUT, fg=WHITE,
    insertbackground=WHITE,
    font=("Segoe UI", 12),
    relief="flat"
)

title_entry.grid(
    row=1, column=0, sticky="ew",
    padx=12, pady=(0, 12), ipady=6
)

author_entry = tk.Entry(
    form, bg=INPUT, fg=WHITE,
    insertbackground=WHITE,
    font=("Segoe UI", 12),
    relief="flat"
)

author_entry.grid(
    row=1, column=1, sticky="ew",
    padx=12, pady=(0, 12), ipady=6
)

form.columnconfigure(0, weight=1)
form.columnconfigure(1, weight=1)

make_button(
    form, "Add Book", add_book
).grid(row=1, column=2, padx=8, pady=(0, 12))

make_button(
    form, "Update", update_book, "#475569"
).grid(row=1, column=3, padx=8, pady=(0, 12))

make_button(
    form, "Clear", clear_fields, "#475569"
).grid(row=1, column=4, padx=8, pady=(0, 12))


# =========================
# Search
# =========================

search_frame = tk.Frame(root, bg=BG)
search_frame.pack(fill="x", padx=30, pady=8)

tk.Label(
    search_frame,
    text="Search:",
    bg=BG, fg=WHITE,
    font=("Segoe UI", 11)
).pack(side="left", padx=(0, 10))

search_var = tk.StringVar()

search_entry = tk.Entry(
    search_frame,
    textvariable=search_var,
    bg=INPUT,
    fg=WHITE,
    insertbackground=WHITE,
    font=("Segoe UI", 11),
    relief="flat"
)

search_entry.pack(
    side="left", fill="x",
    expand=True, ipady=7
)

search_entry.bind(
    "<KeyRelease>",
    lambda event: refresh_books()
)


# =========================
# Books Table
# =========================

table_frame = tk.Frame(root, bg=BG)
table_frame.pack(
    fill="both", expand=True,
    padx=30, pady=8
)

columns = ("id", "title", "author", "status", "borrower")

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    style="Library.Treeview",
    selectmode="browse"
)

headings = {
    "id": "ID",
    "title": "Book Title",
    "author": "Author",
    "status": "Status",
    "borrower": "Borrower"
}

widths = {
    "id": 55,
    "title": 240,
    "author": 180,
    "status": 120,
    "borrower": 160
}

for col in columns:
    tree.heading(col, text=headings[col])
    tree.column(col, width=widths[col], anchor="center")

tree.tag_configure("available", foreground="#4ade80")
tree.tag_configure("borrowed", foreground="#fbbf24")

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=tree.yview
)

tree.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side="right", fill="y")
tree.pack(side="left", fill="both", expand=True)

tree.bind("<<TreeviewSelect>>", on_select)


# =========================
# Action Buttons
# =========================

actions = tk.Frame(root, bg=BG)
actions.pack(fill="x", padx=30, pady=(8, 18))

make_button(
    actions, "Borrow Book", borrow_book, BLUE
).pack(side="left", padx=5)

make_button(
    actions, "Return Book", return_book, GREEN
).pack(side="left", padx=5)

make_button(
    actions, "Delete Book", delete_book, RED
).pack(side="left", padx=5)

make_button(
    actions, "Exit", close_app, "#475569"
).pack(side="right", padx=5)


# =========================
# Start Application
# =========================

root.protocol("WM_DELETE_WINDOW", close_app)

refresh_books()

root.mainloop()