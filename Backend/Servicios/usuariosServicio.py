from Modelos.usuario import Usuario
import Repositorios.usuariosRepositorio as repo
from DTO.usuarioDTO import usuarioDTO
from pwdlib import PasswordHash

passwordHash = PasswordHash.recommended()

def autenticar(username:str, password:str):
    usuario = repo.buscarUsuarioUsername(username)
    if usuario is None:
        return None
    if not passwordHash.verify(password, usuario.password):
        return None

    return usuarioDTO(usuario)

def buscarUsuarioUsername(username:str):
    usuario = repo.buscarUsuarioUsername(username)
    if usuario is None:
        return None
    return usuarioDTO(usuario)

def crearUsuario(username: str, password: str):
    passwordHasheada = passwordHash.hash(password)
    repo.crearUsuario(username, passwordHasheada)
    return {"mensaje":"Usuario creado exitosamente"}

def cambiarPassword(username: str, passwordActual: str, nuevaPassword: str):
    usuario = repo.buscarUsuarioUsername(username)
    if usuario is None or not passwordHash.verify(passwordActual, usuario.password):
        return False
    nuevaPasswordHasheada = passwordHash.hash(nuevaPassword)
    return repo.cambiarPassword(usuario.id, nuevaPasswordHasheada)

def darDeBaja(usuarioId: int):
    return repo.darDeBaja(usuarioId)
