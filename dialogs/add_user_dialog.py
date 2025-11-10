import tkinter as tk
from tkinter import messagebox

from db import AddUserError


class AddUserDialog(tk.Toplevel):
    def __init__(self, master: 'MainApp') -> None:
        super().__init__(master)
        self.master = master
        self.title('Добавление пользователя')
        self.geometry('300x180')
        self.resizable(False, False)

        tk.Label(self, text='Имя пользователя:').pack(pady=5)
        self.username_entry = tk.Entry(self)
        self.username_entry.pack(pady=5)

        tk.Button(self, text='Добавить', command=self.add_user).pack(pady=10)

    def add_user(self) -> None:
        username = self.username_entry.get().strip()

        try:
            self.master.db.add_user(username)
            self.destroy()
        except AddUserError as e:
            messagebox.showerror('Ошибка', str(e))
