# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.verification import router as verification_router
from src.api.gamification import router as gamification_router
from src.api.objectives import router as objectives_router
from src.api.users import router as users_router

app = FastAPI(title="JiLock Backend Engine", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(verification_router)
app.include_router(gamification_router)
app.include_router(objectives_router)
app.include_router(users_router)

@app.get("/")
async def root():
    return {"status": "online", "service": "JiLock API Engine"}


# main.py
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)