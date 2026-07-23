"""
gui.py
-------
Tkinter GUI version of the Student Performance Dashboard.

Run with:  python gui.py

Features:
 - Input fields for name, roll no, age, gender, and 5 subject marks
 - Submit button to validate & add a student record
 - Scrollable text area showing all student performance + class stats
 - Clear/Reset button
 - Bonus: Search bar, Save/Load buttons (JSON persistence)
"""

import tkinter as tk
from tkinter import ttk, messagebox

import helpers  # reusable functions (validation, calculations, stats, I/O)


class StudentDashboardApp:
    """Main application class wrapping all GUI state and behaviour."""

    def __init__(self, root):
        self.root = root
        self.root.title("Student Performance Dashboard")
        self.root.geometry("760x640")
        self.root.minsize(700, 560)

        # In-memory list of student dicts (shared data structure with CLI)
        self.students = []

        # Try to auto-load any previously saved data
        self.students = helpers.load_data()

        self._build_layout()
        self._refresh_display()

    # ------------------------------------------------------------------
    # LAYOUT
    # ------------------------------------------------------------------
    def _build_layout(self):
        """Build and place all widgets."""
        main_frame = ttk.Frame(self.root, padding=12)
        main_frame.pack(fill="both", expand=True)

        title = ttk.Label(
            main_frame,
            text="🎓 Student Performance Dashboard",
            font=("Helvetica", 16, "bold"),
        )
        title.pack(pady=(0, 10))

        # ---------------- Form section ----------------
        form_frame = ttk.LabelFrame(main_frame, text="Add Student", padding=10)
        form_frame.pack(fill="x", pady=(0, 10))

        self.entries = {}
        basic_fields = [("Name", "name"), ("Roll No", "roll_no"),
                         ("Age", "age"), ("Gender (M/F/O)", "gender")]

        for col, (label_text, key) in enumerate(basic_fields):
            ttk.Label(form_frame, text=label_text).grid(row=0, column=col, sticky="w", padx=4, pady=2)
            entry = ttk.Entry(form_frame, width=14)
            entry.grid(row=1, column=col, padx=4, pady=2)
            self.entries[key] = entry

        marks_frame = ttk.Frame(form_frame)
        marks_frame.grid(row=2, column=0, columnspan=4, pady=(10, 0), sticky="w")

        ttk.Label(marks_frame, text="Subject Marks (0-100):").grid(
            row=0, column=0, columnspan=len(helpers.SUBJECT_NAMES), sticky="w", pady=(0, 4)
        )
        self.mark_entries = []
        for i, subject in enumerate(helpers.SUBJECT_NAMES):
            ttk.Label(marks_frame, text=subject).grid(row=1, column=i, padx=4)
            m_entry = ttk.Entry(marks_frame, width=8)
            m_entry.grid(row=2, column=i, padx=4)
            self.mark_entries.append(m_entry)

        # ---------------- Buttons ----------------
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=3, column=0, columnspan=4, pady=(12, 0), sticky="w")

        ttk.Button(btn_frame, text="Submit", command=self.on_submit).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Clear Form", command=self.on_clear).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Save to File", command=self.on_save).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Load from File", command=self.on_load).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Show Statistics", command=self.on_show_stats).pack(side="left", padx=4)

        # ---------------- Search bar (bonus) ----------------
        search_frame = ttk.LabelFrame(main_frame, text="Search Student (by Roll No or Name)", padding=8)
        search_frame.pack(fill="x", pady=(0, 10))

        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=(0, 6))
        ttk.Button(search_frame, text="Search", command=self.on_search).pack(side="left", padx=4)
        ttk.Button(search_frame, text="Show All", command=self._refresh_display).pack(side="left", padx=4)

        # ---------------- Display area ----------------
        display_frame = ttk.LabelFrame(main_frame, text="Student Performance", padding=8)
        display_frame.pack(fill="both", expand=True)

        text_scroll = ttk.Scrollbar(display_frame)
        text_scroll.pack(side="right", fill="y")

        self.display_text = tk.Text(
            display_frame, wrap="word", height=16,
            yscrollcommand=text_scroll.set, font=("Courier New", 10)
        )
        self.display_text.pack(fill="both", expand=True)
        text_scroll.config(command=self.display_text.yview)

        self.status_var = tk.StringVar(value="Ready.")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.pack(fill="x", pady=(8, 0))

    # ------------------------------------------------------------------
    # EVENT HANDLERS
    # ------------------------------------------------------------------
    def on_submit(self):
        """Read form fields, validate, build a student record, and store it."""
        name = self.entries["name"].get()
        roll_no = self.entries["roll_no"].get()
        age = self.entries["age"].get()
        gender = self.entries["gender"].get()
        raw_marks = [e.get() for e in self.mark_entries]

        # Basic empty-field check before deeper validation
        if any(field.strip() == "" for field in [name, roll_no, age, gender] + raw_marks):
            messagebox.showerror("Missing Fields", "Please fill in all fields before submitting.")
            return

        try:
            student = helpers.build_student_record(name, roll_no, age, gender, raw_marks)
        except ValueError as e:
            # Handles invalid types, out-of-range marks, bad names, etc.
            messagebox.showerror("Invalid Input", str(e))
            return
        except Exception as e:
            messagebox.showerror("Unexpected Error", str(e))
            return

        # Prevent duplicate roll numbers
        if helpers.search_student(self.students, student["roll_no"]):
            messagebox.showerror("Duplicate Roll No", "A student with this roll number already exists.")
            return

        self.students.append(student)
        self.status_var.set(f"Added '{student['name']}' (Roll {student['roll_no']}).")
        self.on_clear()
        self._refresh_display()

    def on_clear(self):
        """Clear all input fields (Clear/Reset button)."""
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        for entry in self.mark_entries:
            entry.delete(0, tk.END)

    def on_save(self):
        """Persist current student list to data.json."""
        try:
            helpers.save_data(self.students)
            self.status_var.set("Data saved to data.json.")
            messagebox.showinfo("Saved", "Student data saved successfully.")
        except OSError as e:
            messagebox.showerror("Save Failed", str(e))

    def on_load(self):
        """Load student list from data.json (overwrites current session data)."""
        loaded = helpers.load_data()
        if not loaded:
            messagebox.showinfo("No Data", "No saved data found.")
            return
        self.students = loaded
        self.status_var.set(f"Loaded {len(self.students)} record(s) from data.json.")
        self._refresh_display()

    def on_show_stats(self):
        """Display class-wide statistics in the text area."""
        self.display_text.delete("1.0", tk.END)
        self.display_text.insert(tk.END, helpers.show_stats(self.students))
        self.status_var.set("Showing class statistics.")

    def on_search(self):
        """Search by roll number first; fall back to name search."""
        query = self.search_entry.get().strip()
        if not query:
            messagebox.showwarning("Empty Search", "Please enter a roll number or name to search.")
            return

        result_by_roll = helpers.search_student(self.students, query)
        self.display_text.delete("1.0", tk.END)

        if result_by_roll:
            self.display_text.insert(tk.END, helpers.format_student_report(result_by_roll))
            self.status_var.set(f"Found student by roll number: {query}")
            return

        results_by_name = helpers.search_student_by_name(self.students, query)
        if results_by_name:
            for student in results_by_name:
                self.display_text.insert(tk.END, helpers.format_student_report(student) + "\n")
            self.status_var.set(f"Found {len(results_by_name)} match(es) for '{query}'.")
        else:
            self.display_text.insert(tk.END, "No matching student found.")
            self.status_var.set("No match found.")

    # ------------------------------------------------------------------
    # DISPLAY HELPERS
    # ------------------------------------------------------------------
    def _refresh_display(self):
        """Repaint the text area with all current student records."""
        self.display_text.delete("1.0", tk.END)
        if not self.students:
            self.display_text.insert(tk.END, "No student records yet. Use the form above to add one.")
            return
        for student in self.students:
            self.display_text.insert(tk.END, helpers.format_student_report(student) + "\n")


def main():
    """Entry point for launching the GUI."""
    root = tk.Tk()
    try:
        style = ttk.Style()
        style.theme_use("clam")
    except tk.TclError:
        pass  # fall back to default theme if 'clam' isn't available
    app = StudentDashboardApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()