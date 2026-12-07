#Charles Withers
#CIS261
#WK10 VIBE Coding

import os
import sys

if os.name == "nt":
    import msvcrt
else:
    import termios
    import tty

DATA_FILE = "student_grades.txt"


def create_student(name, student_id, scores):
    average = sum(scores) / len(scores)
    if average >= 90:
        grade = "A"
    elif average >= 80:
        grade = "B"
    elif average >= 70:
        grade = "C"
    elif average >= 60:
        grade = "D"
    else:
        grade = "F"

    return {
        "name": name,
        "id": student_id,
        "test1": scores[0],
        "test2": scores[1],
        "test3": scores[2],
        "average": average,
        "grade": grade,
    }


def prompt_text(prompt):
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be empty.")
        elif "|" in value:
            print("The pipe character (|) is not allowed.")
        else:
            return value


def prompt_score(test_number):
    while True:
        try:
            score = float(input(f"Enter Test {test_number} score (0-100): "))
        except ValueError:
            print("Please enter a valid number.")
            continue

        if 0 <= score <= 100:
            return score
        print("Scores must be between 0 and 100.")


def add_student(students):
    print("\nAdd a student")
    name = prompt_text("Name: ")
    student_id = prompt_text("Student ID: ")
    scores = [prompt_score(number) for number in range(1, 4)]
    student = create_student(name, student_id, scores)
    students.append(student)
    print(
        f"Added {student['name']}: average {student['average']:.2f}, "
        f"grade {student['grade']}."
    )


def display_students(students):
    if not students:
        print("\nThere are no student records to display.")
        return

    name_width = max(len("Name"), *(len(student["name"]) for student in students))
    id_width = max(len("ID"), *(len(student["id"]) for student in students))
    row_format = (
        f"{{:<{name_width}}}  {{:<{id_width}}}  "
        "{:>8}  {:>8}  {:>8}  {:>8}  {:>5}"
    )

    print()
    print(row_format.format("Name", "ID", "Test 1", "Test 2", "Test 3", "Average", "Grade"))
    print("-" * (name_width + id_width + 53))
    for student in students:
        print(
            row_format.format(
                student["name"],
                student["id"],
                f"{student['test1']:.2f}",
                f"{student['test2']:.2f}",
                f"{student['test3']:.2f}",
                f"{student['average']:.2f}",
                student["grade"],
            )
        )


def display_statistics(students):
    if not students:
        print("\nClass statistics are unavailable because there are no records.")
        return

    averages = [student["average"] for student in students]
    print(f"\nHighest average: {max(averages):.2f}")
    print(f"Lowest average:  {min(averages):.2f}")
    print(f"Class average:  {sum(averages) / len(averages):.2f}")


def search_students(students):
    if not students:
        print("\nThere are no student records to search.")
        return

    search_name = input("\nEnter the name to search for: ").strip().casefold()
    if not search_name:
        print("Please enter a name to search for.")
        return

    matches = [
        student for student in students
        if search_name in student["name"].casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print("No students matched that name.")


def load_students():
    students = []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue

                name, student_id = fields[:2]
                try:
                    scores = [float(score) for score in fields[2:5]]
                except ValueError:
                    print(f"Skipping invalid scores on line {line_number}.")
                    continue

                if not name or not student_id or any(
                    not 0 <= score <= 100 for score in scores
                ):
                    print(f"Skipping invalid record on line {line_number}.")
                    continue

                students.append(create_student(name, student_id, scores))
    except FileNotFoundError:
        print(f"No saved records found. A new {DATA_FILE} will be created on exit.")
    except OSError as error:
        print(f"Could not read {DATA_FILE}: {error}")

    if students:
        print(f"Loaded {len(students)} student record(s).")
    return students


def save_students(students):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student['name']}|{student['id']}|"
                    f"{student['test1']:.2f}|{student['test2']:.2f}|"
                    f"{student['test3']:.2f}|{student['average']:.2f}|"
                    f"{student['grade']}\n"
                )
    except OSError as error:
        print(f"Could not save records to {DATA_FILE}: {error}")
    else:
        print(f"Saved {len(students)} student record(s) to {DATA_FILE}.")


def read_menu_choice():
    prompt = "\nChoose 1-5, or press ESC to exit: "
    if not sys.stdin.isatty():
        return input(prompt).strip().casefold()

    print(prompt, end="", flush=True)
    if os.name == "nt":
        characters = []
        while True:
            character = msvcrt.getwch()
            if character == "\x1b":
                print()
                return "\x1b"
            if character in ("\r", "\n"):
                print()
                return "".join(characters).casefold()
            if character in ("\x00", "\xe0"):
                msvcrt.getwch()
            elif character == "\b":
                if characters:
                    characters.pop()
                    print("\b \b", end="", flush=True)
            else:
                characters.append(character)
                print(character, end="", flush=True)

    file_descriptor = sys.stdin.fileno()
    old_settings = termios.tcgetattr(file_descriptor)
    characters = []
    try:
        tty.setraw(file_descriptor)
        while True:
            character = sys.stdin.read(1)
            if character == "\x1b":
                print()
                return "\x1b"
            if character in ("\r", "\n"):
                print()
                return "".join(characters).casefold()
            if character == "\x03":
                raise KeyboardInterrupt
            if character in ("\x7f", "\b"):
                if characters:
                    characters.pop()
                    sys.stdout.write("\b \b")
                    sys.stdout.flush()
            else:
                characters.append(character)
                sys.stdout.write(character)
                sys.stdout.flush()
    finally:
        termios.tcsetattr(file_descriptor, termios.TCSADRAIN, old_settings)


def main():
    students = load_students()
    print("\nStudent Grade Calculator")

    try:
        while True:
            print(
                "\n1. Add student\n"
                "2. Display all students\n"
                "3. Class statistics\n"
                "4. Search by name\n"
                "5. Save records"
            )
            choice = read_menu_choice()

            if choice in ("\x1b", "esc"):
                break
            if choice == "1":
                add_student(students)
            elif choice == "2":
                display_students(students)
            elif choice == "3":
                display_statistics(students)
            elif choice == "4":
                search_students(students)
            elif choice == "5":
                save_students(students)
            else:
                print("Please choose 1, 2, 3, 4, or 5, or press ESC.")
    except (EOFError, KeyboardInterrupt):
        print("\nExiting the program.")
    finally:
        save_students(students)


if __name__ == "__main__":
    main()
