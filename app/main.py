from contextlib import asynccontextmanager
from typing import Literal

import spacy
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict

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


app = FastAPI(title="ResumeMatch AI", version="0.1.0", lifespan=lifespan)


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")
