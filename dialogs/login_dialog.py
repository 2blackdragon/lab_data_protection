import tkinter as tk
from tkinter import messagebox

from db import AuthError
from utils import PasswordRestrictionError, check_password


class LoginDialog(tk.Toplevel):
    def __init__(self, master: 'MainApp') -> None:
        super().__init__(master)
        self.master = master
        self.count_tries = 0
        self.title('Вход в систему')
        self.geometry('300x180')
        self.resizable(False, False)

        tk.Label(self, text='Имя пользователя:').pack(pady=5)
        self.username_entry = tk.Entry(self)
        self.username_entry.pack(pady=5)

        tk.Label(self, text='Пароль:').pack(pady=5)
        self.password_entry = tk.Entry(self, show='*')
        self.password_entry.pack(pady=5)

        tk.Button(self, text='Войти', command=self.try_login).pack(pady=10)

    def try_login(self) -> None:
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if self.count_tries >= 3:
            messagebox.showerror(
                'Ошибка', 'Превышенно кол-во неверно введенных паролей'
            )
            self.destroy()
            return

        try:
            user = self.master.db.validate_login(username=username, password=password)
        except AuthError as e:
            if str(e) == 'Wrong password':
                self.count_tries += 1
            messagebox.showerror('Ошибка', str(e))
            return

        if user.password_restriction or user.password == '' or user.username == 'ADMIN':
            try:
                check_password(password)
            except PasswordRestrictionError:
                self.master.open_password_dialog(username)
                return

        self.master.session.login(user=user)
        self.destroy()
        self.master.update_menu()
