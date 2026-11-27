from typing import Any,List,Dict
from config.redis_conf import get_cache, set_cache,get_json_cache

CATEGORY_KEY="news:categories"
NEWS_list_PREFIX="news:list:"
# 获取所有分类
async def get_cahced_category():
    return await get_json_cache(CATEGORY_KEY)

#设置所有分类 分类、配置7200，详情1800，验证码120 数据越稳定，缓存时间越长
async def set_cahced_category(data:List[Dict[str,Any]],expire:int=7200):
    return await set_cache(CATEGORY_KEY,data,expire)

#设置新闻列表
async def set_cahced_news_list(category_id:int,page:int,size:int,news_list:List[Dict[str,Any]],expire:int=1800):
    category_part = category_id if category_id is not None else "all"
    key = f"{NEWS_list_PREFIX}:{category_part}:{page}:{size}"

    return await set_cache(key,news_list,expire)

#获取新闻列表
async def get_cahced_news_list(category_id:int,page:int,size:int):
    category_part = category_id if category_id is not None else "all"
    key = f"{NEWS_list_PREFIX}:{category_part}:{page}:{size}"
    return await get_json_cache(key)