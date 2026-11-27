from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker,AsyncSession
from sqlalchemy import select, func, text,update
from models.news import Category,News
from fastapi import Query
async def get_categories(db:AsyncSession,skip:int=0,limit:int=20):
   """
   获取新闻分类
   """
   stmt = select(Category).offset(skip).limit(limit)
   results = await db.execute(stmt)
   return results.scalars().all()
async def get_news_list(db:AsyncSession,
                        category_id:int,
                        skip:int=0,
                        limit:int=20,
                        ):
   """
   获取指定id的新闻列表
   """
   stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
   results = await db.execute(stmt)
   return results.scalars().all()

async def get_news_count(db:AsyncSession,category_id:int):
   """
   获取指定分类id的新闻数量
   """
   stmt = select(func.count(News.id)).where(News.category_id == category_id)
   results = await db.execute(stmt)
   return results.scalar_one() #只能有一个结果，否则报错

async def get_news_detail(db:AsyncSession,news_id:int):
   """
   获取新闻详情及相关新闻，并增加浏览量
   """
   result = await db.execute(select(News).where(News.id == news_id))
   news_item = result.scalar_one_or_none() #查不到返回None
   return news_item

async def update_news_views(db:AsyncSession,news_id:int):
   """
   增加新闻浏览量
   """
   stmt = update(News).where(News.id == news_id).values(views=News.views+1)
   result = await db.execute(stmt)
   await db.commit()
   #检查数据库是否真的命中了数据-》命中返回true，否则是否返回false
   return result.rowcount > 0

async def get_raleted_news(db:AsyncSession,news_id:int,category_id:int,limit:int=5):
   """
   获取相关新闻
   """
   stmt = select(News).where(
      News.category_id == category_id,
      News.id != news_id
      ).order_by(
         News.publish_time.desc(),
         News.views.desc() #默认是升序，desc降序 根据发布时间和浏览量排序
      ).limit(limit)
   results = await db.execute(stmt)
   news =  results.scalars().all()
   #使用列表推导式
   return [{
      "id":item.id,
      "title":item.title,
      "image":item.image,
      "description":item.description,
      "publish_time":item.publish_time,
      "views":item.views,
      "author":item.author
   } for item in news ]