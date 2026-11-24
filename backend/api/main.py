import asyncpg
from fastapi import FastAPI,HTTPException
import os, redis, asyncpg, chromadb
from dotenv import load_dotenv
load_dotenv(".env")
app = FastAPI(title="Information retrieval API")
@app.get("/healthz")
def health_check():
    try:
        return {"status": "healthy"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}
@app.get("/readyz")
async def connection_check():
    status={}
    #redis
    try:
        r=redis.from_url(os.getenv("REDIS_URL"))
        status['redis']="connected" if r.ping() else "failed"
    except Exception as e:
        status['redis']=f"error : {e}"
    #postgre
    try:
        conn = await asyncpg.connect(os.getenv("POSTGRES_URL"))
        try:
            await conn.execute("SELECT 1;")
        finally:
            await conn.close()
        status['postgres']="connected"
    except Exception as e :
        status["postgres"]=f"error : {e}"
    #chroma
    try:
        client=chromadb.HttpClient(
            host=os.getenv("CHROMA_HOST"),
            port=int(os.getenv("CHROMA_PORT"))
        )
        client.heartbeat()
        status['chroma']="connected"
    except Exception as e :
        status['chroma']=f"error : {e}"
    if any("error" in v for v in status.values()):
        raise HTTPException(status_code=503, detail=status)

    return {"status": "all connected", "services": status}
    