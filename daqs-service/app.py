
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.auth import require_bearer_token
from api.cors import allowed_origins
from api.v1.daqs import router

app = FastAPI(
    title="daqs-service",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins(),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Każdy endpoint wymaga nagłówka Authorization: Bearer (patrz api/auth.py)
app.include_router(router, dependencies=[Depends(require_bearer_token)])


# Bez autoryzacji: aplikacja desktopowa sprawdza tym, czy serwis już wystartował
@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001, env_file=".env")

# uvicorn app:app --reload --port 8001 --env-file .env