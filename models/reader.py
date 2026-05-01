import re
from datetime import datetime

class Reader:
    def __init__(self, name, email, phone):
        if not name or not isinstance(name, str):
            raise ValueError("Имя не может быть пустым")
        if not email or not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            raise ValueError("Некорректный email")
        if not phone or not isinstance(phone, str):
            raise ValueError("Телефон не может быть пустым")
        
        self.id = None
        self.name = name
        self.email = email
        self.phone = phone
        self.registration_date = datetime.now()

    def update_info(self, name=None, email=None, phone=None):
        if name is not None:
            self.name = name
        if email is not None:
            self.email = email
        if phone is not None:
            self.phone = phone

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'registration_date': self.registration_date.isoformat()
        }