import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient
from auth import crearToken
from main import app
import Repositorios.usuariosRepositorio as usuariosRepositorio
import Servicios.usuariosServicio as usuariosServicio

cliente = TestClient(app)


@pytest.fixture
def usuario_prueba():
    username = f"usuario-{uuid4().hex}"
    password = "ClavePrueba123!"
    usuariosServicio.crearUsuario(username, password)

    try:
        usuario = usuariosRepositorio.buscarUsuarioUsername(username)
        assert usuario is not None
        yield username, password, usuario
    finally:
        usuario = usuariosRepositorio.buscarUsuarioUsername(username)
        if usuario is not None:
            usuariosRepositorio.darDeBaja(usuario.id)


@pytest.mark.parametrize("endpoint", ["/perros", "/multas", "/tutores"])
def test_AccesoADatosSinTokenRechazado(endpoint):
    respuesta = cliente.get(endpoint)

    assert respuesta.status_code == 401
    print(f"Acceso sin token rechazado en {endpoint}")


@pytest.mark.parametrize("endpoint", ["/perros", "/multas", "/tutores"])
def test_UsuarioAutenticadoPuedeConsultarDatos(endpoint):
    token = crearToken(f"usuario-test-{uuid4().hex}", "USUARIO")
    respuesta = cliente.get(
        endpoint,
        headers={"Authorization": f"Bearer {token}"}
    )

    assert respuesta.status_code == 200
    assert isinstance(respuesta.json(), list)
    print(f"Usuario autenticado consultó {endpoint}")


@pytest.mark.parametrize(
    ("metodo", "endpoint", "datos"),
    [
        ("get", "/usuarios/otro-usuario", None),
        ("post", "/usuarios", {"username": "nuevo", "password": "Clave123!"}),
        (
            "put",
            "/usuarios/password",
            {"passwordActual": "Clave123!", "nuevaPassword": "Nueva123!"}
        ),
        (
            "put",
            "/usuarios/1/password",
            {"nuevaPassword": "Nueva123!"}
        ),
        ("delete", "/usuarios/1", None),
    ]
)
def test_UsuarioComunNoPuedeGestionarUsuarios(metodo, endpoint, datos):
    token = crearToken(f"usuario-test-{uuid4().hex}", "USUARIO")
    respuesta = cliente.request(
        metodo,
        endpoint,
        json=datos,
        headers={"Authorization": f"Bearer {token}"}
    )

    assert respuesta.status_code == 403
    print(f"Usuario común bloqueado en {metodo.upper()} {endpoint}")


def test_autenticarUsuarioYGuardarHash(usuario_prueba):
    username, password, usuario = usuario_prueba

    resultado = usuariosServicio.autenticar(username, password)

    assert resultado.username == username
    assert usuario.password != password
    assert usuariosServicio.autenticar(username, "incorrecta") is None


def test_buscarUsuarioUsername(usuario_prueba):
    username, _, _ = usuario_prueba

    resultado = usuariosServicio.buscarUsuarioUsername(username)

    assert resultado.username == username
    assert resultado.rol == "USUARIO"
    assert not hasattr(resultado, "password")

def test_listarUsuariosSoloParaAdministradores(usuario_prueba):
    username, _, usuario = usuario_prueba
    token_admin = crearToken(f"admin-test-{uuid4().hex}", "ADMIN")
    respuesta = cliente.get(
        "/usuarios",
        headers={"Authorization": f"Bearer {token_admin}"}
    )

    assert respuesta.status_code == 200
    usuario_listado = next(item for item in respuesta.json() if item["id"] == usuario.id)
    assert usuario_listado["username"] == username
    assert usuario_listado["rol"] == "USUARIO"
    assert "password" not in usuario_listado

    token_usuario = crearToken(f"usuario-test-{uuid4().hex}", "USUARIO")
    respuesta_usuario = cliente.get(
        "/usuarios",
        headers={"Authorization": f"Bearer {token_usuario}"}
    )
    assert respuesta_usuario.status_code == 403

def test_cambiarPassword(usuario_prueba):
    username, password, _ = usuario_prueba

    assert usuariosServicio.cambiarPassword(username, "incorrecta", "NuevaClave123!") is False
    assert usuariosServicio.autenticar(username, password) is not None

    assert usuariosServicio.cambiarPassword(username, password, "NuevaClave123!") is True
    assert usuariosServicio.autenticar(username, password) is None
    assert usuariosServicio.autenticar(username, "NuevaClave123!") is not None


def test_AdministradorPuedeCambiarPasswordDeUsuario(usuario_prueba):
    username, password, usuario = usuario_prueba
    token_admin = crearToken(f"admin-test-{uuid4().hex}", "ADMIN")

    respuesta = cliente.put(
        f"/usuarios/{usuario.id}/password",
        json={"nuevaPassword": "NuevaClave123!"},
        headers={"Authorization": f"Bearer {token_admin}"}
    )

    assert respuesta.status_code == 200
    assert usuariosServicio.autenticar(username, password) is None
    assert usuariosServicio.autenticar(username, "NuevaClave123!") is not None


def test_CambiarPasswordDeUsuarioInexistente(usuario_prueba):
    token_admin = crearToken(f"admin-test-{uuid4().hex}", "ADMIN")

    respuesta = cliente.put(
        "/usuarios/999999999/password",
        json={"nuevaPassword": "NuevaClave123!"},
        headers={"Authorization": f"Bearer {token_admin}"}
    )

    assert respuesta.status_code == 404


def test_darDeBajaUsuario():
    username = f"usuario-baja-{uuid4().hex}"
    usuariosServicio.crearUsuario(username, "ClavePrueba123!")
    usuario = usuariosRepositorio.buscarUsuarioUsername(username)
    assert usuario is not None

    try:
        assert usuariosServicio.darDeBaja(usuario.id) is True
        assert usuariosRepositorio.buscarUsuarioUsername(username) is None
    finally:
        usuario = usuariosRepositorio.buscarUsuarioUsername(username)
        if usuario is not None:
            usuariosRepositorio.darDeBaja(usuario.id)