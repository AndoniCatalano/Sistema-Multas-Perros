from io import BytesIO
from pathlib import Path
from uuid import uuid4
import logging
import warnings

from PIL import Image, ImageOps, UnidentifiedImageError

from DTO.perroCompletoDTO import perroCompleto
from DTO.perroListadoDTO import perroListado
from DTO.perroTutorDTO import perroTutor
import Repositorios.tutoresRepositorio as repoTutores
import Repositorios.perrosRepositorio as repoPerros

from Modelos.perros import Perro

from sqlalchemy.exc import OperationalError,DatabaseError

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
                    raise FotoDemasiadoGrandeError(
                        "La resolución de la foto supera el límite permitido"
                    )

                original.load()
                imagen = ImageOps.exif_transpose(original)
                if imagen.mode in {"RGBA", "LA"} or "transparency" in imagen.info:
                    transparencia = imagen.convert("RGBA")
                    fondo = Image.new("RGB", transparencia.size, "white")
                    fondo.paste(transparencia, mask=transparencia.getchannel("A"))
                    imagen = fondo
                else:
                    imagen = imagen.convert("RGB")

                imagen.thumbnail(
                    MAX_IMAGE_DIMENSIONS,
                    Image.Resampling.LANCZOS
                )
                salida = BytesIO()
                imagen.save(
                    salida,
                    format="JPEG",
                    quality=82,
                    optimize=True,
                    progressive=True
                )
    except FotoNoValidaError:
        raise
    except FotoDemasiadoGrandeError:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as error:
        raise FotoDemasiadoGrandeError(
            "La resolución de la foto supera el límite permitido"
        ) from error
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


def buscarPerroId(id:int):
    try:
        perro = repoPerros.buscarPerroId(id)
        if perro is None:
            logging.warning(f"Perro no encontrado")
            return None;

        tutor = repoTutores.buscarTutorId(perro.tutorid)
        return perroCompleto(perro,tutor)

    except (OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos al buscar perro: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")
    
    except ValueError as ve:
        logging.warning(str(ve))
        raise ve

    except Exception as e:
        logging.error(f"Error al obtener perro: {str(e)}")
        raise RuntimeError("Ocurrió un error interno al procesar la solicitud")

def obtenerPerros(
    color: str = None,
    genero: str = None,
    nombre: str = None,
    raza: str = None,
    edad: str = None,
    tamanio: str = None,
):
    try:
        perros = repoPerros.obtenerPerros(color, genero, nombre, raza, edad, tamanio)
        listado = []
        for perro in perros:
            try:
                tutor = repoTutores.buscarTutorId(perro.tutorid)
                listado.append(perroListado(perro,tutor))

            except (OperationalError, DatabaseError) as db_err:
                logging.error(f"Falla en la base de datos al buscar perro: {str(db_err)}")
                continue

        return listado
    
    except (OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos al buscar perro: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")
    
    except Exception as e:
        logging.error(f"Error al obtener perros: {str(e)}")
        raise RuntimeError("Ocurrió un error interno al procesar la solicitud")

def obtenerPerrosTutor(id:int):
    try:
        perros = repoPerros.obtenerPerrosTutor(id)
        listado = []

        for perro in perros:
            listado.append(perroTutor(perro))

        return listado
    
    except (OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos al buscar perro: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")
    
    except Exception as e:
        logging.error(f"Error al obtener perros: {str(e)}")
        raise RuntimeError("Ocurrió un error interno al procesar la solicitud")

def crearPerro(perro: Perro):
    try:
        repoPerros.crearPerro(perro)
        return {"mensaje": "Perro creado exitosamente"}

    except (OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos al buscar perro: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")
    
    except Exception as e:
        logging.error(f"Error al crear perro: {str(e)}")
        raise RuntimeError("Ocurrió un error interno al procesar la solicitud")

def editarPerro(perro: Perro, id: int):
    try:
        repoPerros.editarPerro(perro, id)
        return {"mensaje": "Perro editado exitosamente"}
    
    except (OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos al buscar perro: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")

    except Exception as e:
        logging.error(f"Error al editar perro {id}: {str(e)}")
        raise RuntimeError("Ocurrió un error interno al procesar la solicitud")

def eliminarPerro(id: int):
    try:
        repoPerros.eliminarPerro(id)
        return {"mensaje": "Perro eliminado exitosamente"}
    
    except (OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos al buscar perro: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")

    except Exception as e:
        logging.error(f"Error al eliminar perro {id}: {str(e)}")
        raise RuntimeError("Ocurrió un error interno al procesar la solicitud")