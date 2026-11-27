from sqlalchemy import Enum, ForeignKey, Index, String, TIMESTAMP, text, UniqueConstraint, Integer
from datetime import datetime
from typing import Optional
from models.users import User
from models.news import News
from pydantic import BaseModel
from sqlalchemy.orm import DeclarativeBase, mapped_column, Mapped
class Base(DeclarativeBase):
    pass
class History(Base):
    __tablename__ = 'history'
    __table_args__ = (
        UniqueConstraint('user_id', 'news_id', name='user_news_unique'), #唯一索引 只能浏览一次
        Index('fk_history_user_idx','user_id'),
        Index('fk_history_news_idx','news_id')
    )
    id: Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True,comment='历史记录id')
    news_id: Mapped[int] = mapped_column(Integer,ForeignKey(News.id),nullable=False,comment='新闻id')
    user_id: Mapped[int] = mapped_column(Integer,ForeignKey(User.id),nullable=False,comment='用户id')
    view_time: Mapped[datetime] = mapped_column(TIMESTAMP,default=datetime.now,comment='浏览时间')

    def __repr__(self) -> str:
        return f"History(id={self.id!r}, news_id={self.news_id!r}, user_id={self.user_id!r}, view_time={self.view_time!r})"