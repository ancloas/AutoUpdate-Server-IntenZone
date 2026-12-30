from pydantic import BaseModel, Field


class CheckUpdateRequest(BaseModel):
    current_version: str = Field(..., min_length=1, max_length=64)


class CheckUpdateResponse(BaseModel):
    update_available: bool
    latest_version: str
    download_url: str
    sha256: str = ""
    signature: str = ""
    release_notes: str = ""
