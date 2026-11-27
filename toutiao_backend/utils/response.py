from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
def success_response(data=None,message='success'):
    content = {
        "code":200,
        "message":message,
        "data":data
    }
    #把任何的 fastapi 响应对象\pydantic,orm对象转换成 JSON 格式
    return JSONResponse(content=jsonable_encoder(content))