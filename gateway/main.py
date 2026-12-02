from fastapi import FastAPI, Request
from fastapi.responses import Response
import httpx
import redis

app = FastAPI()

# Инициализация Redis-клиента
redis_client = redis.Redis(host='redis', port=6379, db=0)

BACKEND = "http://web:5000"  # имя сервиса в docker-compose

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH"])
async def proxy(path: str, request: Request):
    url = f"{BACKEND}/{path}"
    body = await request.body()
    async with httpx.AsyncClient() as client:
        resp = await client.request(
            method=request.method,
            url=url,
            content=body,
            headers=dict(request.headers),
            params=request.query_params
        )
    return Response(
        content=resp.content,
        status_code=resp.status_code,
        headers=dict(resp.headers)
    )

# Пример использования Redis в вашем приложении
@app.get("/redis-test")
async def redis_test():
    try:
        # Проверка подключения к Redis
        redis_client.ping()
        return {"status": "Redis is connected"}
    except Exception as e:
        return {"status": "Redis is not connected", "error": str(e)}