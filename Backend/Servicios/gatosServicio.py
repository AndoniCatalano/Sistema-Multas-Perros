from io import BytesIO
from pathlib import Path
from uuid import uuid4
import logging
import warnings

from PIL import Image, ImageOps, UnidentifiedImageError

from DTO.gatoCompletoDTO import gatoCompleto
from DTO.gatoListadoDTO import gatoListado
from DTO.gatoTutorDTO import gatoTutor
import Repositorios.tutoresRepositorio as repoTutores
import Repositorios.gatosRepositorio as repoGatos
from Modelos.gatos import Gato
from sqlalchemy.exc import OperationalError, DatabaseError

PUBLIC_DIR = Path(__file__).resolve().parents[2] / "Public"
MAX_IMAGE_PIXELS = 50_000_000
MAX_IMAGE_DIMENSIONS = (1600, 1600)


class FotoNoValidaError(ValueError):
    pass


class FotoDemasiadoGrandeError(ValueError):
    pass


def guardarFoto(contenido: bytes) -> str:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(contenido)) as original:
                if original.format not in {"JPEG", "PNG"}:
                    raise FotoNoValidaError("La foto debe ser un archivo JPG o PNG")
                if original.width * original.height > MAX_IMAGE_PIXELS:
                    raise FotoDemasiadoGrandeError("La resolución de la foto supera el límite permitido")
                original.load()
                imagen = ImageOps.exif_transpose(original)
                if imagen.mode in {"RGBA", "LA"} or "transparency" in imagen.info:
                    transparencia = imagen.convert("RGBA")
                    fondo = Image.new("RGB", transparencia.size, "white")
                    fondo.paste(transparencia, mask=transparencia.getchannel("A"))
                    imagen = fondo
                else:
                    imagen = imagen.convert("RGB")
                imagen.thumbnail(MAX_IMAGE_DIMENSIONS, Image.Resampling.LANCZOS)
                salida = BytesIO()
                imagen.save(salida, format="JPEG", quality=82, optimize=True, progressive=True)
    except (FotoNoValidaError, FotoDemasiadoGrandeError):
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as error:
        raise FotoDemasiadoGrandeError("La resolución de la foto supera el límite permitido") from error
    except (UnidentifiedImageError, OSError) as error:
        raise FotoNoValidaError("El archivo no es una imagen JPG o PNG válida") from error

    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    nombre_archivo = f"{uuid4().hex}.jpg"
    (PUBLIC_DIR / nombre_archivo).write_bytes(salida.getvalue())
    return f"/Public/{nombre_archivo}"


def eliminarFoto(path_foto: str | None) -> None:
    if not path_foto or not path_foto.startswith("/Public/"):
        return
    ruta = (PUBLIC_DIR / path_foto.removeprefix("/Public/")).resolve()
    if ruta.parent == PUBLIC_DIR.resolve() and ruta.suffix.lower() == ".jpg":
        ruta.unlink(missing_ok=True)


def buscarGatoId(id: int):
    gato = repoGatos.buscarGatoId(id)
    if gato is None:
        return None
    tutor = repoTutores.buscarTutorId(gato.tutorid)
    return gatoCompleto(gato, tutor)


def obtenerGatos(color: str = None, genero: str = None, nombre: str = None,
                 raza: str = None, edad: str = None, tamanio: str = None):
    gatos = repoGatos.obtenerGatos(color, genero, nombre, raza, edad, tamanio)
    listado = []
    for gato in gatos:
        try:
            tutor = repoTutores.buscarTutorId(gato.tutorid)
            listado.append(gatoListado(gato, tutor))
        except (OperationalError, DatabaseError):
            continue
    return listado


def obtenerGatosTutor(id: int):
    gatos = repoGatos.obtenerGatosTutor(id)
    return [gatoTutor(gato) for gato in gatos]


def crearGato(gato: Gato):
    repoGatos.crearGato(gato)
    return {"mensaje": "Gato creado exitosamente"}


def editarGato(gato: Gato, id: int):
    repoGatos.editarGato(gato, id)
    return {"mensaje": "Gato editado exitosamente"}


def eliminarGato(id: int):
    repoGatos.eliminarGato(id)
    return {"mensaje": "Gato eliminado exitosamente"}
