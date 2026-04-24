from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import sys

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from backend.api.api import router as api_router
from backend.core.database import init_db
from backend.core.llm_config import EMBEDDING_MODEL_NAME, GRADE_MODEL_NAME, LLM_BASE_URL, MODEL_NAME

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
FRONTEND_DIR = PROJECT_ROOT / "frontend"

def create_app() -> FastAPI:
    app = FastAPI(title="Cute Cat Bot API")

    print(">>> LOADED APP FILE:", __file__)
    print(">>> PROJECT_ROOT:", PROJECT_ROOT)
    print(">>> FRONTEND_DIR:", FRONTEND_DIR)
    print(">>> INDEX_EXISTS:", (FRONTEND_DIR / "index.html").exists())
    print(">>> LLM_BASE_URL:", LLM_BASE_URL)
    print(">>> MODEL_NAME:", MODEL_NAME)
    print(">>> GRADE_MODEL_NAME:", GRADE_MODEL_NAME)
    print(">>> EMBEDDING_MODEL_NAME:", EMBEDDING_MODEL_NAME)

    @app.on_event("startup")
    async def _startup_init_db():
        init_db()
        print(">>> STARTUP ROUTES BEGIN")
        for r in app.routes:
            print(">>>", getattr(r, "path", None), getattr(r, "methods", None), type(r).__name__)
        print(">>> STARTUP ROUTES END")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router)

    @app.get("/")
    async def root():
        index_path = FRONTEND_DIR / "index.html"
        print(">>> HIT / , index =", index_path)
        return FileResponse(str(index_path))

    if FRONTEND_DIR.exists():
        print(f"Serving frontend from: {FRONTEND_DIR}")
        app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")
    else:
        print(f"WARNING: Frontend directory not found at {FRONTEND_DIR}")

    return app

app = create_app()
