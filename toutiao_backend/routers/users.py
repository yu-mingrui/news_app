from fastapi import APIRouter, Depends,Query,HTTPException
from crud import news,users
from config.db_conf import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from schemas.users import UserRequest,changePasswordUpdateRequest
from starlette import status
from utils.response import success_response
from utils.auth import get_current_user
from schemas.users import UserAuthResponse,UserInfoResponse, UserUpdateRequest
from models.users import User
router = APIRouter(prefix="/api/user",tags=["user"])

@router.post("/register")
async def register(user_data:UserRequest,db:AsyncSession=Depends(get_db)):
    exist_user = await users.get_user_data(username=user_data.username,db=db)
    if exist_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="用户已存在")
    user = await users.create_user(user_data=user_data,db=db)
    token = await users.create_token(db=db,user_id=user.id)
    # return{
    #     "code":200,
    #     "message":"success",
    #     "data":{
    #         "token":token,
    #         "userInfo":{
    #             "id":user.id,
    #             "username":user.username,
    #             "bio":user.bio,
    #             "avatar":user.avatar,
    #         }
    #     }
    # }
    reponse_data = UserAuthResponse(token=token,user_info=UserInfoResponse.model_validate(user))
    return success_response(message="注册成功",data=reponse_data)

@router.post("/login")
async def login(user_data:UserRequest,db:AsyncSession=Depends(get_db)):
    user = await users.authenticate_user(user_data.username,user_data.password,db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="用户名或密码错误")
    token = await users.create_token(db=db,user_id=user.id)
    response_data = UserAuthResponse(token=token,user_info=UserInfoResponse.model_validate(user))
    return success_response(message="登录成功",data=response_data)
#查token->封装crud->功能整合成一个工具函数-》路由导入使用依赖注入
@router.get("/info")
async def get_user_info(user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    
    return success_response(message="获取信息成功",data=UserInfoResponse.model_validate(user))

#修改用户信息
@router.put("/update")
async def update_user_info(user_data:UserUpdateRequest,user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
     #验证token,查询用户信息-》修改用户信息-》返回用户信息
    user =  await users.update_user_info(user_data=user_data,username=user.username,db=db)
    return success_response(message="修改成功",data=UserInfoResponse.model_validate(user))

#修改密码,验证token,查询用户-》加密密码-》修改用户密码-》返回成功
@router.put("/password")
async def update_password(user_data:changePasswordUpdateRequest,user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    flag = await users.change_password(user=user,old_password=user_data.old_password,new_password=user_data.new_password,db=db)
    if not flag:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="密码错误")
    return success_response(message="修改密码成功")

