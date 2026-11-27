from fastapi import Depends, Header,HTTPException
from config.db_conf import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from crud import users
from starlette import status
async def get_current_user(authorization:str=Header(...,alias="Authorization"),db:AsyncSession=Depends(get_db)):
    '''根据token获取用户信息'''
    token = authorization.split(" ")[1]
    user_info = await users.get_user_info_by_token(db,token)
    
    if not user_info:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="无效的令牌或已过期")
    return user_info