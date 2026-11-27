from pydantic import BaseModel,Field, ConfigDict, field_serializer
from typing import Optional
from datetime import datetime
class NewsItemBase(BaseModel):
    id:int
    title:str
    description:Optional[str]=None
    image:Optional[str]=None
    author:Optional[str]=None
    category_id:int = Field(...,alias="categoryId")
    views:int
    content:str
    publish_time:Optional[datetime] = Field(None,alias="publishTime")
    model_config = ConfigDict(
        from_attributes=True, # 允许从orm_model中获取字段值
        validate_by_name=True # 允许通过字段名进行验证
    )

    @field_serializer("publish_time")
    def serialize_publish_time(self, value: Optional[datetime]) -> Optional[str]:
        if value is None:
            return None
        return value.strftime("%Y-%m-%d %H:%M:%S")