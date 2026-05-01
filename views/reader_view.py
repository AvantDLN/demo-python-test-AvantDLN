# Здесь должно быть представление для работы с читателями согласно README.md

import tkinter as tk
from tkinter import ttk, messagebox

class ReaderView(tk.Frame):
    def __init__(self, parent, reader_controller, loan_controller):
        super().__init__(parent)
        self.reader_controller = reader_controller
        self.loan_controller = loan_controller
        self.selected_reader_id = None

        self.create_widgets()
        self.refresh_table()

    def create_widgets(self):
        left_frame = tk.Frame(self)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        tk.Label(left_frame, text="Имя:").grid(row=0, column=0, sticky=tk.W)
        self.name_entry = tk.Entry(left_frame)
        self.name_entry.grid(row=0, column=1)

        tk.Label(left_frame, text="Email:").grid(row=1, column=0, sticky=tk.W)
        self.email_entry = tk.Entry(left_frame)
        self.email_entry.grid(row=1, column=1)

        tk.Label(left_frame, text="Телефон:").grid(row=2, column=0, sticky=tk.W)
        self.phone_entry = tk.Entry(left_frame)
        self.phone_entry.grid(row=2, column=1)

        tk.Button(left_frame, text="Добавить", command=self.add_reader).grid(row=3, column=0, columnspan=2, pady=5)
        tk.Button(left_frame, text="Обновить", command=self.update_reader).grid(row=4, column=0, columnspan=2, pady=5)
        tk.Button(left_frame, text="Удалить", command=self.delete_reader).grid(row=5, column=0, columnspan=2, pady=5)

        right_frame = tk.Frame(self)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ('ID', 'Имя', 'Email', 'Телефон', 'Дата регистрации')
        self.tree = ttk.Treeview(right_frame, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.pack(fill=tk.BOTH, expand=True)

        self.tree.bind('<<TreeviewSelect>>', self.on_select)

        loans_frame = tk.LabelFrame(right_frame, text="Выдачи читателя")
        loans_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        loan_columns = ('ID книги', 'Дата выдачи', 'Дата возврата', 'Возвращена')
        self.loan_tree = ttk.Treeview(loans_frame, columns=loan_columns, show='headings')
        for col in loan_columns:
            self.loan_tree.heading(col, text=col)
        self.loan_tree.pack(fill=tk.BOTH, expand=True)

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        readers = self.reader_controller.get_all_readers()
        for reader in readers:
            self.tree.insert('', tk.END, values=(
                reader.id, reader.name, reader.email, reader.phone, reader.registration_date.strftime("%Y-%m-%d %H:%M")
            ))

    def on_select(self, event):
        selection = self.tree.selection()
        if selection:
            values = self.tree.item(selection[0])['values']
            self.selected_reader_id = values[0]
            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, values[1])
            self.email_entry.delete(0, tk.END)
            self.email_entry.insert(0, values[2])
            self.phone_entry.delete(0, tk.END)
            self.phone_entry.insert(0, values[3])

            for item in self.loan_tree.get_children():
                self.loan_tree.delete(item)

            loans = self.reader_controller.get_reader_loans(self.selected_reader_id)
            for loan in loans:
                self.loan_tree.insert('', tk.END, values=(
                    loan.book_id, loan.loan_date.strftime("%Y-%m-%d"), loan.return_date.strftime("%Y-%m-%d"), "Да" if loan.is_returned else "Нет"
                ))

    def add_reader(self):
        try:
            reader_id = self.reader_controller.add_reader(
                self.name_entry.get(),
                self.email_entry.get(),
                self.phone_entry.get()
            )
            messagebox.showinfo("Успех", f"Читатель добавлен с ID {reader_id}")
            self.refresh_table()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def update_reader(self):
        if not self.selected_reader_id:
            messagebox.showwarning("Предупреждение", "Выберите читателя")
            return
        try:
            self.reader_controller.update_reader(
                self.selected_reader_id,
                name=self.name_entry.get(),
                email=self.email_entry.get(),
                phone=self.phone_entry.get()
            )
            messagebox.showinfo("Успех", "Читатель обновлён")
            self.refresh_table()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def delete_reader(self):
        if not self.selected_reader_id:
            messagebox.showwarning("Предупреждение", "Выберите читателя")
            return
        if messagebox.askyesno("Подтверждение", "Удалить читателя?"):
            self.reader_controller.delete_reader(self.selected_reader_id)
            self.refresh_table()
            self.selected_reader_id = None