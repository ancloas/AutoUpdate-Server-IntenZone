from pydantic import BaseModel


class CheckUpdateRequest(BaseModel):
    current_version: str


class CheckUpdateResponse(BaseModel):
    update_available: bool
    latest_version: str
    download_url: str
    sha256: str = ""
    signature: str = ""
    release_notes: str = ""
