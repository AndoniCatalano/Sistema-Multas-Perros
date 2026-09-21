from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from auth import crearToken

router = APIRouter()

@router.post("/login")
def login(username:str, password:str):
    rol = "ADMIN"
    token = crearToken(username,rol)