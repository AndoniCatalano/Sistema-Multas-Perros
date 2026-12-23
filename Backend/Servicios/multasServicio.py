##TRY CATCH/THROW manejo de errores###
import logging
import Repositorios.multasRepositorio as repoMultas
import Repositorios.perrosRepositorio as repoPerros
import Repositorios.gatosRepositorio as repoGatos
import Repositorios.tutoresRepositorio as repoTutores
from DTO.multaCompletaDTO import multaCompleta
from DTO.multaListaDTO import multaLista       
from DTO.multaPerroDTO import multaPerro       
from DTO.multaTutorDTO import multaTutor        

from Modelos.multas import Multa 

from sqlalchemy.exc import OperationalError, DatabaseError

#ademas debe traer nombre del perro y tutor
#direccion y telefono
def buscarMultaId(id:int):

    try:
        multa = repoMultas.buscarMultaId(id)
        if multa is None:
            logging.warning(f"Multa no encontrada")
            return None
        animal = None
        if multa.perroid:
            animal = repoPerros.buscarPerroId(multa.perroid)
        elif multa.gatoid:
            animal = repoGatos.buscarGatoId(multa.gatoid)
        tutor = repoTutores.buscarTutorId(multa.tutorid)

        if animal is None or tutor is None:
            logging.warning("La multa existe pero no existe el animal y/o tutor")
            return None

        return multaCompleta(multa, animal, tutor)

    except(OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")

    except ValueError as ve:
        logging.warning(str(ve))
        raise ve

    except Exception as e:
        logging.error(f"Error inesperado al buscar la multa: {str(e)}")
        raise RuntimeError("Ocurrio un error interno al procesar la solicitud")

#ademas debe traer el nombre del tutor
def obtenerMultas(anio: int = None, mes: int = None, dia: int = None, hora: int = None, estado: str = None):
    try:
        multas = repoMultas.obtenerMultas(anio,mes,dia,hora,estado)
        listado = []

        for multa in multas:
            try:
                tutor = repoTutores.buscarTutorId(multa.tutorid)
                listado.append(multaLista(multa,tutor))
            except (OperationalError, DatabaseError) as db_err:
                raise logging.error(f"Falla en la base de datos: {str(db_err)}")
        return listado

    except(OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")

    except Exception as e:
        logging.error(f"Error inesperado al buscar la/s multa/s: {str(e)}")
        raise RuntimeError("Ocurrio un error interno al procesar la solicitud")


def obtenerMultasPerro(id:int):
    try:
        multas = repoMultas.obtenerMultasPerro(id)
        listado = []

        for multa in multas:
            listado.append(multaPerro(multa))

        return listado

    except(OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")

    except Exception as e:
        logging.error(f"Error inesperado al buscar la/s multa/s: {str(e)}")
        raise RuntimeError("Ocurrio un error interno al procesar la solicitud")

def obtenerMultasGato(id:int):
    try:
        multas = repoMultas.obtenerMultasGato(id)
        return [multaPerro(multa) for multa in multas]
    except (OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")
    except Exception as e:
        logging.error(f"Error inesperado al buscar la/s multa/s: {str(e)}")
        raise RuntimeError("Ocurrio un error interno al procesar la solicitud")


def obtenerMultasTutor(id:int):
    try:
        listado = []
        multas = repoMultas.obtenerMultasTutor(id)

        for multa in multas:
            if multa.perroid:
                animal = repoPerros.buscarPerroId(multa.perroid)
            elif multa.gatoid:
                animal = repoGatos.buscarGatoId(multa.gatoid)
            else:
                animal = None
            if animal is None:
                logging.warning(f"Se encontro una multa con id {multa.id} pero no se encontro el animal asociado")
                continue
            listado.append(multaTutor(multa, animal))

        return listado

    except(OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")

    except Exception as e:
        logging.error(f"Error al obtener multas: {str(e)}")
        raise RuntimeError("Ocurrio un error interno al procesar la solicitud")

def crearMulta(multa:Multa):
    try:
        repoMultas.crearMulta(multa)
        return {"mensaje":"multa creada exitosamente"}

    except(OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")

    except Exception as e:
        logging.error(f"Error al crear multa: {str(e)}")
        raise RuntimeError("Ocurrio un error interno al procesar la solicitud")

def editarEstadoMulta(id: int, estado: str):
    try:
        repoMultas.editarEstadoMulta(estado,id)
        logging.debug(f"Se edito la multa: {str(id)} correctamente")

        return {"mensaje":"multa editada exitosamente"}
    
    except(OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")

    except Exception as e:
        logging.error(f"Error al eliminar multa: {str(e)}")
        raise RuntimeError("Ocurrio un error interno al procesar la solicitud")

def eliminarMulta(id):
    try:
        repoMultas.eliminarMulta(id)
        logging.debug(f"Se elimino la multa: {str(id)} correctamente")
        return {"mensaje":"multa eliminada exitosamente"}

    except(OperationalError, DatabaseError) as db_err:
        logging.critical(f"Falla en la base de datos: {str(db_err)}")
        raise RuntimeError("Servicio de base de datos no disponible temporalmente")

    except Exception as e:
        logging.error(f"Error al editar multa: {str(e)}")
        raise RuntimeError("Ocurrio un error interno al procesar la solicitud")
