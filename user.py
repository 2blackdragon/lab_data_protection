from sqlalchemy import Boolean, Column, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password = Column(String, default='')
    is_admin = Column(Boolean, default=False)
    is_blocked = Column(Boolean, default=False)
    password_restriction = Column(Boolean, default=False)

    def __repr__(self) -> str:
        return f'<User(username={self.username}, admin={self.is_admin})>'
