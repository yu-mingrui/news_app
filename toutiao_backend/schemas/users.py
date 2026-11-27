from pydantic import BaseModel,Field, ConfigDict
from typing import Optional

from sqlalchemy import Enum, ForeignKey, Index, String, TIMESTAMP, text
from sqlalchemy.dialects.mysql import INTEGER
class UserRequest(BaseModel):
    username: str
    password: str

class UserBaseInfo(BaseModel):
    '''用户信息基础数据模型'''
    avatar: Optional[str] = Field(None,max_length=50, description="头像URL")
    gender:Optional[str] = Field(None,max_length=10,description="性别")  
    bio: Optional[str] = Field(None,max_length=500,description="个人简介")
    phone: Optional[str] = Field(None,max_length=20,description="手机号")

class UserInfoResponse(UserBaseInfo):
    '''用户信息响应模型'''
    id: int
    username: str
    model_config = ConfigDict(
        from_attributes=True # 允许从orm_model中获取字段值
    )

class UserAuthResponse(BaseModel):
    '''用户认证响应模型'''
    token: str
    user_info: UserInfoResponse = Field(...,alias="userInfo")
    #模型类配置
    model_config = ConfigDict(
        # populate_by_name=True,# 允许使用字段别名 
        validate_by_name = True, #推荐这种
        from_attributes=True # 允许从orm_model中获取字段值
    )

class UserUpdateRequest(BaseModel):
    '''更新用户信息请求模型'''
    avatar: Optional[str] = None
    gender: Optional[str] = None
    bio: Optional[str] = None
    phone: Optional[str] = None
    nickname: Optional[str] = None

class changePasswordUpdateRequest(BaseModel):
    '''修改密码请求模型'''
    old_password: str = Field(...,description="旧密码",alias="oldPassword")
    new_password: str = Field(...,minlength=6,description="新密码",alias="newPassword")