from fastapi import APIRouter, Depends,Query,HTTPException, Path
from models.users import User
from crud import history
from utils.auth import get_current_user
from config.db_conf import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from utils.response import success_response
from schemas.history import HistoryAddRequest,HistoryListResponse
from starlette import status
router = APIRouter(prefix="/api/history",tags=["history"])

#添加浏览记录
@router.post('/add')
async def add_history(data:HistoryAddRequest,user:User = Depends(get_current_user) ,db:AsyncSession=Depends(get_db)):
    res = await history.add_history(data.news_id,user.id,db)
    return success_response(message="添加成功")

#浏览记录列表
@router.get('/list')
async def get_history_list(page:int=Query(1),
                        page_size:int=Query(10,le = 100,alias="pageSize"),
                        user:User = Depends(get_current_user) ,db:AsyncSession=Depends(get_db)):
    rows,total = await history.get_history_list(page,page_size,user.id,db)
    history_list = [ {
        **news.__dict__,
        "view_time":view_time.strftime("%Y-%m-%d %H:%M:%S"),
        "history_id":history_id
    }for news,view_time,history_id in rows]
    has_more = total > page_size * page
    data = HistoryListResponse(total=total,hasMore=has_more,list=history_list)
    return success_response(message="获取成功",data=data)

#删除浏览记录
@router.delete("/delete/{news_id}")
async def delete_history(news_id: int,
                         user: User = Depends(get_current_user),
                         db: AsyncSession = Depends(get_db)):
    """
    删除历史记录
    """
    result = await history.delete_history(db, user.id, news_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="历史记录不存在")
    return success_response(message="删除成功")

#清空浏览记录
@router.delete('/clear')
async def clear_history(user:User = Depends(get_current_user) ,db:AsyncSession=Depends(get_db)):
    """
    清空浏览记录
    """
    result = await history.clear_history(db,user.id)
    return success_response(message=f"你清空了{result}条浏览记录")