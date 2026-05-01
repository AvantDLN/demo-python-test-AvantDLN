# Здесь должно быть представление для работы с книгами согласно README.md

import tkinter as tk
from tkinter import ttk, messagebox
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

class BookView(tk.Frame):
    def __init__(self, parent, book_controller, loan_controller, reader_controller):
        super().__init__(parent)
        self.book_controller = book_controller
        self.loan_controller = loan_controller
        self.reader_controller = reader_controller
        self.selected_book_id = None

        self.create_widgets()
        self.refresh_table()

    def create_widgets(self):
        left_frame = tk.Frame(self)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        tk.Label(left_frame, text="Название:").grid(row=0, column=0, sticky=tk.W)
        self.title_entry = tk.Entry(left_frame)
        self.title_entry.grid(row=0, column=1)

        tk.Label(left_frame, text="Автор:").grid(row=1, column=0, sticky=tk.W)
        self.author_entry = tk.Entry(left_frame)
        self.author_entry.grid(row=1, column=1)

        tk.Label(left_frame, text="ISBN:").grid(row=2, column=0, sticky=tk.W)
        self.isbn_entry = tk.Entry(left_frame)
        self.isbn_entry.grid(row=2, column=1)

        tk.Label(left_frame, text="Год:").grid(row=3, column=0, sticky=tk.W)
        self.year_entry = tk.Entry(left_frame)
        self.year_entry.grid(row=3, column=1)

        tk.Label(left_frame, text="Количество:").grid(row=4, column=0, sticky=tk.W)
        self.quantity_entry = tk.Entry(left_frame)
        self.quantity_entry.grid(row=4, column=1)

        tk.Button(left_frame, text="Добавить", command=self.add_book).grid(row=5, column=0, columnspan=2, pady=5)
        tk.Button(left_frame, text="Обновить", command=self.update_book).grid(row=6, column=0, columnspan=2, pady=5)
        tk.Button(left_frame, text="Удалить", command=self.delete_book).grid(row=7, column=0, columnspan=2, pady=5)

        tk.Label(left_frame, text="Поиск:").grid(row=8, column=0, sticky=tk.W)
        self.search_entry = tk.Entry(left_frame)
        self.search_entry.grid(row=8, column=1)
        tk.Button(left_frame, text="Искать", command=self.search_books).grid(row=9, column=0, columnspan=2, pady=5)

        right_frame = tk.Frame(self)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ('ID', 'Название', 'Автор', 'ISBN', 'Год', 'Всего', 'Доступно')
        self.tree = ttk.Treeview(right_frame, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.pack(fill=tk.BOTH, expand=True)

        self.tree.bind('<<TreeviewSelect>>', self.on_select)

        action_frame = tk.Frame(right_frame)
        action_frame.pack(fill=tk.X, pady=5)

        tk.Button(action_frame, text="Выдать книгу", command=self.borrow_book_dialog).pack(side=tk.LEFT, padx=5)
        tk.Button(action_frame, text="Вернуть книгу", command=self.return_book_dialog).pack(side=tk.LEFT, padx=5)

    def refresh_table(self, books=None):
        for item in self.tree.get_children():
            self.tree.delete(item)

        if books is None:
            books = self.book_controller.get_all_books()

        for book in books:
            self.tree.insert('', tk.END, values=(
                book.id, book.title, book.author, book.isbn, book.year, book.quantity, book.available
            ))

    def on_select(self, event):
        selection = self.tree.selection()
        if selection:
            values = self.tree.item(selection[0])['values']
            self.selected_book_id = values[0]
            self.title_entry.delete(0, tk.END)
            self.title_entry.insert(0, values[1])
            self.author_entry.delete(0, tk.END)
            self.author_entry.insert(0, values[2])
            self.isbn_entry.delete(0, tk.END)
            self.isbn_entry.insert(0, values[3])
            self.year_entry.delete(0, tk.END)
            self.year_entry.insert(0, values[4])
            self.quantity_entry.delete(0, tk.END)
            self.quantity_entry.insert(0, values[5])

    def add_book(self):
        try:
            book_id = self.book_controller.add_book(
                self.title_entry.get(),
                self.author_entry.get(),
                self.isbn_entry.get(),
                int(self.year_entry.get()),
                int(self.quantity_entry.get())
            )
            messagebox.showinfo("Успех", f"Книга добавлена с ID {book_id}")
            self.refresh_table()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def update_book(self):
        if not self.selected_book_id:
            messagebox.showwarning("Предупреждение", "Выберите книгу")
            return
        try:
            self.book_controller.update_book(
                self.selected_book_id,
                title=self.title_entry.get(),
                author=self.author_entry.get(),
                isbn=self.isbn_entry.get(),
                year=int(self.year_entry.get()),
                quantity=int(self.quantity_entry.get())
            )
            messagebox.showinfo("Успех", "Книга обновлена")
            self.refresh_table()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def delete_book(self):
        if not self.selected_book_id:
            messagebox.showwarning("Предупреждение", "Выберите книгу")
            return
        if messagebox.askyesno("Подтверждение", "Удалить книгу?"):
            self.book_controller.delete_book(self.selected_book_id)
            self.refresh_table()

    def search_books(self):
        query = self.search_entry.get()
        if query:
            books = self.book_controller.search_books(query)
            self.refresh_table(books)

    def borrow_book_dialog(self):
        if not self.selected_book_id:
            messagebox.showwarning("Предупреждение", "Выберите книгу")
            return

        dialog = tk.Toplevel(self)
        dialog.title("Выдача книги")
        dialog.geometry("300x200")

        readers = self.reader_controller.get_all_readers()
        reader_dict = {f"{r.name} (ID: {r.id})": r.id for r in readers}

        tk.Label(dialog, text="Читатель:").pack()
        reader_var = tk.StringVar()
        reader_combo = ttk.Combobox(dialog, textvariable=reader_var, values=list(reader_dict.keys()))
        reader_combo.pack()

        tk.Label(dialog, text="Дней до возврата:").pack()
        days_entry = tk.Entry(dialog)
        days_entry.insert(0, "14")
        days_entry.pack()

        def do_borrow():
            reader_name = reader_var.get()
            if reader_name not in reader_dict:
                messagebox.showerror("Ошибка", "Выберите читателя")
                return

            book = self.book_controller.get_book(self.selected_book_id)
            if not book or not book.is_available():
                messagebox.showerror("Ошибка", "Книга недоступна")
                return

            try:
                days = int(days_entry.get())
                loan_date = datetime.now()
                return_date = loan_date + timedelta(days=days)
                self.loan_controller.create_loan(
                    self.selected_book_id,
                    reader_dict[reader_name],
                    loan_date,
                    return_date
                )
                self.book_controller.borrow_book(self.selected_book_id)
                messagebox.showinfo("Успех", "Книга выдана")
                self.refresh_table()
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

        tk.Button(dialog, text="Выдать", command=do_borrow).pack(pady=10)

    def return_book_dialog(self):
        if not self.selected_book_id:
            messagebox.showwarning("Предупреждение", "Выберите книгу")
            return

        loans = self.loan_controller.get_all_loans()
        active_loans = [l for l in loans if l.book_id == self.selected_book_id and not l.is_returned]

        if not active_loans:
            messagebox.showinfo("Информация", "Нет активных выдач для этой книги")
            return

        dialog = tk.Toplevel(self)
        dialog.title("Возврат книги")
        dialog.geometry("400x200")

        loan_dict = {f"Выдача #{l.id}": l for l in active_loans}
        tk.Label(dialog, text="Выберите выдачу:").pack()
        loan_var = tk.StringVar()
        loan_combo = ttk.Combobox(dialog, textvariable=loan_var, values=list(loan_dict.keys()))
        loan_combo.pack()

        def do_return():
            key = loan_var.get()
            if key not in loan_dict:
                messagebox.showerror("Ошибка", "Выберите выдачу")
                return
            loan = loan_dict[key]
            self.loan_controller.return_book(loan.id)
            self.book_controller.return_book(self.selected_book_id)
            messagebox.showinfo("Успех", "Книга возвращена")
            self.refresh_table()
            dialog.destroy()

        tk.Button(dialog, text="Вернуть", command=do_return).pack(pady=10)