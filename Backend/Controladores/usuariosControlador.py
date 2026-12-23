from fastapi import APIRouter, Depends, HTTPException, Request, status
import Servicios.usuariosServicio as servicio
from auth import crearToken, getUsuario, requiereRoles
from pydantic import BaseModel, Field
from seguridad import limiter
from Repositorios.seguridadRepositorio import registrarAuditoria, revocarToken
from servicios_seguridad import obtenerIp


router = APIRouter()

class loginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=150)
    password: str = Field(min_length=1, max_length=256)

class crearUsuarioRequest(BaseModel):
    username: str = Field(min_length=3, max_length=150, pattern=r"^[A-Za-z0-9._-]+$")
    password: str = Field(min_length=12, max_length=256)

class establecerPasswordRequest(BaseModel):
    nuevaPassword: str = Field(min_length=12, max_length=256)

class cambiarPasswordRequest(BaseModel):
    passwordActual: str = Field(min_length=1, max_length=256)
    nuevaPassword: str = Field(min_length=12, max_length=256)

@router.post("/login")
@limiter.limit("5/minute")
def login(requestBody: loginRequest, request: Request):
    usuario = servicio.autenticar(requestBody.username, requestBody.password)

    if usuario is None:
        registrarAuditoria(requestBody.username, "LOGIN", "FALLIDO", ip=obtenerIp(request))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales invalidas"
        )

    token = crearToken(usuario.username, usuario.rol)
    registrarAuditoria(usuario.username, "LOGIN", "EXITOSO", ip=obtenerIp(request))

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

    try:
        resultado = servicio.crearUsuario(request.username, request.password)
        registrarAuditoria(administrador["username"], "CREAR_USUARIO", "EXITOSO", detalle=request.username)
        return resultado
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

@router.put("/usuarios/{usuario_id}/password")
def establecerPassword(
    usuario_id: int,
    request: establecerPasswordRequest,
    usuarioActual=Depends(requiereRoles("ADMIN"))
):
    try:
        actualizado = servicio.establecerPassword(usuario_id, request.nuevaPassword)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error
    if not actualizado:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El usuario no existe"
        )
    registrarAuditoria(usuarioActual["username"], "CAMBIAR_PASSWORD", "EXITOSO", detalle=str(usuario_id))
    return {"mensaje": "Password actualizada"}

@router.get("/usuarios")
def obtenerUsuarios(usuarioActual=Depends(requiereRoles("ADMIN"))):
    return servicio.obtenerUsuarios()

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
    try:
        actualizado = servicio.cambiarPassword(
            administrador["username"],
            request.passwordActual,
            request.nuevaPassword
        )
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)) from error
    if not actualizado:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La contraseña actual es incorrecta"
        )
    registrarAuditoria(administrador["username"], "CAMBIAR_PASSWORD", "EXITOSO", detalle="cuenta_actual")
    return {"mensaje": "Password actualizada"}

@router.delete("/usuarios/{usuario_id}")
def darDeBaja(
    usuario_id: int,
    usuarioActual=Depends(requiereRoles("ADMIN"))
):
    cuenta = servicio.buscarUsuarioId(usuario_id)
    if cuenta is not None and cuenta.username == usuarioActual["username"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No podés eliminar tu propia cuenta")
    eliminado = servicio.darDeBaja(usuario_id)
    if not eliminado:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El usuario no existe"
        )
    registrarAuditoria(usuarioActual["username"], "ELIMINAR_USUARIO", "EXITOSO", detalle=str(usuario_id))
    return {"mensaje": "Usuario dado de baja"}


@router.post("/logout")
def logout(usuario=Depends(getUsuario)):
    revocarToken(usuario["jti"], usuario["exp"], usuario["username"])
    registrarAuditoria(usuario["username"], "LOGOUT", "EXITOSO")
    return {"mensaje": "Sesión cerrada"}
