
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.v1.measurements import router as measurements_router
from api.v1.devices import router as devices_router
from api.auth import get_current_user, init_auth
from api.cors import allowed_origins
from infrastructure.database.init import init_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_auth()
    print("APP: starting database initialization", flush=True)

    init_database()

    print("APP: database initialization completed", flush=True)
    yield


app = FastAPI(
    title="data-platform-service",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins(),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Każdy endpoint API wymaga ważnego tokenu Firebase
auth_required = [Depends(get_current_user)]
app.include_router(measurements_router, dependencies=auth_required)
app.include_router(devices_router, dependencies=auth_required)

# uvicorn app:app --reload --port 8000

@app.get("/health")
async def health():
    return {"status": "ok"}
