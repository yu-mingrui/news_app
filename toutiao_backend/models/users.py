from datetime import datetime
from typing import Optional

from sqlalchemy import Enum, ForeignKey, Index, String, TIMESTAMP, text
from sqlalchemy.dialects.mysql import INTEGER
from sqlalchemy.orm import DeclarativeBase,Mapped, mapped_column

class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "user"
    __table_args__ = (
        Index("username_UNIQUE", "username", unique=True),
        Index("phone_UNIQUE", "phone", unique=True),
    )

    id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="用户ID",
    )
    username: Mapped[str] = mapped_column(
        String(50), nullable=False, comment="用户名"
    )
    password: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="密码（加密存储）"
    )
    nickname: Mapped[Optional[str]] = mapped_column(
        String(50), nullable=True, default=None, comment="昵称"
    )
    avatar: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True, default=None, comment="头像URL"
    )
    gender: Mapped[Optional[str]] = mapped_column(
        Enum("male", "female", "unknown", name="user_gender"),
        nullable=True,
        default="unknown",
        server_default=text("'unknown'"),
        comment="性别",
    )
    bio: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True, default=None, comment="个人简介"
    )
    phone: Mapped[Optional[str]] = mapped_column(
        String(20), nullable=True, default=None, comment="手机号"
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        comment="创建时间",
    )
    updated_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
        comment="更新时间",
    )

    def __repr__(self) -> str:
        return f"<User:{self.id}, username={self.username},nickname={self.nickname},phone={self.phone},gender={self.gender},bio={self.bio},avatar={self.avatar},created_at={self.created_at},updated_at={self.updated_at}>"


class UserToken(Base):
    __tablename__ = "user_token"
    __table_args__ = (
        Index("token_UNIQUE", "token", unique=True),
        Index("fk_user_token_user_idx", "user_id"),
    )

    id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        primary_key=True,
        autoincrement=True,
        comment="令牌ID",
    )
    user_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey(
            "user.id",
            name="fk_user_token_user",
            ondelete="CASCADE",
            onupdate="CASCADE",
        ),
        nullable=False,
        comment="用户ID",
    )
    token: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="令牌值"
    )
    expires_at: Mapped[datetime] = mapped_column(
        TIMESTAMP, nullable=False, comment="过期时间"
    )
    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        comment="创建时间",
    )

    def __repr__(self) -> str:
        return f"<UserToken:{self.id}, user_id={self.user_id}>"