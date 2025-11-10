import tkinter as tk
from tkinter import messagebox, ttk


class UserListDialog(tk.Toplevel):
    def __init__(self, master: 'MainApp') -> None:
        super().__init__(master)
        self.master = master
        self.title('Список пользователей')
        self.geometry('550x350')

        columns = ('username', 'blocked', 'restricted')
        self.tree = ttk.Treeview(self, columns=columns, show='headings', height=12)
        self.tree.heading('username', text='Имя пользователя')
        self.tree.heading('blocked', text='Блокировка')
        self.tree.heading('restricted', text='Ограничение пароля')

        self.tree.column('username', width=200, anchor='center')
        self.tree.column('blocked', width=150, anchor='center')
        self.tree.column('restricted', width=180, anchor='center')

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.tree.bind('<Double-1>', self.on_double_click)

        btn_frame = tk.Frame(self)
        btn_frame.pack(fill=tk.X, pady=10)

        tk.Button(
            btn_frame, text='Сохранить изменения', command=self.save_changes
        ).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text='Обновить', command=self.refresh).pack(
            side=tk.LEFT, padx=5
        )
        tk.Button(btn_frame, text='Закрыть', command=self.destroy).pack(
            side=tk.RIGHT, padx=5
        )

        self.refresh()

    def refresh(self) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)

        list_users = self.master.db.list_users()
        for user in list_users:
            self.tree.insert(
                '',
                tk.END,
                values=(
                    user.username,
                    'Да' if user.is_blocked else 'Нет',
                    'Да' if user.password_restriction else 'Нет',
                ),
            )

    def on_double_click(self, event: tk.Event) -> None:
        item_id = self.tree.focus()
        if not item_id:
            return

        col = self.tree.identify_column(event.x)
        values = list(self.tree.item(item_id, 'values'))
        username = values[0]

        if username == 'ADMIN':
            messagebox.showwarning('Запрет', 'Изменения для администратора запрещены!')
            return

        if col == '#2':
            values[1] = 'Нет' if values[1] == 'Да' else 'Да'
        elif col == '#3':
            values[2] = 'Нет' if values[2] == 'Да' else 'Да'

        self.tree.item(item_id, values=values)

    def save_changes(self) -> None:
        for item_id in self.tree.get_children():
            username, blocked, restricted = self.tree.item(item_id, 'values')
            blocked = blocked == 'Да'
            restricted = restricted == 'Да'
            self.master.db.update_user_properties(username, blocked, restricted)

        messagebox.showinfo('Сохранено', 'Изменения успешно сохранены')
        self.refresh()
