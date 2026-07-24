"""
gui.py
-------
Tkinter GUI version of the Student Performance Dashboard.

Run with:  python gui.py

Features:
 - Input fields for name, roll no, age, gender, and 5 subject marks
 - Submit button to validate & add a student record
 - Sortable table (Treeview) showing every student, color-coded by grade
 - Clear/Reset button, Delete button
 - Search bar (by roll number or partial name)
 - Class statistics panel
 - Import / Export data as CSV or JSON via file dialogs
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import helpers  # reusable functions (validation, calculations, stats, I/O)


# ---------------------------------------------------------------------------
# Colour palette (kept in one place so the look is easy to re-theme)
# ---------------------------------------------------------------------------
COLOR_BG = "#f4f6f9"
COLOR_HEADER = "#2c3e50"
COLOR_HEADER_TEXT = "#ffffff"
COLOR_ACCENT = "#3f7ecb"
COLOR_ACCENT_DARK = "#2f5f9e"
COLOR_CARD = "#ffffff"
COLOR_TEXT = "#2c3e50"
COLOR_MUTED = "#6b7785"

GRADE_COLORS = {
    "A+": "#d3f5dc",
    "A": "#e2f7e8",
    "B": "#eaf3fc",
    "C": "#fff6d9",
    "D": "#ffe9d1",
    "F": "#fbdada",
}


class StudentDashboardApp:
    """Main application class wrapping all GUI state and behaviour."""

    def __init__(self, root):
        self.root = root
        self.root.title("Student Performance Dashboard")
        self.root.geometry("980x680")
        self.root.minsize(860, 600)
        self.root.configure(bg=COLOR_BG)

        # In-memory list of student dicts (shared data structure with CLI)
        self.students = helpers.load_data()  # auto-load previous session

        self._configure_style()
        self._build_menu()
        self._build_layout()
        self._refresh_table()
        self._refresh_stats()

    # ------------------------------------------------------------------
    # STYLE
    # ------------------------------------------------------------------
    def _configure_style(self):
        """Central ttk style configuration for a cleaner, modern look."""
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background=COLOR_BG)
        style.configure("Card.TFrame", background=COLOR_CARD)
        style.configure("TLabel", background=COLOR_BG, foreground=COLOR_TEXT,
                         font=("Segoe UI", 10))
        style.configure("Card.TLabel", background=COLOR_CARD, foreground=COLOR_TEXT,
                         font=("Segoe UI", 10))
        style.configure("Header.TLabel", background=COLOR_HEADER, foreground=COLOR_HEADER_TEXT,
                         font=("Segoe UI", 18, "bold"))
        style.configure("SubHeader.TLabel", background=COLOR_HEADER, foreground="#d7e4f2",
                         font=("Segoe UI", 9))
        style.configure("SectionTitle.TLabel", background=COLOR_CARD, foreground=COLOR_ACCENT_DARK,
                         font=("Segoe UI", 11, "bold"))
        style.configure("Stat.TLabel", background=COLOR_CARD, foreground=COLOR_TEXT,
                         font=("Segoe UI", 10))
        style.configure("StatValue.TLabel", background=COLOR_CARD, foreground=COLOR_ACCENT_DARK,
                         font=("Segoe UI", 14, "bold"))

        style.configure("TLabelframe", background=COLOR_CARD, foreground=COLOR_TEXT,
                         font=("Segoe UI", 10, "bold"), bordercolor="#d5dbe3")
        style.configure("TLabelframe.Label", background=COLOR_CARD, foreground=COLOR_ACCENT_DARK,
                         font=("Segoe UI", 10, "bold"))

        style.configure("TEntry", fieldbackground="#ffffff", padding=4)

        style.configure("Accent.TButton", background=COLOR_ACCENT, foreground="white",
                         font=("Segoe UI", 9, "bold"), padding=6)
        style.map("Accent.TButton", background=[("active", COLOR_ACCENT_DARK)])

        style.configure("TButton", padding=6, font=("Segoe UI", 9))

        style.configure("Treeview", rowheight=26, font=("Segoe UI", 9.5),
                         background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 9.5, "bold"),
                         background="#e9edf2", foreground=COLOR_TEXT)
        style.map("Treeview", background=[("selected", COLOR_ACCENT)],
                  foreground=[("selected", "white")])

    # ------------------------------------------------------------------
    # MENU BAR
    # ------------------------------------------------------------------
    def _build_menu(self):
        """Build the top File menu with Import/Export/Save/Load/Exit."""
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Save (JSON) \u2192 data.json", command=self.on_save_json_default)
        file_menu.add_command(label="Load (JSON) \u2190 data.json", command=self.on_load_json_default)
        file_menu.add_separator()
        file_menu.add_command(label="Export to CSV\u2026", command=self.on_export_csv)
        file_menu.add_command(label="Import from CSV\u2026", command=self.on_import_csv)
        file_menu.add_separator()
        file_menu.add_command(label="Export to JSON\u2026", command=self.on_export_json_as)
        file_menu.add_command(label="Import from JSON\u2026", command=self.on_import_json_as)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="File", menu=file_menu)

        self.root.config(menu=menubar)

    # ------------------------------------------------------------------
    # LAYOUT
    # ------------------------------------------------------------------
    def _build_layout(self):
        """Build and place all widgets."""

        # ---------------- Header banner ----------------
        header = tk.Frame(self.root, bg=COLOR_HEADER)
        header.pack(fill="x")
        tk.Label(header, text="\U0001F393  Student Performance Dashboard",
                 bg=COLOR_HEADER, fg=COLOR_HEADER_TEXT,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=20, pady=(14, 0))
        tk.Label(header, text="Track marks, grades, and class performance at a glance",
                 bg=COLOR_HEADER, fg="#d7e4f2",
                 font=("Segoe UI", 9)).pack(anchor="w", padx=20, pady=(0, 12))

        body = ttk.Frame(self.root, padding=14)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(1, weight=1)

        # ---------------- Form card ----------------
        form_card = ttk.LabelFrame(body, text="  Add Student  ", padding=14)
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 10))

        self.entries = {}
        basic_fields = [("Name", "name"), ("Roll No", "roll_no"),
                         ("Age", "age"), ("Gender (M/F/O)", "gender")]

        for col, (label_text, key) in enumerate(basic_fields):
            ttk.Label(form_card, text=label_text, style="Card.TLabel").grid(
                row=0, column=col, sticky="w", padx=4, pady=(0, 2))
            entry = ttk.Entry(form_card, width=15)
            entry.grid(row=1, column=col, padx=4, pady=(0, 6), sticky="w")
            self.entries[key] = entry

        ttk.Label(form_card, text="Subject Marks (0-100)", style="SectionTitle.TLabel").grid(
            row=2, column=0, columnspan=4, sticky="w", pady=(8, 4))

        marks_row = ttk.Frame(form_card, style="Card.TFrame")
        marks_row.grid(row=3, column=0, columnspan=4, sticky="w")
        self.mark_entries = []
        for i, subject in enumerate(helpers.SUBJECT_NAMES):
            col_frame = ttk.Frame(marks_row, style="Card.TFrame")
            col_frame.grid(row=0, column=i, padx=4)
            ttk.Label(col_frame, text=subject, style="Card.TLabel").pack(anchor="w")
            m_entry = ttk.Entry(col_frame, width=9)
            m_entry.pack()
            self.mark_entries.append(m_entry)

        btn_row = ttk.Frame(form_card, style="Card.TFrame")
        btn_row.grid(row=4, column=0, columnspan=4, pady=(14, 0), sticky="w")
        ttk.Button(btn_row, text="\u2713 Submit", style="Accent.TButton",
                   command=self.on_submit).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Clear Form", command=self.on_clear).pack(side="left", padx=6)
        ttk.Button(btn_row, text="Delete Selected", command=self.on_delete_selected).pack(side="left", padx=6)

        # ---------------- Stats card ----------------
        stats_card = ttk.LabelFrame(body, text="  Class Statistics  ", padding=14)
        stats_card.grid(row=0, column=1, sticky="nsew", pady=(0, 10))

        self.stat_total_var = tk.StringVar(value="0")
        self.stat_avg_var = tk.StringVar(value="0%")
        self.stat_top_var = tk.StringVar(value="-")
        self.stat_subjects_var = tk.StringVar(value="")

        self._stat_row(stats_card, "Total Students", self.stat_total_var, 0)
        self._stat_row(stats_card, "Class Average", self.stat_avg_var, 1)
        self._stat_row(stats_card, "Top Scorer", self.stat_top_var, 2)

        ttk.Label(stats_card, text="Subject Averages", style="SectionTitle.TLabel").grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(10, 2))
        subj_label = ttk.Label(stats_card, textvariable=self.stat_subjects_var,
                                style="Card.TLabel", justify="left")
        subj_label.grid(row=4, column=0, columnspan=2, sticky="w")

        # ---------------- Search bar ----------------
        search_card = ttk.LabelFrame(body, text="  Search  ", padding=10)
        search_card.grid(row=1, column=1, sticky="new")

        self.search_entry = ttk.Entry(search_card, width=24)
        self.search_entry.pack(side="left", padx=(0, 6), fill="x", expand=True)
        self.search_entry.bind("<Return>", lambda e: self.on_search())
        ttk.Button(search_card, text="Search", style="Accent.TButton",
                   command=self.on_search).pack(side="left", padx=3)
        ttk.Button(search_card, text="Show All", command=self.on_show_all).pack(side="left", padx=3)

        # ---------------- Table (Treeview) ----------------
        table_card = ttk.LabelFrame(body, text="  Student Records  ", padding=10)
        table_card.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        table_card.rowconfigure(0, weight=1)
        table_card.columnconfigure(0, weight=1)

        columns = ("roll", "name", "age", "gender", "total", "pct", "grade")
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", height=12)
        headings = {
            "roll": ("Roll No", 60), "name": ("Name", 150), "age": ("Age", 50),
            "gender": ("Gender", 70), "total": ("Total", 70),
            "pct": ("Percentage", 90), "grade": ("Grade", 60),
        }
        for col, (text, width) in headings.items():
            self.tree.heading(col, text=text, command=lambda c=col: self._sort_table(c))
            self.tree.column(col, width=width, anchor="center")

        vsb = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        for grade, color in GRADE_COLORS.items():
            self.tree.tag_configure(grade, background=color)

        # ---------------- Status bar ----------------
        self.status_var = tk.StringVar(value="Ready.")
        status_bar = tk.Label(self.root, textvariable=self.status_var, anchor="w",
                               bg="#e9edf2", fg=COLOR_MUTED, font=("Segoe UI", 9), padx=10, pady=4)
        status_bar.pack(fill="x", side="bottom")

    def _stat_row(self, parent, label_text, var, row):
        """Helper to lay out one label/value pair in the stats card."""
        ttk.Label(parent, text=label_text, style="Stat.TLabel").grid(
            row=row, column=0, sticky="w", pady=3)
        ttk.Label(parent, textvariable=var, style="StatValue.TLabel").grid(
            row=row, column=1, sticky="e", pady=3, padx=(20, 0))

    # ------------------------------------------------------------------
    # TABLE HELPERS
    # ------------------------------------------------------------------
    def _refresh_table(self, students=None):
        """Repaint the Treeview with the given student list (defaults to all)."""
        data = self.students if students is None else students
        self.tree.delete(*self.tree.get_children())
        for student in data:
            self.tree.insert(
                "", "end",
                values=(student["roll_no"], student["name"], student["age"],
                        student["gender"], student["total"], f"{student['percentage']}%",
                        student["grade"]),
                tags=(student["grade"],),
            )

    def _sort_table(self, col):
        """Sort the table by the clicked column (toggles ascending/descending)."""
        items = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]
        try:
            items.sort(key=lambda t: float(str(t[0]).replace("%", "")))
        except ValueError:
            items.sort(key=lambda t: str(t[0]).lower())

        reverse = getattr(self, "_sort_reverse", {}).get(col, False)
        items.sort(key=lambda t: t[0], reverse=reverse)
        if not hasattr(self, "_sort_reverse"):
            self._sort_reverse = {}
        self._sort_reverse[col] = not reverse

        for index, (_, k) in enumerate(items):
            self.tree.move(k, "", index)

    def _refresh_stats(self):
        """Update the statistics card."""
        self.stat_total_var.set(str(len(self.students)))
        self.stat_avg_var.set(f"{helpers.class_average_percentage(self.students)}%")

        top = helpers.highest_scorer(self.students)
        self.stat_top_var.set(f"{top['name']} ({top['total']})" if top else "-")

        averages = helpers.subject_averages(self.students)
        lines = "\n".join(f"{subj}: {avg}" for subj, avg in averages.items())
        self.stat_subjects_var.set(lines if self.students else "No data yet")

    # ------------------------------------------------------------------
    # EVENT HANDLERS - form
    # ------------------------------------------------------------------
    def on_submit(self):
        """Read form fields, validate, build a student record, and store it."""
        name = self.entries["name"].get()
        roll_no = self.entries["roll_no"].get()
        age = self.entries["age"].get()
        gender = self.entries["gender"].get()
        raw_marks = [e.get() for e in self.mark_entries]

        if any(field.strip() == "" for field in [name, roll_no, age, gender] + raw_marks):
            messagebox.showerror("Missing Fields", "Please fill in all fields before submitting.")
            return

        try:
            student = helpers.build_student_record(name, roll_no, age, gender, raw_marks)
        except ValueError as e:
            messagebox.showerror("Invalid Input", str(e))
            return
        except Exception as e:
            messagebox.showerror("Unexpected Error", str(e))
            return

        if helpers.search_student(self.students, student["roll_no"]):
            messagebox.showerror("Duplicate Roll No", "A student with this roll number already exists.")
            return

        self.students.append(student)
        self.status_var.set(f"Added '{student['name']}' (Roll {student['roll_no']}).")
        self.on_clear()
        self._refresh_table()
        self._refresh_stats()

    def on_clear(self):
        """Clear all input fields (Clear/Reset button)."""
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        for entry in self.mark_entries:
            entry.delete(0, tk.END)

    def on_delete_selected(self):
        """Delete the currently selected row(s) from the table and data."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Select a student row in the table first.")
            return

        rolls_to_delete = {int(self.tree.item(item, "values")[0]) for item in selected}
        self.students = [s for s in self.students if s["roll_no"] not in rolls_to_delete]
        self.status_var.set(f"Deleted {len(rolls_to_delete)} student(s).")
        self._refresh_table()
        self._refresh_stats()

    # ------------------------------------------------------------------
    # EVENT HANDLERS - search
    # ------------------------------------------------------------------
    def on_search(self):
        """Search by roll number first; fall back to name search."""
        query = self.search_entry.get().strip()
        if not query:
            self._refresh_table()
            return

        result_by_roll = helpers.search_student(self.students, query)
        if result_by_roll:
            self._refresh_table([result_by_roll])
            self.status_var.set(f"Found student by roll number: {query}")
            return

        results_by_name = helpers.search_student_by_name(self.students, query)
        self._refresh_table(results_by_name)
        if results_by_name:
            self.status_var.set(f"Found {len(results_by_name)} match(es) for '{query}'.")
        else:
            self.status_var.set("No matching student found.")

    def on_show_all(self):
        self.search_entry.delete(0, tk.END)
        self._refresh_table()
        self.status_var.set("Showing all students.")

    # ------------------------------------------------------------------
    # EVENT HANDLERS - JSON save/load (quick defaults, from toolbar/menu)
    # ------------------------------------------------------------------
    def on_save_json_default(self):
        try:
            helpers.save_data(self.students)
            self.status_var.set("Saved to data.json.")
            messagebox.showinfo("Saved", "Student data saved to data.json.")
        except OSError as e:
            messagebox.showerror("Save Failed", str(e))

    def on_load_json_default(self):
        loaded = helpers.load_data()
        if not loaded:
            messagebox.showinfo("No Data", "No saved data found in data.json.")
            return
        self.students = loaded
        self._refresh_table()
        self._refresh_stats()
        self.status_var.set(f"Loaded {len(self.students)} record(s) from data.json.")

    # ------------------------------------------------------------------
    # EVENT HANDLERS - Import / Export (file dialogs)
    # ------------------------------------------------------------------
    def on_export_csv(self):
        """Export current data to a CSV file chosen by the user."""
        if not self.students:
            messagebox.showinfo("Nothing to Export", "There are no student records yet.")
            return
        filename = filedialog.asksaveasfilename(
            title="Export Students to CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not filename:
            return  # user cancelled
        try:
            helpers.export_to_csv(self.students, filename)
            self.status_var.set(f"Exported {len(self.students)} record(s) to {filename}")
            messagebox.showinfo("Export Complete", f"Exported {len(self.students)} student(s) to:\n{filename}")
        except OSError as e:
            messagebox.showerror("Export Failed", str(e))

    def on_import_csv(self):
        """Import students from a CSV file chosen by the user (merges with current data)."""
        filename = filedialog.askopenfilename(
            title="Import Students from CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not filename:
            return
        try:
            imported, errors = helpers.import_from_csv(filename)
        except (FileNotFoundError, ValueError) as e:
            messagebox.showerror("Import Failed", str(e))
            return

        existing_rolls = {s["roll_no"] for s in self.students}
        added, skipped_dupes = 0, 0
        for student in imported:
            if student["roll_no"] in existing_rolls:
                skipped_dupes += 1
                continue
            self.students.append(student)
            existing_rolls.add(student["roll_no"])
            added += 1

        self._refresh_table()
        self._refresh_stats()

        summary = f"Imported {added} student(s)."
        if skipped_dupes:
            summary += f" Skipped {skipped_dupes} duplicate roll number(s)."
        if errors:
            summary += f" {len(errors)} row(s) had errors."
        self.status_var.set(summary)

        detail_msg = summary
        if errors:
            shown = "\n".join(errors[:10])
            more = f"\n...and {len(errors) - 10} more." if len(errors) > 10 else ""
            detail_msg += f"\n\nErrors:\n{shown}{more}"
        messagebox.showinfo("Import Complete", detail_msg)

    def on_export_json_as(self):
        """Export current data to a JSON file chosen by the user."""
        if not self.students:
            messagebox.showinfo("Nothing to Export", "There are no student records yet.")
            return
        filename = filedialog.asksaveasfilename(
            title="Export Students to JSON",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if not filename:
            return
        try:
            helpers.save_data(self.students, filename)
            self.status_var.set(f"Exported {len(self.students)} record(s) to {filename}")
            messagebox.showinfo("Export Complete", f"Exported {len(self.students)} student(s) to:\n{filename}")
        except OSError as e:
            messagebox.showerror("Export Failed", str(e))

    def on_import_json_as(self):
        """Import students from a JSON file chosen by the user (merges with current data)."""
        filename = filedialog.askopenfilename(
            title="Import Students from JSON",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if not filename:
            return
        imported = helpers.load_data(filename)
        if not imported:
            messagebox.showinfo("No Data", "That file has no valid student records.")
            return

        existing_rolls = {s["roll_no"] for s in self.students}
        added, skipped_dupes = 0, 0
        for student in imported:
            if student.get("roll_no") in existing_rolls:
                skipped_dupes += 1
                continue
            self.students.append(student)
            existing_rolls.add(student["roll_no"])
            added += 1

        self._refresh_table()
        self._refresh_stats()
        summary = f"Imported {added} student(s)."
        if skipped_dupes:
            summary += f" Skipped {skipped_dupes} duplicate roll number(s)."
        self.status_var.set(summary)
        messagebox.showinfo("Import Complete", summary)


def main():
    """Entry point for launching the GUI."""
    root = tk.Tk()
    app = StudentDashboardApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()