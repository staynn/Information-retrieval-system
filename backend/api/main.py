from fastapi import FastAPI,Response

app = FastAPI(title="Information retrieval API")
@app.get("/healthz")
def health_check(response: Response):
    try:
        return {"status": "healthy"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}