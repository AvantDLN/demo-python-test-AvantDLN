class Book:
    def __init__(self, title, author, isbn, year, quantity):
        if not title or not isinstance(title, str):
            raise ValueError("Название книги не может быть пустым")
        if not author or not isinstance(author, str):
            raise ValueError("Автор не может быть пустым")
        if not isbn or not isinstance(isbn, str):
            raise ValueError("ISBN не может быть пустым")
        if not isinstance(year, int) or year < 0 or year > 2025:
            raise ValueError("Некорректный год издания")
        if not isinstance(quantity, int) or quantity < 0:
            raise ValueError("Количество не может быть отрицательным")
        
        self.id = None
        self.title = title
        self.author = author
        self.isbn = isbn
        self.year = year
        self.quantity = quantity
        self.available = quantity
    def borrow_book(self):
        if self.available > 0:
            self.available -= 1
            return True
        return False

    def return_book(self):
        if self.available < self.quantity:
            self.available += 1
            return True
        return False

    def is_available(self):
        return self.available > 0

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'author': self.author,
            'isbn': self.isbn,
            'year': self.year,
            'quantity': self.quantity,
            'available': self.available
        }