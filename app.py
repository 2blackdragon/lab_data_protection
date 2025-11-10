import tkinter as tk
from tkinter import messagebox

from db import UserDatabase
from dialogs.add_user_dialog import AddUserDialog
from dialogs.change_password_dialog import PasswordChangeDialog
from dialogs.login_dialog import LoginDialog
from dialogs.password_dialog import PasswordDialog
from dialogs.user_list_dialog import UserListDialog
from session import Session


class MainApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.db = None
        self.title('Программа управления пользователями')
        self.geometry('400x300')

        self.session = Session()

        self.menubar = tk.Menu(self)
        self.config(menu=self.menubar)

        self.status = tk.Label(
            self, text='Не авторизован', bd=1, relief=tk.SUNKEN, anchor=tk.W
        )
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

        self.show_password_dialog()

    def show_password_dialog(self) -> None:
        def on_password_success(password: str) -> None:
            try:
                self.db = UserDatabase(password)
                self.status.config(text='База данных загружена')
                self.open_login_dialog()
            except Exception as e:
                messagebox.showerror('Ошибка', f'Не удалось открыть БД:\n{e}')
                self.destroy()

        PasswordDialog(self, on_password_success)

    def update_menu(self) -> None:
        self.menubar.delete(0, tk.END)

        file_menu = tk.Menu(self.menubar, tearoff=0)
        file_menu.add_command(label='Выход', command=self.logout)
        self.menubar.add_cascade(label='Файл', menu=file_menu)

        if self.session.is_logged_in and not self.session.user.is_blocked:
            if self.session.user.is_admin:
                admin_menu = tk.Menu(self.menubar, tearoff=0)
                admin_menu.add_command(
                    label='Смена пароля',
                    command=lambda: self.open_password_dialog(
                        self.session.user.username
                    ),
                )
                admin_menu.add_command(
                    label='Список пользователей', command=self.open_user_list_dialog
                )
                admin_menu.add_command(
                    label='Добавить пользователя', command=self.open_add_user_dialog
                )
                self.menubar.add_cascade(label='Администрирование', menu=admin_menu)
            else:
                user_menu = tk.Menu(self.menubar, tearoff=0)
                user_menu.add_command(
                    label='Смена пароля',
                    command=lambda: self.open_password_dialog(
                        self.session.user.username
                    ),
                )
                self.menubar.add_cascade(label='Пользователь', menu=user_menu)

        help_menu = tk.Menu(self.menubar, tearoff=0)
        help_menu.add_command(label='О программе', command=self.show_about)
        self.menubar.add_cascade(label='Справка', menu=help_menu)

        if self.session.is_logged_in:
            role = 'Администратор' if self.session.user.is_admin else 'Пользователь'
            self.status.config(text=f'Вошёл: {self.session.user.username} ({role})')
        else:
            self.status.config(text='Не авторизован')

    def logout(self) -> None:
        self.session.logout()
        self.update_menu()
        LoginDialog(self)

    def open_login_dialog(self) -> None:
        LoginDialog(self)

    def open_password_dialog(self, username: str) -> None:
        PasswordChangeDialog(self, username)

    def open_user_list_dialog(self) -> None:
        UserListDialog(self)

    def open_add_user_dialog(self) -> None:
        AddUserDialog(self)

    def show_about(self) -> None:
        messagebox.showinfo(
            'О программе',
            'Автор: Анастасия Гусак, А-05-22\n'
            'Вариант 6: Наличие букв и знаков арифметических операций.\n',
        )


if __name__ == '__main__':
    app = MainApp()
    app.mainloop()
