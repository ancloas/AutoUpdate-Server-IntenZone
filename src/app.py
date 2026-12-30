import json
import logging
import re
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from packaging import version

from src.models import CheckUpdateRequest, CheckUpdateResponse

logger = logging.getLogger("autoupdate")

MANIFEST_PATH = Path(__file__).resolve().parents[1] / "update_manifest.json"
_SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")
_VERSION_TOKEN_RE = re.compile(r"[0-9]+|[A-Za-z]+")

_manifest_cache: tuple[int, dict] | None = None


def _client_version_key(raw: str) -> tuple[tuple[int, int | str], ...]:
    """Match Focus-App's version comparison key to avoid update mismatches."""
    tokens = _VERSION_TOKEN_RE.findall(raw.strip())
    return tuple(
        (0, int(tok)) if tok.isdigit() else (1, tok.lower())
        for tok in tokens
    )


def load_manifest() -> dict:
    global _manifest_cache
    try:
        mtime_ns = MANIFEST_PATH.stat().st_mtime_ns
    except Exception as exc:
        logger.error("Could not stat update manifest: %s", exc)
        raise HTTPException(status_code=503, detail="Update manifest unavailable")

    if _manifest_cache is not None and _manifest_cache[0] == mtime_ns:
        return _manifest_cache[1]

    try:
        data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except Exception as exc:
        logger.error("Could not read update manifest: %s", exc)
        raise HTTPException(status_code=503, detail="Update manifest unavailable")
    if not isinstance(data, dict):
        raise HTTPException(status_code=503, detail="Update manifest invalid")
    for key in ("latest_version", "download_url", "sha256", "signature"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise HTTPException(status_code=503, detail="Update manifest invalid")
    sha256 = data["sha256"].strip().lower()
    if not _SHA256_RE.match(sha256):
        raise HTTPException(status_code=503, detail="Update manifest invalid")
    release_notes = data.get("release_notes", "")
    if release_notes is None:
        release_notes = ""
    if not isinstance(release_notes, str):
        raise HTTPException(status_code=503, detail="Update manifest invalid")

    manifest = {
        "latest_version": data["latest_version"].strip(),
        "download_url": data["download_url"].strip(),
        "sha256": sha256,
        "signature": data["signature"].strip(),
        "release_notes": release_notes,
    }
    _manifest_cache = (mtime_ns, manifest)
    return manifest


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


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/check_update", response_model=CheckUpdateResponse)
async def check_update(request: CheckUpdateRequest):
    manifest = load_manifest()
    latest = manifest["latest_version"]
    current = request.current_version.strip()
    try:
        pep_current = version.parse(current)
        pep_latest = version.parse(latest)
    except version.InvalidVersion:
        logger.error(
            "Invalid version in update check: current=%r latest=%r",
            current[:64], latest,
        )
        raise HTTPException(status_code=400, detail="Invalid version")

    available = pep_current < pep_latest and (
        _client_version_key(current) < _client_version_key(latest)
    )

    return CheckUpdateResponse(
        update_available=bool(available),
        latest_version=latest,
        download_url=manifest["download_url"],
        sha256=manifest["sha256"],
        signature=manifest["signature"],
        release_notes=manifest["release_notes"],
    )
