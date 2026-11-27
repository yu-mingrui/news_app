import os

from fastapi import Request
from redis.asyncio import Redis
import json
from typing import Any
# REDIS_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")


# def create_redis_client() -> Redis:
#     return Redis.from_url(REDIS_URL, decode_responses=True)


# async def get_redis(request: Request) -> Redis:
#     return request.app.state.redis

REDIS_HOST="localhost"
REDIS_PORT=6379
REDIS_DB=0
redis_client = Redis(host=REDIS_HOST, #redis 服务器主机地址
                           port=REDIS_PORT, #redis 端口号
                           db=REDIS_DB, #redis 数据库编号0-15
                           decode_responses=True #是否将字节数据编码为字符串
                           )

#设置和读取缓存

#读取普通缓存
async def get_cache(key):
    try:
       return await redis_client.get(key)
    except Exception as e:
        print(f"缓存读取失败：{e}")
        return None

#读取列表或对象
async def get_json_cache(key):
    try:
        data = await redis_client.get(key)
        if data: 
            return json.loads(data)
        return None
    except Exception as e:
        print(f"缓存读取失败：{e}")
        return None
#设置缓存
async def set_cache(key:str, value:Any, expire=3600):
    try:
        if isinstance(value, (dict,list)) :
            value = json.dumps(value,ensure_ascii=False) #中文正常保存
        await redis_client.setex(key, expire,value)
        return True
    except Exception as e:
        print(f"缓存写入失败：{e}")
        return False 