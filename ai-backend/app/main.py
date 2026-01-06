from fastapi import FastAPI
from app.router import router
from app.config import settings

app = FastAPI(
    title="Central AI Backend",
    description="Production-ready AI Engine using Ollama",
    version="1.0.0"
)

app.include_router(router)

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "Central AI Backend"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
