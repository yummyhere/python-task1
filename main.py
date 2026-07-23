"""
main.py
--------
Console (CLI) version of the Student Performance Dashboard.

Run with:  python main.py

Demonstrates:
 - Variables, input/output, operators
 - if-else, for loop, while loop, match-case, break/continue
 - Function calls into helpers.py
 - Exception handling (invalid types, empty fields, div-by-zero via helpers)
 - Lists / 2D-like data storage
"""

import helpers  # our reusable-functions module


# ---------------------------------------------------------------------------
# In-memory storage for this session (list of dicts -> "2D-like" via marks)
# ---------------------------------------------------------------------------
students = []  # each element: dict built by helpers.build_student_record


def print_welcome():
    """Print a friendly welcome banner."""
    print("=" * 55)
    print(" WELCOME TO THE STUDENT PERFORMANCE DASHBOARD (CLI) ")
    print("=" * 55)
    print("Manage student records, grades, and class statistics.\n")


def input_marks() -> list:
    """
    Collect marks for each of the 5 subjects using a for loop.
    Uses try/except + continue to re-prompt on bad input,
    and break to escape early if user types 'cancel'.
    """
    marks = []
    print(f"\nEnter marks for {helpers.NUM_SUBJECTS} subjects "
          f"(0-{helpers.MAX_MARK_PER_SUBJECT}). Type 'cancel' to abort.")

    for subject in helpers.SUBJECT_NAMES:      # for loop over subjects
        while True:                            # retry loop for this subject
            raw = input(f"  {subject}: ").strip()

            if raw.lower() == "cancel":
                print("Marks entry cancelled.")
                return []                       # acts like a "break" out of everything

            if raw == "":
                print("  Error: This field cannot be empty. Try again.")
                continue                        # continue -> re-ask same subject

            try:
                mark_value = helpers.validate_mark(raw)
            except ValueError as e:
                print(f"  Error: {e}")
                continue                        # invalid -> ask again
            else:
                marks.append(mark_value)
                break                            # valid mark -> move to next subject
    return marks


def add_student():
    """Prompt for a new student's details and add them to the list."""
    print("\n--- Add New Student ---")
    try:
        name = input("Name: ")
        roll_no = input("Roll No: ")
        age = input("Age: ")
        gender = input("Gender (M/F/O): ")

        marks = input_marks()
        if not marks:
            print("Student not added (marks entry was cancelled/incomplete).")
            return

        # This is where most validation errors / empty-field errors surface
        student = helpers.build_student_record(name, roll_no, age, gender, marks)

    except ValueError as e:
        # Handles invalid input types & empty/invalid fields
        print(f"\n Could not add student -> {e}")
        return
    except Exception as e:
        # Catch-all safety net for anything unexpected
        print(f"\n Unexpected error: {e}")
        return

    students.append(student)
    print(f"\n Student '{student['name']}' added successfully!")
    print(f"   Total: {student['total']}  |  Percentage: {student['percentage']}%"
          f"  |  Grade: {student['grade']}")


def view_all_students():
    """Display performance report for every stored student."""
    print("\n--- All Student Records ---")
    if not students:
        print("No records yet. Please add a student first.")
        return
    for student in students:
        print(helpers.format_student_report(student))


def search_student_menu():
    """Search for a student by roll number."""
    print("\n--- Search Student ---")
    raw_roll = input("Enter Roll No to search: ").strip()
    try:
        found = helpers.search_student(students, raw_roll)
    except Exception as e:
        print(f"Error while searching: {e}")
        return

    if found:
        print("\nStudent found:")
        print(helpers.format_student_report(found))
    else:
        print("No student found with that roll number.")


def show_statistics():
    """Display overall class statistics."""
    print("\n" + helpers.show_stats(students))


def save_menu():
    """Save current data to data.json."""
    try:
        helpers.save_data(students)
        print("Data saved to data.json successfully.")
    except OSError as e:
        print(f"Failed to save data: {e}")


def load_menu():
    """Load data from data.json, replacing current in-memory list."""
    global students
    loaded = helpers.load_data()
    if loaded:
        students = loaded
        print(f"Loaded {len(students)} student record(s) from data.json.")
    else:
        print("No saved data found (or file was empty/invalid).")


def print_menu():
    """Print the main menu options."""
    print("\n" + "-" * 40)
    print("MAIN MENU")
    print("-" * 40)
    print("1. Add Student")
    print("2. View All Students")
    print("3. Search Student (by Roll No)")
    print("4. Show Class Statistics")
    print("5. Save Data to File")
    print("6. Load Data from File")
    print("0. Exit")


def main():
    """Main program loop (while loop for menu repeat)."""
    print_welcome()

    while True:  # while loop keeps showing the menu until user exits
        print_menu()
        choice = input("Enter your choice: ").strip()

        # match-case for menu routing (Python 3.10+)
        match choice:
            case "1":
                add_student()
            case "2":
                view_all_students()
            case "3":
                search_student_menu()
            case "4":
                show_statistics()
            case "5":
                save_menu()
            case "6":
                load_menu()
            case "0":
                print("\nThank you for using the Student Performance Dashboard. Goodbye!")
                break   # exit the while loop -> ends the program
            case _:
                print("Invalid choice. Please select a valid menu option.")


if __name__ == "__main__":
    main()