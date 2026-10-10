from fastapi import APIRouter, Depends, HTTPException, status
import Servicios.usuariosServicio as servicio
from auth import crearToken, getUsuario, requiereRoles
from pydantic import BaseModel


router = APIRouter()

class loginRequest(BaseModel):
    username: str
    password: str

class crearUsuarioRequest(BaseModel):
    username: str
    password: str

class cambiarPasswordRequest(BaseModel):
    passwordActual: str
    nuevaPassword: str

@router.post("/login")
def login(request: loginRequest):
    usuario = servicio.autenticar(request.username, request.password)

    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales invalidas"
        )

    token = crearToken(usuario.username, usuario.rol)

    return{
        "token": token,
        "usuario": {
            "username": usuario.username,
            "rol": usuario.rol
        }
    }

@router.post("/usuarios")
def crearUsuario(
    request: crearUsuarioRequest,
    administrador=Depends(requiereRoles("ADMIN"))
):
    usuarioExistente = servicio.buscarUsuarioUsername(request.username)
    if usuarioExistente is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El usuario ya existe"
        )

    return servicio.crearUsuario(request.username, request.password)

@router.get("/usuarios/{username}")
def buscarUsuario(username: str, usuarioActual=Depends(requiereRoles("ADMIN"))):
    usuario = servicio.buscarUsuarioUsername(username)
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El usuario no existe"
        )
    return usuario

@router.put("/usuarios/password")
def cambiarPassword(
    request: cambiarPasswordRequest,
    administrador=Depends(requiereRoles("ADMIN"))
):
    actualizado = servicio.cambiarPassword(
        administrador["username"],
        request.passwordActual,
        request.nuevaPassword
    )
    if not actualizado:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La contraseña actual es incorrecta"
        )
    return {"mensaje": "Password actualizada"}

@router.delete("/usuarios/{usuario_id}")
def darDeBaja(
    usuario_id: int,
    usuarioActual=Depends(requiereRoles("ADMIN"))
):
    eliminado = servicio.darDeBaja(usuario_id)
    if not eliminado:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El usuario no existe"
        )
    return {"mensaje": "Usuario dado de baja"}


