
from contextlib import asynccontextmanager

from fastapi import FastAPI,Path,Query,HTTPException,Depends
from routers import news,users,favorite,history
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel,Field


from utils.exception_handler import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    pass


app = FastAPI()
#全局异常处理
register_exception_handlers(app)
#跨域
origins = [
    "http://localhost:8100",
    "",
    "",
    "",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/")
def read_root():
    return {"message": "Hello FastAPI"}
#路由
app.include_router(news.router)
app.include_router(users.router)
app.include_router(favorite.router)
app.include_router(history.router)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8100, reload=True)