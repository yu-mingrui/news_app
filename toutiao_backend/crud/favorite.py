
from models.favorite import Favorite
from models.news import News
from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker,AsyncSession
from sqlalchemy import select, func, text,update, delete
from fastapi import Query

async def is_check_favorite(news_id:int,user_id:int ,db:AsyncSession):
    query = select(Favorite).where(Favorite.news_id==news_id,Favorite.user_id==user_id)
    result = await db.execute(query)
    return result.scalar_one_or_none() is not None

async def add_favorite(news_id:int,user_id:int ,db:AsyncSession):
    favorite = Favorite(news_id=news_id,user_id=user_id)
    db.add(favorite)
    await db.commit()
    await db.refresh(favorite)
    return favorite

async def remove_favorite(news_id:int,user_id:int ,db:AsyncSession):
    query = delete(Favorite).where(Favorite.news_id==news_id,Favorite.user_id==user_id)
    result = await db.execute(query)
    await db.commit()
    return result.rowcount>0

# 获取收藏列表
async def get_favorite_list(user_id:int,
                        page:int,
                        page_size:int,
                        db:AsyncSession=None):
    query = select(func.count()).where(Favorite.user_id==user_id)
    res = await db.execute(query)
    total = res.scalar_one()
    #联表查询 收藏列表 join() +收藏时间+排序+分页
    #select(查询主体模型).join(联合查询的模型类，联合查询条件).where(条件).order_by(排序条件).offset(分页起始位置).limit(分页长度)
    offset = (page-1)*page_size
    stmt = (select(News, Favorite.created_at.label("favorite_time"),Favorite.id.label('favorite_id'))
                  .join(Favorite,Favorite.news_id==News.id)
                  .where(Favorite.user_id==user_id)
                  .order_by(Favorite.created_at.desc())
                  .offset(offset).limit(page_size))
    results = await db.execute(stmt)
    list = results.all()
    return total,list

#清空收藏列表
async def clear_favorite_list(user_id:int,db:AsyncSession):
    query = delete(Favorite).where(Favorite.user_id==user_id)
    result = await db.execute(query)
    await db.commit()
    return result.rowcount or 0

