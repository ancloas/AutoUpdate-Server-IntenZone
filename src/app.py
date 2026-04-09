from fastapi import FastAPI, Depends
from src.models import AddUpdateRequest, AddUpdateResponse, CheckUpdateRequest, CheckUpdateResponse
from typing import List
from src.db import initialize_db, add_update_in_db, get_latest_update
from src.dependency import verify_api_key
from packaging import version
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    initialize_db()
    yield
    # Shutdown (optional cleanup later)


app = FastAPI(lifespan=lifespan)



@app.post("/add_update", response_model=AddUpdateResponse)
async def add_update(
    request: AddUpdateRequest, _ =Depends(verify_api_key) 
):
    add_update_in_db(request.version, request.download_url)
    return AddUpdateResponse(success=True, message="Update added successfully")

@app.post("/check_update", response_model=CheckUpdateResponse,)
async def check_update(request: CheckUpdateRequest):
    
    latest_update = get_latest_update()

    if version.parse(request.current_version) < version.parse(latest_update[0]):
        return CheckUpdateResponse(
        update_available=True,
        latest_version=latest_update[0],
        download_url=latest_update[1]
    )

    return CheckUpdateResponse(
        update_available=False,
        latest_version=latest_update[0],
        download_url=latest_update[1]
    )
   


