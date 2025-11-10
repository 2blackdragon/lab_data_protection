from user import User


class Session:
    def __init__(self) -> None:
        self.is_logged_in = False
        self.user = None

    def login(self, user: User) -> None:
        self.is_logged_in = True
        self.user = user

    def logout(self) -> None:
        self.is_logged_in = False
        self.user = None
