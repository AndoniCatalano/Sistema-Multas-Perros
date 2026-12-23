from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool
import Servicios.gatosServicio as servicio
from Modelos.gatos import EtapaEdadGato, Gato, TamanioGato
from auth import getUsuario

router = APIRouter(dependencies=[Depends(getUsuario)])
MAX_FOTO_BYTES = 15 * 1024 * 1024


@router.get("/gatos/buscar")
def buscarGatoId(id: int):
    return servicio.buscarGatoId(id)


async def guardarFotoSubida(foto: UploadFile) -> str:
    contenido = await foto.read(MAX_FOTO_BYTES + 1)
    if len(contenido) > MAX_FOTO_BYTES:
        raise HTTPException(status_code=413, detail="La foto no puede superar los 15 MB")
    if not contenido:
        raise HTTPException(status_code=400, detail="Tenés que seleccionar una foto")
    try:
        return await run_in_threadpool(servicio.guardarFoto, contenido)
    except servicio.FotoDemasiadoGrandeError as error:
        raise HTTPException(status_code=413, detail=str(error)) from error
    except servicio.FotoNoValidaError as error:
        raise HTTPException(status_code=415, detail=str(error)) from error


@router.get("/gatos")
def obtenerGatos(
    color: str = None,
    genero: str = None,
    nombre: str = None,
    raza: str = None,
    edad: EtapaEdadGato | None = None,
    tamanio: TamanioGato | None = None,
):
    return servicio.obtenerGatos(color, genero, nombre, raza, edad, tamanio)


@router.get("/gatos/tutor")
def obtenerGatosTutor(id: int):
    return servicio.obtenerGatosTutor(id)


@router.post("/gatos")
async def crearGato(
    tutorid: int = Form(...),
    raza: str = Form(...),
    genero: str = Form(...),
    nombregato: str = Form(...),
    color: str = Form(...),
    edad: EtapaEdadGato = Form(...),
    tamanio: TamanioGato = Form(...),
    foto: UploadFile = File(...),
):
    path_foto = await guardarFotoSubida(foto)
    guardado = False
    try:
        gato = Gato(tutorid=tutorid, raza=raza, genero=genero, nombregato=nombregato,
                    color=color, edad=edad, tamanio=tamanio, foto=path_foto)
        resultado = await run_in_threadpool(servicio.crearGato, gato)
        guardado = True
        return resultado
    finally:
        if not guardado:
            servicio.eliminarFoto(path_foto)
        await foto.close()


@router.put("/gatos")
async def editarGato(
    id: int,
    tutorid: int = Form(...),
    raza: str = Form(...),
    genero: str = Form(...),
    nombregato: str = Form(...),
    color: str = Form(...),
    edad: EtapaEdadGato = Form(...),
    tamanio: TamanioGato = Form(...),
    foto: UploadFile | None = File(default=None),
):
    gato_actual = servicio.buscarGatoId(id)
    if gato_actual is None:
        raise HTTPException(status_code=404, detail="El gato no existe")

    guardado = False
    foto_nueva = None
    try:
        path_foto = gato_actual.foto
        if foto is not None and foto.filename:
            foto_nueva = await guardarFotoSubida(foto)
            path_foto = foto_nueva
        gato = Gato(tutorid=tutorid, raza=raza, genero=genero, nombregato=nombregato,
                    color=color, edad=edad, tamanio=tamanio, foto=path_foto)
        resultado = await run_in_threadpool(servicio.editarGato, gato, id)
        guardado = True
    finally:
        if foto_nueva and not guardado:
            servicio.eliminarFoto(foto_nueva)
        if foto is not None:
            await foto.close()

    if foto_nueva:
        servicio.eliminarFoto(gato_actual.foto)
    return resultado


@router.delete("/gatos")
def eliminarGato(id: int):
    gato = servicio.buscarGatoId(id)
    resultado = servicio.eliminarGato(id)
    if gato is not None:
        servicio.eliminarFoto(gato.foto)
    return resultado
