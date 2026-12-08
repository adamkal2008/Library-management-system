"""Exercise 3: Library Management System (SQLite)
Uses parameterised SQL queries and exception handling throughout.
"""
import sqlite3

DB_NAME = "library.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_table():
    """Create the books table if it does not exist yet."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS books (
                book_id   INTEGER PRIMARY KEY AUTOINCREMENT,
                isbn      TEXT    NOT NULL UNIQUE,
                title     TEXT    NOT NULL,
                author    TEXT    NOT NULL,
                category  TEXT,
                year      INTEGER,
                copies    INTEGER NOT NULL DEFAULT 1
            )
        """)


def print_books(rows):
    if not rows:
        print("  No books found.")
        return
    print(f"  {'ID':<4} {'ISBN':<18} {'Title':<30} {'Author':<20} {'Category':<12} {'Year':<5} Copies")
    print("  " + "-" * 98)
    for r in rows:
        print(f"  {r[0]:<4} {r[1]:<18} {r[2]:<30} {r[3]:<20} {str(r[4] or ''):<12} {str(r[5] or ''):<5} {r[6]}")


# ---------- 1. Book registration ----------
def register_book(isbn, title, author, category, year, copies):
    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO books (isbn, title, author, category, year, copies) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (isbn, title, author, category, year, copies),
            )
        print("Book registered successfully.")
    except sqlite3.IntegrityError:
        print(f"Error: a book with ISBN {isbn} already exists.")
    except sqlite3.Error as e:
        print("Database error:", e)


# ---------- 2. Book retrieval ----------
def view_all_books():
    try:
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM books ORDER BY title").fetchall()
        print_books(rows)
    except sqlite3.Error as e:
        print("Database error:", e)


# ---------- 3. Book searching ----------
def search_books(keyword):
    """Search by title, author or ISBN (partial match, case-insensitive)."""
    try:
        pattern = f"%{keyword}%"
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ?",
                (pattern, pattern, pattern),
            ).fetchall()
        print_books(rows)
    except sqlite3.Error as e:
        print("Database error:", e)


# ---------- 4. Book modification ----------
def update_book(book_id, title, author, category, year, copies):
    try:
        with get_connection() as conn:
            cur = conn.execute(
                "UPDATE books SET title = ?, author = ?, category = ?, year = ?, copies = ? "
                "WHERE book_id = ?",
                (title, author, category, year, copies, book_id),
            )
        if cur.rowcount == 0:
            print("No book found with that ID.")
        else:
            print("Book updated successfully.")
    except sqlite3.Error as e:
        print("Database error:", e)


# ---------- 5. Book deletion ----------
def delete_book(book_id):
    try:
        with get_connection() as conn:
            cur = conn.execute("DELETE FROM books WHERE book_id = ?", (book_id,))
        if cur.rowcount == 0:
            print("No book found with that ID.")
        else:
            print("Book deleted successfully.")
    except sqlite3.Error as e:
        print("Database error:", e)


def get_book(book_id):
    with get_connection() as conn:
        return conn.execute("SELECT * FROM books WHERE book_id = ?", (book_id,)).fetchone()


# ---------- Input helpers ----------
def ask_int(prompt, default=None):
    """Keep asking until the user enters a whole number (blank keeps the default)."""
    while True:
        value = input(prompt).strip()
        if value == "" and default is not None:
            return default
        try:
            return int(value)
        except ValueError:
            print("Please enter a valid whole number.")


def menu():
    print("\n========== LIBRARY MANAGEMENT SYSTEM ==========")
    print("1. Register a book")
    print("2. View all books")
    print("3. Search for a book")
    print("4. Modify a book")
    print("5. Delete a book")
    print("6. Exit")


def main():
    create_table()
    while True:
        menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            isbn = input("ISBN: ").strip()
            title = input("Title: ").strip()
            author = input("Author: ").strip()
            category = input("Category: ").strip()
            year = ask_int("Year published: ")
            copies = ask_int("Number of copies: ")
            if not isbn or not title or not author:
                print("ISBN, title and author cannot be empty.")
            else:
                register_book(isbn, title, author, category, year, copies)

        elif choice == "2":
            view_all_books()

        elif choice == "3":
            keyword = input("Search by title, author or ISBN: ").strip()
            search_books(keyword)

        elif choice == "4":
            book_id = ask_int("Enter the ID of the book to modify: ")
            book = get_book(book_id)
            if book is None:
                print("No book found with that ID.")
                continue
            print("Press Enter to keep the current value.")
            title = input(f"Title [{book[2]}]: ").strip() or book[2]
            author = input(f"Author [{book[3]}]: ").strip() or book[3]
            category = input(f"Category [{book[4]}]: ").strip() or book[4]
            year = ask_int(f"Year [{book[5]}]: ", default=book[5])
            copies = ask_int(f"Copies [{book[6]}]: ", default=book[6])
            update_book(book_id, title, author, category, year, copies)

        elif choice == "5":
            book_id = ask_int("Enter the ID of the book to delete: ")
            confirm = input("Are you sure? (yes/no): ").strip().lower()
            if confirm == "yes":
                delete_book(book_id)
            else:
                print("Delete cancelled.")

        elif choice == "6":
            print("Goodbye!")
            break

        else:
            print("Invalid choice. Please enter a number from 1 to 6.")


if __name__ == "__main__":
    main()
