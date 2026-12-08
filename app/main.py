from contextlib import asynccontextmanager
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from typing import Literal

import spacy
from fastapi import FastAPI, Request, Response
from pydantic import BaseModel, ConfigDict

from app.analyze_route import router as analyze_router
from app.config import MODEL_CACHE, SEMANTIC_MODEL_ID, get_mode
from app.services.skill_extractor import SkillExtractor


@asynccontextmanager
async def lifespan(app: FastAPI):
    mode = get_mode()
    nlp = spacy.load("en_core_web_sm")
    extractor = SkillExtractor(nlp)
    semantic_model = None

    if mode == "full":
        from sentence_transformers import SentenceTransformer

        semantic_model = SentenceTransformer(
            SEMANTIC_MODEL_ID,
            device="cpu",
            cache_folder=str(MODEL_CACHE),
            local_files_only=True,
        )

    app.state.mode = mode
    app.state.skill_extractor = extractor
    app.state.semantic_model = semantic_model

    try:
        yield
    finally:
        del app.state.semantic_model
        del app.state.skill_extractor
        del app.state.mode


class HealthResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: Literal["ok"]


class ReadyResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: Literal["full", "lightweight"]
    ready: bool
    skills_loaded: bool
    semantic_loaded: bool


app = FastAPI(title="ResumeMatch AI", version="0.1.0", lifespan=lifespan)


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get("/api/ready", response_model=ReadyResponse, responses={503: {"model": ReadyResponse}})
def readiness(request: Request, response: Response) -> ReadyResponse:
    state = request.app.state
    mode = getattr(state, "mode", None) or get_mode()
    skills_loaded = getattr(state, "skill_extractor", None) is not None
    semantic_loaded = getattr(state, "semantic_model", None) is not None
    ready = skills_loaded and (mode == "lightweight" or semantic_loaded)

    if not ready:
        response.status_code = 503

    return ReadyResponse(
        mode=mode,
        ready=ready,
        skills_loaded=skills_loaded,
        semantic_loaded=semantic_loaded,
    )


app.include_router(analyze_router)


STATIC_DIR = Path(__file__).resolve().parents[1] / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def homepage():
    return FileResponse(STATIC_DIR / "index.html")
