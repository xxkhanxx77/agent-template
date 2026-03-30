
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict
from datetime import datetime

router = APIRouter()

class HealthResponse(BaseModel):
    status :str
    timestamp : datetime



@router.get("/",response_model= HealthResponse)
async def health_check():
    return HealthResponse(status="healthy",timestamp=datetime.now())
