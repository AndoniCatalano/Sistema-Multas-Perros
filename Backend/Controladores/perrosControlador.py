from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool
import Servicios.perrosServicio as servicio
from Modelos.perros import EtapaEdad, Perro, TamanioPerro
from auth import getUsuario

router = APIRouter(dependencies=[Depends(getUsuario)])
MAX_FOTO_BYTES = 15 * 1024 * 1024


@router.get("/perros/buscar")
def buscarPerroId(id: int):
    return servicio.buscarPerroId(id)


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


@router.get("/perros")
def obtenerPerros(
    color: str = None,
    genero: str = None,
    nombre: str = None,
    raza: str = None,
    edad: EtapaEdad | None = None,
    tamanio: TamanioPerro | None = None,
):
    return servicio.obtenerPerros(color, genero, nombre, raza, edad, tamanio)


@router.get("/perros/tutor")
def obtenerPerrosTutor(id: int):
    return servicio.obtenerPerrosTutor(id)


@router.post("/perros")
async def crearPerro(
    tutorid: int = Form(...),
    raza: str = Form(...),
    genero: str = Form(...),
    nombreperro: str = Form(...),
    color: str = Form(...),
    edad: EtapaEdad = Form(...),
    tamanio: TamanioPerro = Form(...),
    foto: UploadFile = File(...)
):
    path_foto = await guardarFotoSubida(foto)
    guardado = False
    try:
        perro = Perro(
            tutorid=tutorid,
            raza=raza,
            genero=genero,
            nombreperro=nombreperro,
            color=color,
            edad=edad,
            tamanio=tamanio,
            foto=path_foto
        )
        resultado = await run_in_threadpool(servicio.crearPerro, perro)
        guardado = True
        return resultado
    finally:
        if not guardado:
            servicio.eliminarFoto(path_foto)
        await foto.close()


@router.put("/perros")
async def editarPerro(
    id: int,
    tutorid: int = Form(...),
    raza: str = Form(...),
    genero: str = Form(...),
    nombreperro: str = Form(...),
    color: str = Form(...),
    edad: EtapaEdad = Form(...),
    tamanio: TamanioPerro = Form(...),
    foto: UploadFile | None = File(default=None)
):
    perro_actual = servicio.buscarPerroId(id)
    if perro_actual is None:
        raise HTTPException(status_code=404, detail="El perro no existe")

    guardado = False
    foto_nueva = None
    try:
        path_foto = perro_actual.foto
        if foto is not None and foto.filename:
            foto_nueva = await guardarFotoSubida(foto)
            path_foto = foto_nueva

        perro = Perro(
            tutorid=tutorid,
            raza=raza,
            genero=genero,
            nombreperro=nombreperro,
            color=color,
            edad=edad,
            tamanio=tamanio,
            foto=path_foto
        )
        resultado = await run_in_threadpool(servicio.editarPerro, perro, id)
        guardado = True
    finally:
        if foto_nueva and not guardado:
            servicio.eliminarFoto(foto_nueva)
        if foto is not None:
            await foto.close()

    if foto_nueva:
        servicio.eliminarFoto(perro_actual.foto)
    return resultado


@router.delete("/perros")
def eliminarPerro(id: int):
    perro = servicio.buscarPerroId(id)
    resultado = servicio.eliminarPerro(id)
    if perro is not None:
        servicio.eliminarFoto(perro.foto)
    return resultado