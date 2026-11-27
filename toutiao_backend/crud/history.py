from models.favorite import Favorite
from models.history import History
from models.news import News
from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker,AsyncSession
from sqlalchemy import select, func, text,update, delete
from fastapi import Query
from datetime import datetime

async def add_history(news_id:int,user_id:int ,db:AsyncSession):
    """
        添加历史记录，如果已存在则更新浏览时间
    """
    query = select(History).where(History.user_id == user_id, History.news_id == news_id)
    result = await db.execute(query)
    existing_history = result.scalar_one_or_none()
    if existing_history:
        existing_history.view_time = datetime.now()
        await db.commit()
        await db.refresh(existing_history)
        return existing_history
    else:
        history = History(user_id=user_id, news_id=news_id)
        db.add(history)
        await db.commit()
        await db.refresh(history)
        return history
# 获取历史列表
async def get_history_list(page:int,
                        page_size:int,
                        user_id:int,
                        db:AsyncSession):
    offset = (page - 1) * page_size
    count_query = select(func.count(History.id)).where(History.user_id == user_id)
    count_result = await db.execute(count_query)
    total = count_result.scalar_one()

    query = (select(News, History.view_time.label("view_time"), History.id.label("history_id"))
                .join(History, History.news_id == News.id)
                .where(History.user_id == user_id)
                .order_by(History.view_time.desc())
                .offset(offset).limit(page_size))

    result = await db.execute(query)
    rows = result.all()
    return rows, total
# 删除历史
async def delete_history(db:AsyncSession,user_id:int,news_id:int ):
   """
    删除单条历史记录
    """
   query = delete(History).where(History.user_id == user_id, History.news_id == news_id)
   result = await db.execute(query)
   await db.commit()

   return result.rowcount > 0

async def clear_history(db:AsyncSession,user_id:int):
   """
    清空历史记录
    """
   query = delete(History).where(History.user_id == user_id)
   result = await db.execute(query)
   await db.commit()

   return result.rowcount 