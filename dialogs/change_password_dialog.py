import tkinter as tk
from tkinter import messagebox

from app import MainApp
from utils import PasswordRestrictionError, check_password, compute_key, hashed_password


class PasswordChangeDialog(tk.Toplevel):
    def __init__(
        self,
        master: 'MainApp',
        username: str,
    ) -> None:
        super().__init__(master)
        self.master = master
        self.username = username
        self.title(
            f'Смена пароля {"администратора" if self.username else "пользователя"}'
        )
        self.geometry('300x300')

        tk.Label(self, text=f'Старый пароль для {self.username}:').pack(pady=5)
        self.old_pass_entry = tk.Entry(self, show='*')
        self.old_pass_entry.pack(pady=5)

        tk.Label(self, text='Новый пароль:').pack(pady=5)
        self.new_pass_entry = tk.Entry(self, show='*')
        self.new_pass_entry.pack(pady=5)

        tk.Label(self, text='Подтвердите новый пароль:').pack(pady=5)
        self.confirm_pass_entry = tk.Entry(self, show='*')
        self.confirm_pass_entry.pack(pady=5)

        tk.Button(self, text='Сменить пароль', command=self.change_password).pack(
            pady=10
        )

    def change_password(self) -> None:
        old_pass = self.old_pass_entry.get()
        new_pass = self.new_pass_entry.get()
        confirm_pass = self.confirm_pass_entry.get()

        user = self.master.db.get_user(username=self.username)
        key = compute_key(user.username)

        if user.password_restriction:
            try:
                check_password(new_pass)
            except PasswordRestrictionError as e:
                messagebox.showerror('Ошибка', str(e))
                return

        if hashed_password(old_pass, key) != user.password:
            tk.messagebox.showerror('Ошибка', 'Старый пароль неверный')
            return

        if new_pass != confirm_pass:
            tk.messagebox.showerror('Ошибка', 'Новые пароли не совпадают!')
            return

        self.master.db.change_password(user.username, new_pass)

        tk.messagebox.showinfo('Успех', f'Пароль для {self.username} успешно изменен')
        self.destroy()
