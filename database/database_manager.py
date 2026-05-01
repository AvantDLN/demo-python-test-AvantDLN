import sqlite3
from datetime import datetime
from models.book import Book
from models.reader import Reader
from models.loan import Loan

class DatabaseManager:
    def __init__(self, db_path='library.db'):
        self.db_path = db_path
        self.connection = None
        self.create_tables()

    def _get_connection(self):
        if self.connection is None:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
        return self.connection

    def close(self):
        if self.connection:
            self.connection.close()
            self.connection = None

    def create_tables(self):
        self.create_book_table()
        self.create_reader_table()
        self.create_loan_table()

    def create_book_table(self):
        conn = self._get_connection()
        conn.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                isbn TEXT UNIQUE NOT NULL,
                year INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                available INTEGER NOT NULL
            )
        ''')
        conn.commit()

    def create_reader_table(self):
        conn = self._get_connection()
        conn.execute('''
            CREATE TABLE IF NOT EXISTS readers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT NOT NULL,
                registration_date TEXT NOT NULL
            )
        ''')
        conn.commit()

    def create_loan_table(self):
        conn = self._get_connection()
        conn.execute('''
            CREATE TABLE IF NOT EXISTS loans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                reader_id INTEGER NOT NULL,
                loan_date TEXT NOT NULL,
                return_date TEXT NOT NULL,
                is_returned INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (book_id) REFERENCES books(id),
                FOREIGN KEY (reader_id) REFERENCES readers(id)
            )
        ''')
        conn.commit()

    def add_book(self, book):
        conn = self._get_connection()
        cursor = conn.execute(
            'INSERT INTO books (title, author, isbn, year, quantity, available) VALUES (?, ?, ?, ?, ?, ?)',
            (book.title, book.author, book.isbn, book.year, book.quantity, book.available)
        )
        conn.commit()
        book.id = cursor.lastrowid
        return book.id

    def get_book_by_id(self, book_id):
        conn = self._get_connection()
        row = conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
        if not row:
            return None
        book = Book(row['title'], row['author'], row['isbn'], row['year'], row['quantity'])
        book.id = row['id']
        book.available = row['available']
        return book

    def get_all_books(self):
        conn = self._get_connection()
        rows = conn.execute('SELECT * FROM books').fetchall()
        books = []
        for row in rows:
            book = Book(row['title'], row['author'], row['isbn'], row['year'], row['quantity'])
            book.id = row['id']
            book.available = row['available']
            books.append(book)
        return books

    def update_book(self, book_id, **kwargs):
        conn = self._get_connection()
        fields = []
        values = []
        for key, value in kwargs.items():
            fields.append(f"{key} = ?")
            values.append(value)
        values.append(book_id)
        conn.execute(f'UPDATE books SET {", ".join(fields)} WHERE id = ?', values)
        conn.commit()

    def delete_book(self, book_id):
        conn = self._get_connection()
        conn.execute('DELETE FROM books WHERE id = ?', (book_id,))
        conn.commit()

    def search_books(self, query):
        conn = self._get_connection()
        rows = conn.execute(
            'SELECT * FROM books WHERE title LIKE ? OR author LIKE ?',
            (f'%{query}%', f'%{query}%')
        ).fetchall()
        books = []
        for row in rows:
            book = Book(row['title'], row['author'], row['isbn'], row['year'], row['quantity'])
            book.id = row['id']
            book.available = row['available']
            books.append(book)
        return books

    def add_reader(self, reader):
        conn = self._get_connection()
        cursor = conn.execute(
            'INSERT INTO readers (name, email, phone, registration_date) VALUES (?, ?, ?, ?)',
            (reader.name, reader.email, reader.phone, reader.registration_date.isoformat())
        )
        conn.commit()
        reader.id = cursor.lastrowid
        return reader.id

    def get_reader_by_id(self, reader_id):
        conn = self._get_connection()
        row = conn.execute('SELECT * FROM readers WHERE id = ?', (reader_id,)).fetchone()
        if not row:
            return None
        reader = Reader(row['name'], row['email'], row['phone'])
        reader.id = row['id']
        reader.registration_date = datetime.fromisoformat(row['registration_date'])
        return reader

    def get_all_readers(self):
        conn = self._get_connection()
        rows = conn.execute('SELECT * FROM readers').fetchall()
        readers = []
        for row in rows:
            reader = Reader(row['name'], row['email'], row['phone'])
            reader.id = row['id']
            reader.registration_date = datetime.fromisoformat(row['registration_date'])
            readers.append(reader)
        return readers

    def update_reader(self, reader_id, **kwargs):
        conn = self._get_connection()
        fields = []
        values = []
        for key, value in kwargs.items():
            fields.append(f"{key} = ?")
            values.append(value)
        values.append(reader_id)
        conn.execute(f'UPDATE readers SET {", ".join(fields)} WHERE id = ?', values)
        conn.commit()

    def delete_reader(self, reader_id):
        conn = self._get_connection()
        conn.execute('DELETE FROM readers WHERE id = ?', (reader_id,))
        conn.commit()

    def add_loan(self, loan):
        conn = self._get_connection()
        cursor = conn.execute(
            'INSERT INTO loans (book_id, reader_id, loan_date, return_date, is_returned) VALUES (?, ?, ?, ?, ?)',
            (loan.book_id, loan.reader_id, loan.loan_date.isoformat(), loan.return_date.isoformat(), loan.is_returned)
        )
        conn.commit()
        loan.id = cursor.lastrowid
        return loan.id

    def get_loan_by_id(self, loan_id):
        conn = self._get_connection()
        row = conn.execute('SELECT * FROM loans WHERE id = ?', (loan_id,)).fetchone()
        if not row:
            return None
        loan = Loan(row['book_id'], row['reader_id'], datetime.fromisoformat(row['loan_date']), datetime.fromisoformat(row['return_date']))
        loan.id = row['id']
        loan.is_returned = bool(row['is_returned'])
        return loan

    def get_all_loans(self):
        conn = self._get_connection()
        rows = conn.execute('SELECT * FROM loans').fetchall()
        loans = []
        for row in rows:
            loan = Loan(row['book_id'], row['reader_id'], datetime.fromisoformat(row['loan_date']), datetime.fromisoformat(row['return_date']))
            loan.id = row['id']
            loan.is_returned = bool(row['is_returned'])
            loans.append(loan)
        return loans

    def update_loan(self, loan_id, **kwargs):
        conn = self._get_connection()
        fields = []
        values = []
        for key, value in kwargs.items():
            fields.append(f"{key} = ?")
            values.append(value)
        values.append(loan_id)
        conn.execute(f'UPDATE loans SET {", ".join(fields)} WHERE id = ?', values)
        conn.commit()

    def get_reader_loans(self, reader_id):
        conn = self._get_connection()
        rows = conn.execute('SELECT * FROM loans WHERE reader_id = ?', (reader_id,)).fetchall()
        loans = []
        for row in rows:
            loan = Loan(row['book_id'], row['reader_id'], datetime.fromisoformat(row['loan_date']), datetime.fromisoformat(row['return_date']))
            loan.id = row['id']
            loan.is_returned = bool(row['is_returned'])
            loans.append(loan)
        return loans

    def get_overdue_loans(self):
        conn = self._get_connection()
        rows = conn.execute(
            'SELECT * FROM loans WHERE is_returned = 0 AND return_date < ?',
            (datetime.now().isoformat(),)
        ).fetchall()
        loans = []
        for row in rows:
            loan = Loan(row['book_id'], row['reader_id'], datetime.fromisoformat(row['loan_date']), datetime.fromisoformat(row['return_date']))
            loan.id = row['id']
            loan.is_returned = bool(row['is_returned'])
            loans.append(loan)
        return loans