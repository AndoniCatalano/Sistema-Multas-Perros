from Modelos.usuario import Usuario
import Repositorios.usuariosRepositorio as repo
from DTO.usuarioDTO import usuarioDTO
from pwdlib import PasswordHash

passwordHash = PasswordHash.recommended()


def validarPassword(password: str) -> None:
    if len(password) < 12:
        raise ValueError("La contraseña debe tener al menos 12 caracteres")
    if not any(caracter.islower() for caracter in password):
        raise ValueError("La contraseña debe incluir una letra minúscula")
    if not any(caracter.isupper() for caracter in password):
        raise ValueError("La contraseña debe incluir una letra mayúscula")
    if not any(caracter.isdigit() for caracter in password):
        raise ValueError("La contraseña debe incluir al menos un número")


def autenticar(username:str, password:str):
    usuario = repo.buscarUsuarioUsername(username)
    if usuario is None:
        return None
    if not passwordHash.verify(password, usuario.password):
        return None

    return usuarioDTO(usuario)

def buscarUsuarioId(usuarioId: int):
    usuario = repo.buscarUsuarioId(usuarioId)
    if usuario is None:
        return None
    return usuarioDTO(usuario)


def buscarUsuarioUsername(username:str):
    usuario = repo.buscarUsuarioUsername(username)
    if usuario is None:
        return None
    return usuarioDTO(usuario)

def obtenerUsuarios():
    return [usuarioDTO(usuario) for usuario in repo.obtenerUsuarios()]

def crearUsuario(username: str, password: str):
    validarPassword(password)
    passwordHasheada = passwordHash.hash(password)
    repo.crearUsuario(username, passwordHasheada)
    return {"mensaje":"Usuario creado exitosamente"}

def establecerPassword(usuarioId: int, nuevaPassword: str):
    validarPassword(nuevaPassword)
    nuevaPasswordHasheada = passwordHash.hash(nuevaPassword)
    return repo.cambiarPassword(usuarioId, nuevaPasswordHasheada)

def cambiarPassword(username: str, passwordActual: str, nuevaPassword: str):
    validarPassword(nuevaPassword)
    usuario = repo.buscarUsuarioUsername(username)
    if usuario is None or not passwordHash.verify(passwordActual, usuario.password):
        return False
    nuevaPasswordHasheada = passwordHash.hash(nuevaPassword)
    return repo.cambiarPassword(usuario.id, nuevaPasswordHasheada)

def darDeBaja(usuarioId: int):
    return repo.darDeBaja(usuarioId)
