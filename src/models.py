from pydantic import BaseModel

class CheckUpdateRequest(BaseModel):
    current_version: str

class CheckUpdateResponse(BaseModel):
    update_available: bool
    latest_version: str
    download_url: str

class AddUpdateRequest(BaseModel):
    version: str
    download_url: str

class AddUpdateResponse(BaseModel):
    success: bool
    message: str