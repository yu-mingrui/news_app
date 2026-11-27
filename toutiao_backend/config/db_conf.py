from fastapi import FastAPI,Path,Query,HTTPException,Depends
from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker,AsyncSession
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column
#创建异步数据库连接引擎
ASYNC_DBBASE_URL="mysql+aiomysql://root:123456@127.0.0.1:3308/news_app?charset=utf8mb4"
async_engine= create_async_engine(
    ASYNC_DBBASE_URL,
    echo=True,#输出SQL日志
    pool_size=10,#设置连接池活跃的连接数
    max_overflow=20,#允许的额外连接数
)

#创建异步会话工厂
async_session_local = async_sessionmaker(
        bind = async_engine, #绑定数据库连接
        class_=AsyncSession, #指定会话类
        expire_on_commit=False#提交后会话不过期，不会重新查询数据库
        )
#依赖项，用于获取数据库会话
async def get_db():
    async with async_session_local() as session:
        try: 
            yield session #返回数据库会放给路由处理函数
            await session.commit() #提交事务
        except Exception as e:
            print(e)
            #回滚事务
            await session.rollback() 
            raise
        finally:
            await session.close()
