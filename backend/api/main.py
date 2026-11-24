from fastapi import FastAPI,HTTPException
import os, redis, psycopg, chromadb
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
def connection_check():
    status={}
    #redis
    try:
        r=redis.from_url(os.getenv("REDIS_URL"))
        status['redis']="connected" if r.ping() else "failed"
    except Exception as e:
        status['redis']=f"error : {e}"
    #postgre
    try:
        with psycopg.connect(os.getenv("POSTGRES_URL")) as conn:
            with conn.cursor() as c:
                c.execute("SELECT 1 ;")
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
    