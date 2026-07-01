"""Settings router — AI provider configuration, editable at runtime."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, schemas
from app.config import Settings, get_settings
from app.database import get_db

router = APIRouter(prefix="/settings", tags=["settings"])

# Keys persisted in the DB that override env defaults.
PERSISTED_KEYS = [
    "ai_provider", "ai_api_key", "ai_base_url", "ai_model",
    "ollama_base_url", "ollama_model",
]


def _load_settings(db: Session, env: Settings) -> schemas.AISettingsOut:
    def _get(key: str, default: str) -> str:
        return models.Setting.get(db, key, default)

    provider = _get("ai_provider", env.ai_provider)
    api_key = _get("ai_api_key", env.ai_api_key)
    return schemas.AISettingsOut(
        ai_provider=provider,
        ai_api_key=api_key,
        ai_base_url=_get("ai_base_url", env.ai_base_url),
        ai_model=_get("ai_model", env.ai_model),
        ollama_base_url=_get("ollama_base_url", env.ollama_base_url),
        ollama_model=_get("ollama_model", env.ollama_model),
        has_ai=provider not in ("none", ""),
        api_key_set=bool(api_key),
    )


def build_settings(db: Session) -> Settings:
    """Build a Settings object merging env defaults with DB overrides."""
    env = get_settings()
    overrides = {k: models.Setting.get(db, k, "") for k in PERSISTED_KEYS}
    merged = Settings()
    for k in PERSISTED_KEYS:
        if overrides[k]:
            setattr(merged, k, overrides[k])
    return merged


@router.get("/ai", response_model=schemas.AISettingsOut)
def get_ai_settings(db: Session = Depends(get_db)):
    return _load_settings(db, get_settings())


@router.put("/ai", response_model=schemas.AISettingsOut)
def update_ai_settings(payload: schemas.AISettings, db: Session = Depends(get_db)):
    # Don't overwrite an existing key with an empty string from the UI.
    data = payload.model_dump()
    for key, value in data.items():
        if key == "ai_api_key" and value == "":
            continue  # keep existing key unless explicitly cleared
        models.Setting.set(db, key, value)
    db.commit()
    return _load_settings(db, get_settings())


@router.delete("/ai/key", response_model=schemas.AISettingsOut)
def clear_api_key(db: Session = Depends(get_db)):
    models.Setting.set(db, "ai_api_key", "")
    db.commit()
    return _load_settings(db, get_settings())