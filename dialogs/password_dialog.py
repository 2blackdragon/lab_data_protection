import tkinter as tk
from collections.abc import Callable
from tkinter import messagebox

from user import User
from utils import load_encrypted_db, save_encrypted_db

DB_FILE = 'users.enc'


class PasswordDialog(tk.Toplevel):
    def __init__(
        self,
        parent: 'MainApp',
        callback: Callable[[str], None],
    ) -> None:
        super().__init__(parent)
        self.parent = parent
        self.callback = callback
        self.attempts = 0
        self.max_attempts = 3

        self.title('Ввод парольной фразы')
        self.geometry('350x150')
        self.resizable(False, False)
        self.grab_set()
        self.transient(parent)
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - 175
        y = (self.winfo_screenheight() // 2) - 75
        self.geometry(f'+{x}+{y}')

        self.create_widgets()
        self.protocol('WM_DELETE_WINDOW', self.on_close)

    def create_widgets(self) -> None:
        frame = tk.Frame(self, padx=20, pady=20)
        frame.pack(expand=True)
        tk.Label(frame, text='Парольная фраза:', font=('Arial', 10)).pack(anchor='w')
        self.entry = tk.Entry(frame, show='*', width=30)
        self.entry.pack(pady=5)
        self.entry.focus_set()
        self.entry.bind('<Return>', lambda e: self.submit())

        btns = tk.Frame(frame)
        btns.pack(pady=10)
        tk.Button(btns, text='OK', command=self.submit).pack(side=tk.LEFT, padx=5)
        tk.Button(btns, text='Отмена', command=self.on_close).pack(side=tk.LEFT, padx=5)

    def submit(self) -> None:
        self.attempts += 1
        password = self.entry.get().strip()
        if not password:
            messagebox.showerror('Ошибка', 'Парольная фраза не может быть пустой.')
            return

        if self.try_open_db(password):
            self.destroy()
            self.callback(password)
        else:
            remaining = self.max_attempts - self.attempts
            if remaining <= 0:
                messagebox.showerror(
                    'Ошибка', 'Слишком много попыток. Программа завершает работу.'
                )
                self.parent.destroy()
            else:
                messagebox.showerror(
                    'Ошибка', f'Неверная парольная фраза. Осталось попыток: {remaining}'
                )

    def try_open_db(self, password: str) -> bool:
        try:
            users = load_encrypted_db(password)
            print(f'[DEBUG] Загружено пользователей: {len(users)}')

            if not any(u.username == 'ADMIN' and u.is_admin for u in users):
                print('[DEBUG] Админ не найден → создаём')
                admin = User(
                    username='ADMIN',
                    password='',
                    is_admin=True,
                    is_blocked=False,
                    password_restriction=True,
                )
                users.append(admin)
                save_encrypted_db(users, password)
            return True

        except FileNotFoundError:
            print('[DEBUG] Файл users.enc не найден → создаём новую базу')
            admin = User(
                username='ADMIN',
                password='',
                is_admin=True,
                is_blocked=False,
                password_restriction=True,
            )
            save_encrypted_db([admin], password)
            return True

        except Exception as e:
            print(f'[ОШИБКА РАСШИФРОВКИ] {e}')
            return False

    def on_close(self) -> None:
        self.parent.destroy()
