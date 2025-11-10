from user import User
from utils import compute_key, hashed_password, load_encrypted_db, save_encrypted_db

DB_FILE = 'users.enc'
ADMIN_USERNAME = 'ADMIN'


class AuthError(Exception):
    pass


class AddUserError(Exception):
    pass


class UserDatabase:
    def __init__(self, password_phrase: str) -> None:
        self.password = password_phrase
        self.users = self._load_or_create()

    def _load_or_create(self) -> list[User]:
        try:
            users = load_encrypted_db(self.password)
            if not any(u.username == ADMIN_USERNAME and u.is_admin for u in users):
                raise AuthError('Неверная парольная фраза')
            print('[DEBUG] База расшифрована')
            return users
        except FileNotFoundError:
            print('[DEBUG] Создаём новую базу')
            admin = User(
                username=ADMIN_USERNAME,
                password='',
                is_admin=True,
                is_blocked=False,
                password_restriction=True,
            )
            self._save([admin])
            return [admin]
        except Exception:
            print('[DEBUG] Неверный пароль — создаём новую базу')
            admin = User(
                username=ADMIN_USERNAME,
                password='',
                is_admin=True,
                is_blocked=False,
                password_restriction=True,
            )
            self._save([admin])
            return [admin]

    def _save(self, users_list: list[User]) -> None:
        save_encrypted_db(users_list, self.password)

    def validate_login(
        self,
        username: str,
        password: str,
    ) -> User:
        for user in self.users:
            if user.username == username.upper():
                if user.is_blocked:
                    raise AuthError('Пользователь заблокирован')
                key = compute_key(user.username)
                if user.password != hashed_password(password, key):
                    raise AuthError('Неверный пароль')
                return user
        raise AuthError('Пользователь не найден')

    def get_user(self, username: str) -> User | None:
        for user in self.users:
            if user.username == username.upper():
                return user
        return None

    def change_password(
        self,
        username: str,
        new_pass: str,
    ) -> None:
        user = self.get_user(username)
        if not user:
            raise ValueError('Пользователь не найден')
        key = compute_key(user.username)
        user.password = hashed_password(new_pass, key)
        self._save(self.users)

    def add_user(self, username: str) -> None:
        if self.get_user(username):
            raise AddUserError('Пользователь уже существует')
        new_user = User(
            username=username.upper(),
            password='',
            is_admin=False,
            is_blocked=False,
            password_restriction=True,
        )
        self.users.append(new_user)
        self._save(self.users)

    def update_user_properties(
        self,
        username: str,
        is_blocked: bool,
        restricted: bool,
    ) -> None:
        user = self.get_user(username)
        if user:
            user.is_blocked = is_blocked
            user.password_restriction = restricted
            self._save(self.users)

    def list_users(self) -> list[User]:
        return self.users.copy()
