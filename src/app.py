import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from packaging import version

from src.models import CheckUpdateRequest, CheckUpdateResponse

logger = logging.getLogger("autoupdate")

MANIFEST_PATH = Path(__file__).resolve().parents[1] / "update_manifest.json"


def load_manifest() -> dict:
    try:
        data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except Exception as exc:
        logger.error("Could not read update manifest: %s", exc)
        raise HTTPException(status_code=503, detail="Update manifest unavailable")
    if not isinstance(data, dict):
        raise HTTPException(status_code=503, detail="Update manifest invalid")
    for key in ("latest_version", "download_url"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise HTTPException(status_code=503, detail="Update manifest invalid")
    return {
        "latest_version": data["latest_version"].strip(),
        "download_url": data["download_url"].strip(),
        "sha256": str(data.get("sha256") or "").strip(),
        "signature": str(data.get("signature") or "").strip(),
        "release_notes": str(data.get("release_notes") or ""),
    }


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Validate at startup (fail loudly in logs, but keep the service up so a
    # bad deploy can be fixed by replacing the manifest).
    try:
        load_manifest()
    except HTTPException as exc:
        logger.error("Startup manifest check failed: %s", exc.detail)
    yield


app = FastAPI(lifespan=lifespan)


@app.post("/check_update", response_model=CheckUpdateResponse)
async def check_update(request: CheckUpdateRequest):
    manifest = load_manifest()
    latest = manifest["latest_version"]
    try:
        available = version.parse(request.current_version) < version.parse(latest)
    except version.InvalidVersion:
        logger.error(
            "Invalid version in update check: current=%r latest=%r",
            request.current_version, latest,
        )
        raise HTTPException(status_code=400, detail="Invalid version")

    return CheckUpdateResponse(
        update_available=bool(available),
        latest_version=latest,
        download_url=manifest["download_url"],
        sha256=manifest["sha256"],
        signature=manifest["signature"],
        release_notes=manifest["release_notes"],
    )
