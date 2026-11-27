from fastapi import APIRouter, Depends,Query,HTTPException
from crud import news, news_cache
from config.db_conf import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
router = APIRouter(prefix="/api/news",tags=["news"])

@router.get("/categories")
async def get_categories(skip:int=0,limit:int=20,db:AsyncSession=Depends(get_db)):
    category = await news_cache.get_categories(db,skip,limit)
    return {
        "code":200,
        "message":"success",
        "data":category
    }

@router.get("/list")
async def get_news_list(page:int=0,
                        page_size:int=Query(10,le = 100,alias="pageSize"),
                        category_id:int = Query(...,alias="categoryId"),
                        db:AsyncSession=Depends(get_db)):
    skip = (page - 1) * page_size
    news_list = await news_cache.get_news_list(db,category_id,skip,page_size)
    total = await news.get_news_count(db,category_id)
    return {
        "code":200,
        "message":"success",
        "data":{
            "list":news_list,
            "total":total,
            "hasMore":(skip + len(news_list)) < total
        }
    }

@router.get("/detail")
async def get_news_detail(news_id:int=Query(...,gt=0,alias="id"),db:AsyncSession=Depends(get_db)):
    result = await news.get_news_detail(db,news_id)
    views = await news.update_news_views(db,news_id)
    if result is None:
        raise HTTPException(status_code=404,detail="当前新闻不存在")
    if views is False:
        raise HTTPException(status_code=404,detail="当前新闻不存在")
    related_news = await news.get_raleted_news(db,news_id,result.category_id,5)
    return {
        "code":200,
        "message":"success",
        "data":{
            "id":result.id,
            "title":result.title,
            "content":result.content,
            "image":result.image,
            "author":result.author,
            "publishTime":result.publish_time,
            "categoryId":result.category_id,
            "views":result.views,
            "relatedNews":related_news,
        }
    }