
from pydantic import BaseModel, ConfigDict, Field
from schemas.baseModel import NewsItemBase
from datetime import datetime
class FavoriteCheckResponse(BaseModel):
    is_favorite:bool = Field(...,description="是否收藏",alias="isFavorite")
    # model_config = ConfigDict(validate_by_name=True)

class FavoriteAddRequest(BaseModel):
    news_id:int = Field(...,description="新闻id",alias="newsId")

#收藏+新闻模型类
class FavoriteNewsItemResponse(NewsItemBase):
    favorite_id:int = Field(description="收藏id",alias="favoriteId")
    favorite_time:datetime = Field(description="收藏时间",alias="favoriteTime")


class FavoriteListResponse(BaseModel):
   total:int
   list: list[FavoriteNewsItemResponse]
   has_more:bool=Field(description="是否有更多",alias="hasMore")
   model_config = ConfigDict(from_attributes=True,validate_by_name=True)