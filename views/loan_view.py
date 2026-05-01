import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

class LoanView(tk.Frame):
    def __init__(self, parent, loan_controller, book_controller, reader_controller):
        super().__init__(parent)
        self.loan_controller = loan_controller
        self.book_controller = book_controller
        self.reader_controller = reader_controller

        self.create_widgets()
        self.refresh_table()

    def create_widgets(self):
        top_frame = tk.Frame(self)
        top_frame.pack(fill=tk.X, padx=5, pady=5)

        tk.Button(top_frame, text="Новая выдача", command=self.create_loan_dialog).pack(side=tk.LEFT, padx=5)
        tk.Button(top_frame, text="Вернуть книгу", command=self.return_book_dialog).pack(side=tk.LEFT, padx=5)
        tk.Button(top_frame, text="Просроченные", command=self.show_overdue).pack(side=tk.LEFT, padx=5)
        tk.Button(top_frame, text="Обновить", command=self.refresh_table).pack(side=tk.LEFT, padx=5)

        filter_frame = tk.Frame(self)
        filter_frame.pack(fill=tk.X, padx=5, pady=5)
        tk.Label(filter_frame, text="Фильтр:").pack(side=tk.LEFT)
        self.filter_var = tk.StringVar()
        self.filter_combo = ttk.Combobox(filter_frame, textvariable=self.filter_var, values=["Все", "Активные", "Возвращённые", "Просроченные"])
        self.filter_combo.pack(side=tk.LEFT, padx=5)
        self.filter_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_table())

        columns = ('ID', 'Книга', 'Читатель', 'Дата выдачи', 'Дата возврата', 'Статус')
        self.tree = ttk.Treeview(self, columns=columns, show='headings', height=20)
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        loans = self.loan_controller.get_all_loans()
        filter_by = self.filter_var.get()

        for loan in loans:
            book = self.book_controller.get_book(loan.book_id)
            reader = self.reader_controller.get_reader(loan.reader_id)

            book_title = book.title if book else f"ID {loan.book_id}"
            reader_name = reader.name if reader else f"ID {loan.reader_id}"
            status = "Возвращена" if loan.is_returned else ("Просрочена" if loan.is_overdue() else "Активна")

            if filter_by == "Активные" and (loan.is_returned or loan.is_overdue()):
                continue
            if filter_by == "Возвращённые" and not loan.is_returned:
                continue
            if filter_by == "Просроченные" and (loan.is_returned or not loan.is_overdue()):
                continue

            self.tree.insert('', tk.END, values=(
                loan.id, book_title, reader_name,
                loan.loan_date.strftime("%Y-%m-%d"),
                loan.return_date.strftime("%Y-%m-%d"),
                status
            ))

    def create_loan_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title("Новая выдача")
        dialog.geometry("400x350")

        tk.Label(dialog, text="Книга:").pack(pady=5)
        books = self.book_controller.get_all_books()
        available_books = [b for b in books if b.is_available()]
        book_dict = {f"{b.title} (ID: {b.id})": b.id for b in available_books}
        book_var = tk.StringVar()
        book_combo = ttk.Combobox(dialog, textvariable=book_var, values=list(book_dict.keys()))
        book_combo.pack(pady=5)

        tk.Label(dialog, text="Читатель:").pack(pady=5)
        readers = self.reader_controller.get_all_readers()
        reader_dict = {f"{r.name} (ID: {r.id})": r.id for r in readers}
        reader_var = tk.StringVar()
        reader_combo = ttk.Combobox(dialog, textvariable=reader_var, values=list(reader_dict.keys()))
        reader_combo.pack(pady=5)

        tk.Label(dialog, text="Дней до возврата:").pack(pady=5)
        days_entry = tk.Entry(dialog)
        days_entry.insert(0, "14")
        days_entry.pack(pady=5)

        def do_create():
            book_key = book_var.get()
            reader_key = reader_var.get()
            if not book_key or not reader_key:
                messagebox.showerror("Ошибка", "Выберите книгу и читателя")
                return
            try:
                days = int(days_entry.get())
                loan_date = datetime.now()
                return_date = loan_date + timedelta(days=days)
                self.loan_controller.create_loan(
                    book_dict[book_key],
                    reader_dict[reader_key],
                    loan_date,
                    return_date
                )
                self.book_controller.borrow_book(book_dict[book_key])
                messagebox.showinfo("Успех", "Книга выдана")
                dialog.destroy()
                self.refresh_table()
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

        tk.Button(dialog, text="Выдать", command=do_create).pack(pady=10)

    def return_book_dialog(self):
        loans = self.loan_controller.get_all_loans()
        active_loans = [l for l in loans if not l.is_returned]

        if not active_loans:
            messagebox.showinfo("Информация", "Нет активных выдач")
            return

        dialog = tk.Toplevel(self)
        dialog.title("Возврат книги")
        dialog.geometry("400x300")

        loan_dict = {}
        for loan in active_loans:
            book = self.book_controller.get_book(loan.book_id)
            reader = self.reader_controller.get_reader(loan.reader_id)
            book_title = book.title if book else f"ID {loan.book_id}"
            reader_name = reader.name if reader else f"ID {loan.reader_id}"
            loan_dict[f"#{loan.id}: {book_title} -> {reader_name}"] = loan

        tk.Label(dialog, text="Выберите выдачу:").pack(pady=5)
        loan_var = tk.StringVar()
        loan_combo = ttk.Combobox(dialog, textvariable=loan_var, values=list(loan_dict.keys()))
        loan_combo.pack(pady=5)

        def do_return():
            key = loan_var.get()
            if not key:
                messagebox.showerror("Ошибка", "Выберите выдачу")
                return
            loan = loan_dict[key]
            self.loan_controller.return_book(loan.id)
            self.book_controller.return_book(loan.book_id)
            messagebox.showinfo("Успех", "Книга возвращена")
            dialog.destroy()
            self.refresh_table()

        tk.Button(dialog, text="Вернуть", command=do_return).pack(pady=10)

    def show_overdue(self):
        self.filter_var.set("Просроченные")
        self.refresh_table()