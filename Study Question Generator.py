"""
4) 🧠 ADVANCED STUDY QUESTION GENERATOR

Features:
- SQLite database
- Automatic database upgrades
- Add, edit and delete questions
- Search questions
- Subject and category organization
- Difficulty levels
- Random question generator
- Practice quizzes
- Flashcard mode
- Score tracking
- Study statistics
- Quiz history
- Automatic sample questions
"""

import sqlite3
import random
import time

DB = "study.db"


# ==========================================
# DATABASE CONNECTION AND UPGRADES
# ==========================================

def connect():

    conn = sqlite3.connect(DB)

    # Create questions table if it doesn't exist
    conn.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            difficulty TEXT DEFAULT 'Medium',
            category TEXT DEFAULT 'General'
        )
    """)

    # Check existing columns
    columns = conn.execute(
        "PRAGMA table_info(questions)"
    ).fetchall()

    column_names = [column[1] for column in columns]

    # Automatically upgrade older databases
    if "difficulty" not in column_names:
        conn.execute("""
            ALTER TABLE questions
            ADD COLUMN difficulty TEXT DEFAULT 'Medium'
        """)

    if "category" not in column_names:
        conn.execute("""
            ALTER TABLE questions
            ADD COLUMN category TEXT DEFAULT 'General'
        """)

    # Create study history table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS study_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT,
            correct INTEGER,
            total INTEGER,
            accuracy REAL,
            date TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    return conn


# ==========================================
# SAMPLE DATA
# ==========================================

def add_sample_data():

    conn = connect()

    count = conn.execute(
        "SELECT COUNT(*) FROM questions"
    ).fetchone()[0]

    if count == 0:

        samples = [

            # MATH
            ("Math", "What is 12 x 8?", "96", "Easy", "Multiplication"),
            ("Math", "What is the square root of 144?", "12", "Easy", "Algebra"),
            ("Math", "Solve: 5x = 40", "x = 8", "Medium", "Algebra"),
            ("Math", "What is 15% of 200?", "30", "Medium", "Percentages"),
            ("Math", "What is pi to 2 decimal places?", "3.14", "Easy", "Geometry"),

            # COMPUTER SCIENCE
            ("Computer Science", "What does CPU stand for?", "Central Processing Unit", "Easy", "Hardware"),
            ("Computer Science", "What does RAM stand for?", "Random Access Memory", "Easy", "Hardware"),
            ("Computer Science", "What is a variable?", "A named storage location for data", "Medium", "Programming"),
            ("Computer Science", "What does SQL stand for?", "Structured Query Language", "Medium", "Databases"),
            ("Computer Science", "What is a loop?", "A structure that repeats instructions", "Easy", "Programming"),
            ("Computer Science", "What does a primary key do?", "Uniquely identifies each database record", "Hard", "Databases"),

            # HISTORY
            ("History", "In what year did Canada become a country?", "1867", "Easy", "Canadian History"),
            ("History", "Who was Louis Riel?", "A Métis leader", "Easy", "Canadian History"),
            ("History", "When did World War One begin?", "1914", "Easy", "World History"),
            ("History", "What was the Indian Act of 1876?", "A law that controlled many aspects of First Nations life and status", "Hard", "Canadian History"),

            # SCIENCE
            ("Science", "What planet is known as the Red Planet?", "Mars", "Easy", "Space"),
            ("Science", "What is the chemical formula for water?", "H2O", "Easy", "Chemistry"),
            ("Science", "What is the powerhouse of the cell?", "Mitochondria", "Medium", "Biology"),
            ("Science", "What gas do plants absorb during photosynthesis?", "Carbon dioxide", "Medium", "Biology")
        ]

        conn.executemany("""
            INSERT INTO questions
            (subject, question, answer, difficulty, category)
            VALUES (?, ?, ?, ?, ?)
        """, samples)

        conn.commit()

        print("Sample questions successfully added!")

    conn.close()


# ==========================================
# ADD QUESTION
# ==========================================

def add_question():

    print("\n========== ADD QUESTION ==========")

    subject = input("Subject: ").strip()
    question = input("Question: ").strip()
    answer = input("Answer: ").strip()

    print("\nDifficulty:")
    print("1. Easy")
    print("2. Medium")
    print("3. Hard")

    choice = input("Choose difficulty: ")

    difficulties = {
        "1": "Easy",
        "2": "Medium",
        "3": "Hard"
    }

    difficulty = difficulties.get(choice, "Medium")

    category = input("Category: ").strip()

    if not subject or not question or not answer:
        print("All fields are required!\n")
        return

    if not category:
        category = "General"

    conn = connect()

    conn.execute("""
        INSERT INTO questions
        (subject, question, answer, difficulty, category)
        VALUES (?, ?, ?, ?, ?)
    """, (subject, question, answer, difficulty, category))

    conn.commit()
    conn.close()

    print("\nQuestion successfully added!\n")


# ==========================================
# VIEW QUESTIONS
# ==========================================

def view_questions():

    conn = connect()

    rows = conn.execute("""
        SELECT id, subject, question, difficulty, category
        FROM questions
        ORDER BY subject
    """).fetchall()

    conn.close()

    if not rows:
        print("\nNo questions available.\n")
        return

    print("\n========== QUESTION BANK ==========")

    for row in rows:

        print("\nID:", row[0])
        print("Subject:", row[1])
        print("Question:", row[2])
        print("Difficulty:", row[3])
        print("Category:", row[4])

    print("\n===================================\n")


# ==========================================
# GENERATE RANDOM QUESTION
# ==========================================

def generate_question():

    subject = input(
        "Enter subject (leave blank for any): "
    ).strip()

    conn = connect()

    if subject:

        rows = conn.execute("""
            SELECT id, question, answer, subject
            FROM questions
            WHERE LOWER(subject) = LOWER(?)
        """, (subject,)).fetchall()

    else:

        rows = conn.execute("""
            SELECT id, question, answer, subject
            FROM questions
        """).fetchall()

    conn.close()

    if not rows:
        print("\nNo questions found!\n")
        return

    question = random.choice(rows)

    print("\n========== RANDOM QUESTION ==========")
    print("Subject:", question[3])
    print("\n", question[1])

    input("\nPress Enter to reveal the answer...")

    print("\nANSWER:")
    print(question[2])

    print()


# ==========================================
# EDIT QUESTION
# ==========================================

def edit_question():

    view_questions()

    try:
        qid = int(input("Enter question ID to edit: "))
    except ValueError:
        print("Invalid ID!\n")
        return

    conn = connect()

    row = conn.execute("""
        SELECT subject, question, answer, difficulty, category
        FROM questions
        WHERE id = ?
    """, (qid,)).fetchone()

    if not row:
        print("Question not found!\n")
        conn.close()
        return

    print("\nPress Enter to keep the current value.")

    subject = input("Subject (" + row[0] + "): ").strip() or row[0]
    question = input("Question (" + row[1] + "): ").strip() or row[1]
    answer = input("Answer (" + row[2] + "): ").strip() or row[2]
    difficulty = input("Difficulty (" + row[3] + "): ").strip() or row[3]
    category = input("Category (" + row[4] + "): ").strip() or row[4]

    if difficulty not in ["Easy", "Medium", "Hard"]:
        print("Invalid difficulty!")
        conn.close()
        return

    conn.execute("""
        UPDATE questions
        SET subject=?, question=?, answer=?,
            difficulty=?, category=?
        WHERE id=?
    """, (subject, question, answer, difficulty, category, qid))

    conn.commit()
    conn.close()

    print("\nQuestion updated successfully!\n")


# ==========================================
# DELETE QUESTION
# ==========================================

def delete_question():

    view_questions()

    try:
        qid = int(input("Enter question ID to delete: "))
    except ValueError:
        print("Invalid ID!\n")
        return

    conn = connect()

    row = conn.execute(
        "SELECT question FROM questions WHERE id=?",
        (qid,)
    ).fetchone()

    if not row:
        print("Question not found!\n")
        conn.close()
        return

    confirm = input(
        "Delete '" + row[0] + "'? (yes/no): "
    ).lower()

    if confirm == "yes":

        conn.execute(
            "DELETE FROM questions WHERE id=?",
            (qid,)
        )

        conn.commit()
        print("Question deleted!\n")

    else:
        print("Deletion cancelled.\n")

    conn.close()


# ==========================================
# SEARCH QUESTIONS
# ==========================================

def search_questions():

    keyword = input(
        "Enter a word to search for: "
    ).strip()

    if not keyword:
        print("Search cannot be empty!\n")
        return

    conn = connect()

    rows = conn.execute("""
        SELECT id, subject, question, difficulty
        FROM questions
        WHERE question LIKE ?
        OR subject LIKE ?
        OR category LIKE ?
    """, (
        "%" + keyword + "%",
        "%" + keyword + "%",
        "%" + keyword + "%"
    )).fetchall()

    conn.close()

    if not rows:
        print("\nNo matching questions found.\n")
        return

    print("\n========== SEARCH RESULTS ==========")

    for row in rows:

        print("\nID:", row[0])
        print("Subject:", row[1])
        print("Question:", row[2])
        print("Difficulty:", row[3])

    print()


# ==========================================
# FLASHCARD MODE
# ==========================================

def flashcard_mode():

    conn = connect()

    rows = conn.execute("""
        SELECT question, answer, subject
        FROM questions
    """).fetchall()

    conn.close()

    if not rows:
        print("No flashcards available!\n")
        return

    random.shuffle(rows)

    print("\n========== FLASHCARD MODE ==========")
    print("Type 'stop' to end flashcard mode.")

    for row in rows:

        print("\nSubject:", row[2])
        print("\nQUESTION:")
        print(row[0])

        choice = input(
            "\nPress Enter to reveal answer or type stop: "
        )

        if choice.lower() == "stop":
            break

        print("\nANSWER:")
        print(row[1])

        input("\nPress Enter for next flashcard...")

    print("\nFlashcard session completed!\n")


# ==========================================
# PRACTICE QUIZ
# ==========================================

def practice_quiz():

    subject = input(
        "Enter subject (blank for all): "
    ).strip()

    difficulty = input(
        "Difficulty (Easy/Medium/Hard/All): "
    ).strip().capitalize()

    if difficulty == "":
        difficulty = "All"

    try:
        amount = int(input("Number of questions: "))
    except ValueError:
        print("Enter a valid number!\n")
        return

    if amount <= 0:
        print("Enter a positive number!\n")
        return

    conn = connect()

    query = """
        SELECT id, subject, question, answer
        FROM questions
        WHERE 1=1
    """

    parameters = []

    if subject:
        query += " AND LOWER(subject)=LOWER(?)"
        parameters.append(subject)

    if difficulty != "All":

        if difficulty not in ["Easy", "Medium", "Hard"]:
            print("Invalid difficulty!\n")
            conn.close()
            return

        query += " AND difficulty=?"
        parameters.append(difficulty)

    rows = conn.execute(
        query, parameters
    ).fetchall()

    conn.close()

    if not rows:
        print("No matching questions found!\n")
        return

    random.shuffle(rows)
    rows = rows[:amount]

    score = 0
    start_time = time.time()

    print("\n========== QUIZ STARTED ==========")

    for number, row in enumerate(rows, start=1):

        print("\nQuestion", str(number) + "/" + str(len(rows)))
        print("Subject:", row[1])
        print(row[2])

        input("\nPress Enter to reveal answer...")

        print("\nCorrect answer:", row[3])

        result = input(
            "Did you get it correct? (yes/no): "
        ).strip().lower()

        while result not in ["yes", "no"]:
            result = input("Please enter yes or no: ").strip().lower()

        if result == "yes":
            score += 1

    end_time = time.time()

    accuracy = (score / len(rows)) * 100
    elapsed = round(end_time - start_time, 2)

    print("\n========== QUIZ RESULTS ==========")
    print("Score:", str(score) + "/" + str(len(rows)))
    print("Accuracy:", str(round(accuracy, 1)) + "%")
    print("Time taken:", elapsed, "seconds")

    if accuracy == 100:
        print("Perfect score! Excellent work!")

    elif accuracy >= 70:
        print("Great job! Keep practicing!")

    elif accuracy >= 50:
        print("Good effort! A little more practice will help.")

    else:
        print("Keep studying! You can improve!")

    conn = connect()

    conn.execute("""
        INSERT INTO study_history
        (subject, correct, total, accuracy)
        VALUES (?, ?, ?, ?)
    """, (
        subject if subject else "All Subjects",
        score,
        len(rows),
        accuracy
    ))

    conn.commit()
    conn.close()

    print("\nQuiz results saved!\n")


# ==========================================
# STUDY STATISTICS
# ==========================================

def show_statistics():

    conn = connect()

    total_questions = conn.execute("""
        SELECT COUNT(*) FROM questions
    """).fetchone()[0]

    subjects = conn.execute("""
        SELECT subject, COUNT(*)
        FROM questions
        GROUP BY subject
    """).fetchall()

    total_quizzes = conn.execute("""
        SELECT COUNT(*) FROM study_history
    """).fetchone()[0]

    results = conn.execute("""
        SELECT SUM(correct), SUM(total), AVG(accuracy)
        FROM study_history
    """).fetchone()

    recent = conn.execute("""
        SELECT subject, correct, total, accuracy, date
        FROM study_history
        ORDER BY id DESC
        LIMIT 5
    """).fetchall()

    conn.close()

    print("\n========== STUDY STATISTICS ==========")

    print("Total questions:", total_questions)
    print("Total quizzes:", total_quizzes)

    print("\nQUESTIONS BY SUBJECT:")

    for subject in subjects:
        print(subject[0] + ":", subject[1], "questions")

    print("\nOVERALL PERFORMANCE:")

    if results[1]:
        print("Questions answered:", results[1])
        print("Correct answers:", results[0])

        overall = (results[0] / results[1]) * 100

        print("Overall accuracy:", str(round(overall, 1)) + "%")

    else:
        print("No quiz results available yet.")

    print("\nRECENT QUIZZES:")

    for quiz in recent:
        print(
            quiz[0] + " | " +
            str(quiz[1]) + "/" + str(quiz[2]) + " | " +
            str(round(quiz[3], 1)) + "% | " +
            quiz[4]
        )

    print()


# ==========================================
# VIEW SUBJECTS
# ==========================================

def view_subjects():

    conn = connect()

    rows = conn.execute("""
        SELECT subject, COUNT(*)
        FROM questions
        GROUP BY subject
        ORDER BY subject
    """).fetchall()

    conn.close()

    print("\n========== AVAILABLE SUBJECTS ==========")

    if not rows:
        print("No subjects available.")

    else:
        for row in rows:
            print(row[0] + ":", row[1], "questions")

    print()


# ==========================================
# MAIN MENU
# ==========================================

def menu():

    add_sample_data()

    while True:

        print("\n" + "=" * 45)
        print("       🧠 STUDY QUESTION GENERATOR")
        print("=" * 45)

        print("1.  Add a question")
        print("2.  Generate random question")
        print("3.  View all questions")
        print("4.  Edit a question")
        print("5.  Delete a question")
        print("6.  Search questions")
        print("7.  Practice quiz")
        print("8.  Flashcard mode")
        print("9.  Study statistics")
        print("10. View subjects")
        print("11. Exit")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            add_question()

        elif choice == "2":
            generate_question()

        elif choice == "3":
            view_questions()

        elif choice == "4":
            edit_question()

        elif choice == "5":
            delete_question()

        elif choice == "6":
            search_questions()

        elif choice == "7":
            practice_quiz()

        elif choice == "8":
            flashcard_mode()

        elif choice == "9":
            show_statistics()

        elif choice == "10":
            view_subjects()

        elif choice == "11":
            print("\nGood luck studying! 📚")
            break

        else:
            print("\nInvalid choice. Try again.\n")


# ==========================================
# RUN PROGRAM
# ==========================================

if __name__ == "__main__":
    menu()
