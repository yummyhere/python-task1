"""
helpers.py
-----------
Utility / reusable functions for the Student Performance Dashboard.

This module has NO input()/print() side effects on its own (except where
noted) so it can be safely imported by both the CLI (main.py) and the
GUI (gui.py).
"""

import csv
import json
import os
import re

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
SUBJECT_NAMES = ["Math", "Science", "English", "Computer", "Social Studies"]
NUM_SUBJECTS = len(SUBJECT_NAMES)
MAX_MARK_PER_SUBJECT = 100
DEFAULT_DATA_FILE = "data.json"


# ---------------------------------------------------------------------------
# STRING HANDLING / VALIDATION
# ---------------------------------------------------------------------------
def validate_name(name: str) -> str:
    """
    Validate and clean up a student's name.

    Rules:
      - Must not be empty (after stripping whitespace)
      - Must not contain digits
      - Must contain only letters, spaces, dots or hyphens

    Returns the cleaned, title-cased name.
    Raises ValueError if invalid.
    """
    if name is None:
        raise ValueError("Name cannot be empty.")

    # Strip leading/trailing whitespace (string method use)
    cleaned = name.strip()

    if len(cleaned) == 0:
        raise ValueError("Name cannot be empty.")

    # Check for digits using a simple loop over characters (slicing demo below)
    if any(char.isdigit() for char in cleaned):
        raise ValueError("Name must not contain numbers.")

    # Only allow letters, spaces, dots, and hyphens (e.g. "Anne-Marie", "J. Doe")
    if not re.match(r"^[A-Za-z .\-]+$", cleaned):
        raise ValueError("Name must contain only letters and spaces.")

    # Demonstrate slicing: capitalize first letter of every word manually
    words = cleaned.split()
    formatted_words = [w[0:1].upper() + w[1:].lower() for w in words]
    formatted_name = " ".join(formatted_words)

    return formatted_name


def validate_gender(gender: str) -> str:
    """Validate gender input, accepting a few common shorthand forms."""
    if not gender or not gender.strip():
        raise ValueError("Gender cannot be empty.")

    g = gender.strip().lower()
    mapping = {
        "m": "Male", "male": "Male",
        "f": "Female", "female": "Female",
        "o": "Other", "other": "Other",
    }
    if g not in mapping:
        raise ValueError("Gender must be Male, Female, or Other.")
    return mapping[g]


def validate_roll_no(roll_no) -> int:
    """Validate roll number: must be a positive integer."""
    try:
        roll_no_int = int(roll_no)
    except (TypeError, ValueError):
        raise ValueError("Roll number must be a whole number.")
    if roll_no_int <= 0:
        raise ValueError("Roll number must be a positive integer.")
    return roll_no_int


def validate_age(age) -> int:
    """Validate age: reasonable range for a student."""
    try:
        age_int = int(age)
    except (TypeError, ValueError):
        raise ValueError("Age must be a whole number.")
    if not (5 <= age_int <= 100):
        raise ValueError("Age must be between 5 and 100.")
    return age_int


def validate_mark(mark) -> float:
    """Validate a single subject mark (0 - MAX_MARK_PER_SUBJECT)."""
    try:
        mark_val = float(mark)
    except (TypeError, ValueError):
        raise ValueError("Marks must be numeric.")
    if not (0 <= mark_val <= MAX_MARK_PER_SUBJECT):
        raise ValueError(f"Marks must be between 0 and {MAX_MARK_PER_SUBJECT}.")
    return mark_val


# ---------------------------------------------------------------------------
# CORE CALCULATIONS  (Function #1 & #2 of the required 4+ functions)
# ---------------------------------------------------------------------------
def calculate_total(marks: list) -> float:
    """Sum a list of marks (2D-list row -> single student's subject marks)."""
    return sum(marks)


def calculate_percentage(total: float, num_subjects: int = NUM_SUBJECTS) -> float:
    """
    Calculate percentage from a total score.
    Demonstrates try/except for division-by-zero handling.
    """
    try:
        max_total = num_subjects * MAX_MARK_PER_SUBJECT
        percentage = (total / max_total) * 100
    except ZeroDivisionError:
        # Guard against num_subjects being 0
        percentage = 0.0
    return round(percentage, 2)


def assign_grade(percentage: float) -> str:
    """
    Assign a letter grade based on percentage using if-elif-else.
    """
    if percentage >= 90:
        grade = "A+"
    elif percentage >= 80:
        grade = "A"
    elif percentage >= 70:
        grade = "B"
    elif percentage >= 60:
        grade = "C"
    elif percentage >= 50:
        grade = "D"
    else:
        grade = "F"
    return grade


# ---------------------------------------------------------------------------
# RECURSIVE FUNCTION
# ---------------------------------------------------------------------------
def factorial(n: int) -> int:
    """
    Recursive factorial function.
    Used, e.g., to compute factorial of a student's roll number
    (a fun/demo feature showing recursion in the app).
    """
    if n < 0:
        raise ValueError("Factorial is not defined for negative numbers.")
    if n in (0, 1):
        return 1
    return n * factorial(n - 1)  # recursive call


# ---------------------------------------------------------------------------
# STUDENT RECORD BUILDING
# ---------------------------------------------------------------------------
def build_student_record(name, roll_no, age, gender, marks) -> dict:
    """
    Build a full, validated student record (a dict) from raw fields.
    `marks` should be a list of NUM_SUBJECTS numeric values.
    Raises ValueError with a clear message if any field is invalid.
    """
    clean_name = validate_name(name)
    clean_roll = validate_roll_no(roll_no)
    clean_age = validate_age(age)
    clean_gender = validate_gender(gender)

    if len(marks) != NUM_SUBJECTS:
        raise ValueError(f"Exactly {NUM_SUBJECTS} subject marks are required.")

    clean_marks = [validate_mark(m) for m in marks]

    total = calculate_total(clean_marks)
    percentage = calculate_percentage(total)
    grade = assign_grade(percentage)

    return {
        "name": clean_name,
        "roll_no": clean_roll,
        "age": clean_age,
        "gender": clean_gender,
        "marks": clean_marks,      # list -> row of the 2D marks table
        "total": total,
        "percentage": percentage,
        "grade": grade,
        "roll_factorial": factorial(clean_roll) if clean_roll <= 20 else None,
        # cap at 20 to avoid absurdly huge numbers for large roll numbers
    }


# ---------------------------------------------------------------------------
# SEARCH  (Function #3 of the required 4+ functions)
# ---------------------------------------------------------------------------
def search_student(students: list, roll_no) -> dict | None:
    """
    Search for a student by roll number in the list of student dicts.
    Returns the matching record or None.
    """
    try:
        target = int(roll_no)
    except (TypeError, ValueError):
        return None

    for student in students:          # linear search using a for loop
        if student["roll_no"] == target:
            return student
    return None


def search_student_by_name(students: list, name_query: str) -> list:
    """Search students whose name contains the given substring (case-insensitive)."""
    query = name_query.strip().lower()
    results = []
    for student in students:
        if query in student["name"].lower():
            results.append(student)
    return results


# ---------------------------------------------------------------------------
# STATISTICS  (Function #4 of the required 4+ functions)
# ---------------------------------------------------------------------------
def highest_scorer(students: list) -> dict | None:
    """Return the student dict with the highest total marks."""
    if not students:
        return None
    return max(students, key=lambda s: s["total"])


def subject_averages(students: list) -> dict:
    """
    Compute the class average for each subject using the 2D-like
    'marks' lists stored on every student.
    """
    if not students:
        return {subject: 0.0 for subject in SUBJECT_NAMES}

    # Build a 2D list: rows = students, columns = subjects
    marks_table = [s["marks"] for s in students]

    averages = {}
    for subject_index, subject_name in enumerate(SUBJECT_NAMES):
        column_values = [row[subject_index] for row in marks_table]
        averages[subject_name] = round(sum(column_values) / len(column_values), 2)
    return averages


def class_average_percentage(students: list) -> float:
    """Average percentage across the whole class."""
    if not students:
        return 0.0
    total_pct = sum(s["percentage"] for s in students)
    return round(total_pct / len(students), 2)


def show_stats(students: list) -> str:
    """
    Build a human-readable statistics report (returned as a string so it
    can be printed on the CLI OR shown inside a Tkinter Text widget).
    """
    if not students:
        return "No student records available yet."

    lines = []
    lines.append("=" * 50)
    lines.append("CLASS STATISTICS".center(50))
    lines.append("=" * 50)

    top = highest_scorer(students)
    lines.append(f"Highest Scorer : {top['name']} (Roll No {top['roll_no']}) "
                  f"- Total: {top['total']}, {top['percentage']}%")

    lines.append(f"Class Average  : {class_average_percentage(students)}%")
    lines.append(f"Total Students : {len(students)}")
    lines.append("-" * 50)
    lines.append("Subject-wise Averages:")
    for subject, avg in subject_averages(students).items():
        lines.append(f"   {subject:<15}: {avg}")
    lines.append("=" * 50)

    return "\n".join(lines)


def format_student_report(student: dict) -> str:
    """Return a nicely formatted single-student performance summary."""
    marks_lines = "\n".join(
        f"   {SUBJECT_NAMES[i]:<15}: {student['marks'][i]}"
        for i in range(NUM_SUBJECTS)
    )
    report = (
        f"Name       : {student['name']}\n"
        f"Roll No    : {student['roll_no']}\n"
        f"Age        : {student['age']}\n"
        f"Gender     : {student['gender']}\n"
        f"Marks:\n{marks_lines}\n"
        f"Total      : {student['total']}\n"
        f"Percentage : {student['percentage']}%\n"
        f"Grade      : {student['grade']}\n"
        f"Roll! (fact): {student['roll_factorial']}\n"
        + "-" * 40
    )
    return report


# ---------------------------------------------------------------------------
# PERSISTENCE (Bonus: save/load with JSON)
# ---------------------------------------------------------------------------
def save_data(students: list, filename: str = DEFAULT_DATA_FILE) -> None:
    """Save the list of student records to a JSON file."""
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(students, f, indent=4)


def load_data(filename: str = DEFAULT_DATA_FILE) -> list:
    """
    Load student records from a JSON file.
    Returns an empty list if the file doesn't exist or is invalid.
    """
    if not os.path.exists(filename):
        return []
    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            return []
    except (json.JSONDecodeError, OSError):
        return []


# ---------------------------------------------------------------------------
# PERSISTENCE (Bonus: import/export with CSV)
# ---------------------------------------------------------------------------
CSV_FIELDNAMES = ["roll_no", "name", "age", "gender"] + SUBJECT_NAMES


def export_to_csv(students: list, filename: str) -> None:
    """
    Export all student records to a CSV file, one row per student.
    Only raw input fields are written (roll_no, name, age, gender, marks);
    totals/percentage/grade are recalculated automatically on import,
    so the CSV stays simple and human-editable in Excel/Sheets.
    """
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        for student in students:
            row = {
                "roll_no": student["roll_no"],
                "name": student["name"],
                "age": student["age"],
                "gender": student["gender"],
            }
            # Fan out the marks list into individual subject columns
            for i, subject in enumerate(SUBJECT_NAMES):
                row[subject] = student["marks"][i]
            writer.writerow(row)


def import_from_csv(filename: str) -> tuple:
    """
    Import student records from a CSV file (same column layout as
    export_to_csv produces: roll_no, name, age, gender, <5 subject columns>).

    Returns a tuple: (valid_students, errors)
      - valid_students: list of successfully-built student record dicts
      - errors: list of strings describing any rows that failed validation,
                e.g. "Row 3: Age must be between 5 and 100."
    This lets the caller (GUI/CLI) import whatever is valid and report
    the rest, instead of failing the whole import on one bad row.
    """
    if not os.path.exists(filename):
        raise FileNotFoundError(f"File not found: {filename}")

    valid_students = []
    errors = []

    with open(filename, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        missing_cols = [c for c in CSV_FIELDNAMES if c not in (reader.fieldnames or [])]
        if missing_cols:
            raise ValueError(
                f"CSV is missing required column(s): {', '.join(missing_cols)}"
            )

        for row_num, row in enumerate(reader, start=2):  # row 1 = header
            try:
                marks = [row[subject] for subject in SUBJECT_NAMES]
                student = build_student_record(
                    row["name"], row["roll_no"], row["age"], row["gender"], marks
                )
                valid_students.append(student)
            except (ValueError, KeyError) as e:
                errors.append(f"Row {row_num}: {e}")

    return valid_students, errors