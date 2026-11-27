from pydantic import BaseModel, ConfigDict, Field
from schemas.baseModel import NewsItemBase

class HistoryAddRequest(BaseModel):
    news_id:int = Field(...,description="新闻id",alias="newsId")
    model_config = ConfigDict(
        from_attributes=True, # 允许从orm_model中获取字段值
        validate_by_name=True # 允许通过字段名进行验证
    )
class HistoryNewsItemResponse(NewsItemBase):
    history_id:int = Field(...,description="浏览记录ID",alias="historyId")
    view_time:str = Field(description="浏览时间",alias="viewTime")

class HistoryListResponse(BaseModel):
    total:int
    has_more:bool = Field(description="是否有更多",alias="hasMore")
    list: list[HistoryNewsItemResponse]
    model_config = ConfigDict(
        from_attributes=True, # 允许从orm_model中获取字段值
        validate_by_name=True # 允许通过字段名进行验证
    )