from fastapi import APIRouter, Depends,Query,HTTPException
from models.users import User
from crud import favorite
from utils.auth import get_current_user
from config.db_conf import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from utils.response import success_response
from schemas.favorite import FavoriteCheckResponse, FavoriteAddRequest, FavoriteListResponse
from starlette import status
router = APIRouter(prefix="/api/favorite",tags=["favorite"])

@router.get('/check')
async def check_favorite(news_id:str=Query(...,alias="newsId"),user:User = Depends(get_current_user) ,db:AsyncSession=Depends(get_db)):
    is_favorite = await favorite.is_check_favorite(news_id,user.id,db)
    return success_response(message="查询成功",data=FavoriteCheckResponse(isFavorite=is_favorite))

#添加收藏 
@router.post('/add')
async def add_favorite(data:FavoriteAddRequest,user:User = Depends(get_current_user) ,db:AsyncSession=Depends(get_db)):
    result = await favorite.add_favorite(data.news_id,user.id,db)
    return success_response(message="收藏成功",data=result)

#取消收藏
@router.delete('/remove')
async def remove_favorite(news_id:int=Query(...,alias='newsId'),user:User = Depends(get_current_user) ,db:AsyncSession=Depends(get_db)):
    res = await favorite.remove_favorite(news_id,user.id,db)
    if not res:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="收藏记录不存在")
    return success_response(message="取消收藏成功")

@router.get('/list')
async def get_favorite_list(page:int=Query(1),
                        page_size:int=Query(10,le = 100,alias="pageSize"),
                        user:User = Depends(get_current_user) ,db:AsyncSession=Depends(get_db)):
    total,rows = await favorite.get_favorite_list(user.id,page,page_size,db)
    favroite_list = [ {
        **news.__dict__,
        "favorite_time":favorite_time.strftime("%Y-%m-%d %H:%M:%S"),
        "favorite_id":favorite_id,
        
    }for news,favorite_time,favorite_id in rows]
    has_more = total > page_size * page
    data = FavoriteListResponse(total=total,hasMore=has_more,list=favroite_list)
    # data = {
    #     "total":total,
    #     "hasMore":has_more,
    #     "list":favroite_list
    # }

    return success_response(message="查询成功",data=data)

#清空收藏列表
@router.delete('/clear')
async def clear_favorite_list(user:User = Depends(get_current_user) ,db:AsyncSession=Depends(get_db)):
    count = await favorite.clear_favorite_list(user.id,db)
    return success_response(message=f"成功清空{count}条收藏记录")