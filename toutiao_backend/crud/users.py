from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker,AsyncSession
from sqlalchemy import select, func, text,update
from models.users import User, UserToken
from fastapi import Query, HTTPException
from schemas.users import UserRequest, UserUpdateRequest
from utils.security import get_password_hash,verify_password
import uuid
from datetime import datetime,timedelta
#根据用户名查询用户
async def get_user_data(username:str,db:AsyncSession):
    query = select(User).where(User.username==username)
    data = await db.execute(query)
    return data.scalar_one_or_none()

#新增用户
async def create_user(user_data:UserRequest,db:AsyncSession):
    pwd = get_password_hash(user_data.password)
    user = User(username=user_data.username,password=pwd)
    db.add(user)
    await db.commit()
    await db.refresh(user) #从数据库读回最新的user
    return user
#创建token
async def create_token(db:AsyncSession,user_id:int):
    token = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(days=7)
    #查询该用户是否已有token
    query = select(UserToken).where(UserToken.user_id==user_id)
    result = await db.execute(query)
    token_data = result.scalar_one_or_none()
    if token_data is None:
        token_data = UserToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at,
        )
        db.add(token_data)
    else:
        token_data.token = token
        token_data.expires_at = expires_at
    await db.commit()
    await db.refresh(token_data)
    return token_data.token

#验证
async def authenticate_user(username:str,password:str,db:AsyncSession):
    user = await get_user_data(username,db)
    if not user:
        return None
    if not verify_password(password,user.password):
        return None
    return user

async def get_user_info_by_token(db:AsyncSession,token:str):
    query = select(UserToken).where(UserToken.token==token)
    result = await db.execute(query)
    token_data = result.scalar_one_or_none()
    if not token_data or token_data.expires_at < datetime.now():
        return None
    query2 = select(User).where(User.id==token_data.user_id)
    result2 = await db.execute(query2)
    user = result2.scalar_one_or_none()
    print(1111,user)
    return user

#更新用户信息
async def update_user_info(user_data:UserUpdateRequest,username,db:AsyncSession):
   
    query = update(User).where(User.username==username).values(**user_data.model_dump(
            exclude_unset=True, #确保用户真正输入的才提交
            exclude_none=True  #确保用户真正输入的才提交
    ))
    result = await db.execute(query)
    await db.commit()
    if result.rowcount == 0:
        raise HTTPException(status_code=404,detail="用户不存在")
    user = await get_user_data(username,db)
    return user

#修改密码
async def change_password(user:User,old_password:str,new_password:str,db:AsyncSession):
    flag = verify_password(old_password,user.password)
    if not flag:
        return False
    hash_pwd = get_password_hash(new_password)
    user.password = hash_pwd
    #更新：由sqlalchemy 真正接管User对象，确保可以commit,规避session过期或关闭导致的不能提交数据
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return True