import sys
from io import BytesIO
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from PIL import Image
from fastapi.testclient import TestClient

from auth import crearToken
from main import app
import Repositorios.perrosRepositorio as perrosRepositorio
import Repositorios.tutoresRepositorio as tutoresRepositorio
import Servicios.perrosServicio as perrosServicio
import Servicios.tutoresServicio as tutoresServicio
from Modelos.tutores import Tutor

cliente = TestClient(app)


def crear_imagen(formato: str, size: tuple[int, int], color="red") -> bytes:
    archivo = BytesIO()
    imagen = Image.effect_noise(size, 100).convert("RGB") if color == "noise" else Image.new("RGB", size, color)
    imagen.save(archivo, format=formato)
    return archivo.getvalue()


def test_guardarFoto_redimensionaYComprimeComoJpeg(tmp_path, monkeypatch):
    monkeypatch.setattr(perrosServicio, "PUBLIC_DIR", tmp_path)
    original = crear_imagen("PNG", (2400, 1200), "noise")

    path_foto = perrosServicio.guardarFoto(original)
    ruta_foto = tmp_path / Path(path_foto).name

    with Image.open(ruta_foto) as imagen:
        assert imagen.format == "JPEG"
        assert imagen.size == (1600, 800)
    assert path_foto == f"/Public/{ruta_foto.name}"
    assert ruta_foto.stat().st_size < len(original)


def test_guardarFoto_rechazaFormatoNoPermitido(tmp_path, monkeypatch):
    monkeypatch.setattr(perrosServicio, "PUBLIC_DIR", tmp_path)
    gif = crear_imagen("GIF", (20, 20))

    with pytest.raises(perrosServicio.FotoNoValidaError):
        perrosServicio.guardarFoto(gif)

    assert list(tmp_path.iterdir()) == []


def test_guardarFoto_rechazaArchivoInvalido(tmp_path, monkeypatch):
    monkeypatch.setattr(perrosServicio, "PUBLIC_DIR", tmp_path)

    with pytest.raises(perrosServicio.FotoNoValidaError):
        perrosServicio.guardarFoto(b"esto no es una imagen")

    assert list(tmp_path.iterdir()) == []


def test_crearPerro_guardaFotoComprimidaYConservaElPathAlEditar():
    tutor = Tutor(
        nombretutor="TutorFoto",
        telefono="232323232330",
        direccion="calle 130",
        dni=uuid4().hex[:8]
    )
    perro_id = None
    foto_path = None
    tutor_id = None
    token = crearToken(f"usuario-foto-{uuid4().hex}", "USUARIO")
    headers = {"Authorization": f"Bearer {token}"}
    datos = {
        "raza": "Mestizo",
        "genero": "Macho",
        "nombreperro": f"PerroFoto-{uuid4().hex}",
        "color": "Negro",
        "edad": "Adulto",
        "tamanio": "Mediano"
    }

    try:
        tutoresServicio.crearTutor(tutor)
        tutor_id = tutoresRepositorio.obtenerTutores(dni=tutor.dni)[0].id
        datos["tutorid"] = str(tutor_id)
        respuesta = cliente.post(
            "/perros",
            data=datos,
            files={"foto": ("perro.png", crear_imagen("PNG", (2400, 1200), "noise"), "image/png")},
            headers=headers
        )

        assert respuesta.status_code == 200, respuesta.text
        perro = perrosRepositorio.obtenerPerros(nombre=datos["nombreperro"])[0]
        perro_id = perro.id
        foto_path = perro.foto
        assert foto_path.startswith("/Public/")

        ruta_foto = perrosServicio.PUBLIC_DIR / Path(foto_path).name
        with Image.open(ruta_foto) as imagen:
            assert imagen.format == "JPEG"
            assert imagen.size == (1600, 800)
        respuesta_foto = cliente.get(foto_path)
        assert respuesta_foto.status_code == 200

        respuesta_edicion = cliente.put(
            f"/perros?id={perro_id}",
            data={**datos, "edad": "Anciano"},
            headers=headers
        )
        assert respuesta_edicion.status_code == 200, respuesta_edicion.text
        assert perrosRepositorio.buscarPerroId(perro_id).foto == foto_path

        respuesta_reemplazo = cliente.put(
            f"/perros?id={perro_id}",
            data={**datos, "edad": "Cachorro"},
            files={"foto": ("nueva.jpg", crear_imagen("JPEG", (800, 600)), "image/jpeg")},
            headers=headers
        )
        assert respuesta_reemplazo.status_code == 200, respuesta_reemplazo.text
        foto_anterior = perrosServicio.PUBLIC_DIR / Path(foto_path).name
        foto_path = perrosRepositorio.buscarPerroId(perro_id).foto
        assert foto_path != f"/Public/{foto_anterior.name}"
        assert not foto_anterior.exists()

        respuesta_eliminar = cliente.delete(
            f"/perros?id={perro_id}",
            headers=headers
        )
        assert respuesta_eliminar.status_code == 200, respuesta_eliminar.text
        ruta_foto = perrosServicio.PUBLIC_DIR / Path(foto_path).name
        perro_id = None
        assert not ruta_foto.exists()
        foto_path = None
    finally:
        if perro_id is not None:
            perro = perrosRepositorio.buscarPerroId(perro_id)
            perrosServicio.eliminarPerro(perro_id)
            if perro is not None:
                perrosServicio.eliminarFoto(perro.foto)
        elif foto_path:
            perrosServicio.eliminarFoto(foto_path)
        if tutor_id is not None:
            tutoresServicio.eliminaTutor(tutor_id)


def test_crearPerro_rechazaFotoQueNoEsJpgNiPng():
    token = crearToken(f"usuario-foto-{uuid4().hex}", "USUARIO")
    respuesta = cliente.post(
        "/perros",
        data={
            "tutorid": "1",
            "raza": "Mestizo",
            "genero": "Macho",
            "nombreperro": "Foto inválida",
            "color": "Negro",
            "edad": "Adulto",
            "tamanio": "Mediano"
        },
        files={"foto": ("foto.gif", crear_imagen("GIF", (20, 20)), "image/gif")},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert respuesta.status_code == 415


def test_eliminarFoto_soloBorraArchivosDePublic(tmp_path, monkeypatch):
    monkeypatch.setattr(perrosServicio, "PUBLIC_DIR", tmp_path)
    imagen = tmp_path / "foto.jpg"
    imagen.write_bytes(b"foto")

    perrosServicio.eliminarFoto("/Public/foto.jpg")
    perrosServicio.eliminarFoto("/Public/../privado.jpg")

    assert not imagen.exists()
