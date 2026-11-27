from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker,AsyncSession
from sqlalchemy import select, func, text,update
from models.news import Category,News
from fastapi import Query
from cache.news_cache import get_cahced_category,set_cahced_category, get_cahced_news_list,set_cahced_news_list
from fastapi.encoders import jsonable_encoder
from schemas.baseModel import NewsItemBase
async def get_categories(db:AsyncSession,skip:int=0,limit:int=20):
   """
   获取新闻分类
   """
   #先从缓存中读取数据
   cache_categories = await get_cahced_category()
   if cache_categories: #如果缓存中有数据，则直接返回
      return cache_categories
   #从数据库中获取数据
   stmt = select(Category).offset(skip).limit(limit)
   results = await db.execute(stmt)
   categories = results.scalars().all() #orm对象
   
   #设置缓存
   if categories:
      categories = jsonable_encoder(categories)
      
      await set_cahced_category(categories)
   #返回数据
   return categories
async def get_news_list(db:AsyncSession,
                        category_id:int,
                        skip:int=0,
                        limit:int=20,
                        ):
   """
   获取指定id的新闻列表
   """
   #先从缓存中读取数据
   page = skip // limit + 1
   cache_news_list = await get_cahced_news_list(category_id,page,limit)
   if cache_news_list: #如果缓存中有数据，则直接返回
      # return cache_news_list 这是json数据，要的是orm对象,需要转换为orm对象
      return [News(**item)for item in cache_news_list]

   
   stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
   results = await db.execute(stmt)
   news_list = results.scalars().all()
   #设置缓存
   if news_list:
      #先把orm对象pydantic再转换为json数据
      #by_alias 为false 表示使用字段名，而不是别名 保持python风格，因为redis的数据是给后端用的
      news_data= [NewsItemBase.model_validate(item).model_dump(mode="json",by_alias=False) for item in news_list]
      await set_cahced_news_list(category_id,page,limit,news_data)
   return news_list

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