import sys
from datetime import datetime
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
import database
import Repositorios.multasRepositorio as multasRepositorio
import Repositorios.perrosRepositorio as perrosRepositorio
import Repositorios.tutoresRepositorio as tutoresRepositorio
import Servicios.multasServicio as multasServicio
import Servicios.perrosServicio as perrosServicio
import Servicios.tutoresServicio as tutoresServicio
from Modelos.multas import Multa
from Modelos.perros import Perro
from Modelos.tutores import Tutor


def crear_perro_de_prueba():
    tutor = Tutor(nombretutor = "TutorMulta", telefono = "232323232335",
                  direccion = "calle 135", dni = uuid4().hex[:8])
    tutoresServicio.crearTutor(tutor)
    tutor_id = tutoresRepositorio.obtenerTutores(dni = tutor.dni)[0].id
    perro = Perro(tutorid = tutor_id, raza = "Rottweiler", genero = "Macho",
                  nombreperro = f"Multa-{uuid4().hex}", color = "Negro",
                  edad = "Adulto", tamanio = "Grande", foto = "multa.jpg")
    perrosServicio.crearPerro(perro)
    perro_id = perrosRepositorio.obtenerPerros(nombre = perro.nombreperro)[0].id
    return tutor, tutor_id, perro, perro_id


def crear_multa_de_prueba(tutor_id, perro_id):
    return Multa(monto = 25000.50, fechahora = datetime(2026, 9, 12, 12, 30),
                 estado = "Pendiente", descripcion = f"Multa-{uuid4().hex}",
                 perroid = perro_id, tutorid = tutor_id)


#crear multa valida
def test_CrearMulta():
    tutor_id = None
    perro_id = None
    multa_id = None
    try:
        tutor, tutor_id, perro, perro_id = crear_perro_de_prueba()
        multa = crear_multa_de_prueba(tutor_id, perro_id)
        resultado = multasServicio.crearMulta(multa)
        multa_id = multasRepositorio.obtenerMultas(estado = multa.estado)[-1].id
        assert resultado == {"mensaje":"multa creada exitosamente"}
    finally:
        if multa_id is not None:
            multasServicio.eliminarMulta(multa_id)
        if perro_id is not None:
            perrosServicio.eliminarPerro(perro_id)
        if tutor_id is not None:
            tutoresServicio.eliminaTutor(tutor_id)


#crear multa con relaciones inexistentes
def test_CrearMultaRelacionesInvalidas():
    multa = Multa(monto = 1, fechahora = datetime.now(), estado = "Pendiente",
                  descripcion = f"Invalida-{uuid4().hex}", perroid = -1, tutorid = -1)
    with pytest.raises(RuntimeError):
        multasServicio.crearMulta(multa)
    database.conexion.rollback()


#buscar una multa por un id
def test_BuscarMultaId():
    tutor_id = None
    perro_id = None
    multa_id = None
    try:
        tutor, tutor_id, perro, perro_id = crear_perro_de_prueba()
        multa = crear_multa_de_prueba(tutor_id, perro_id)
        multasServicio.crearMulta(multa)
        multasRepositorio.cursor.execute("SELECT id FROM multas WHERE descripcion = %s", (multa.descripcion,))
        multa_id = multasRepositorio.cursor.fetchone()["id"]
        resultado = multasServicio.buscarMultaId(multa_id)
        assert resultado.descripcion == multa.descripcion
        assert resultado.nombreperro == perro.nombreperro
        assert resultado.nombretutor == tutor.nombretutor
    finally:
        if multa_id is not None:
            multasServicio.eliminarMulta(multa_id)
        if perro_id is not None:
            perrosServicio.eliminarPerro(perro_id)
        if tutor_id is not None:
            tutoresServicio.eliminaTutor(tutor_id)


def test_BuscarMultaIdInvalido():
    assert multasServicio.buscarMultaId(-1) is None


def test_BuscarMultaIdGigante():
    id = 99999999999999999999999999999999999999999999999999999999
    assert multasServicio.buscarMultaId(id) is None


#obtener multas usando todos los filtros disponibles
def test_ObtenerMultas():
    tutor_id = None
    perro_id = None
    multa_id = None
    try:
        tutor, tutor_id, perro, perro_id = crear_perro_de_prueba()
        multa = crear_multa_de_prueba(tutor_id, perro_id)
        multasServicio.crearMulta(multa)
        multasRepositorio.cursor.execute("SELECT id FROM multas WHERE descripcion = %s", (multa.descripcion,))
        multa_id = multasRepositorio.cursor.fetchone()["id"]
        assert len(multasServicio.obtenerMultas(anio = 2026)) >= 1
        assert len(multasServicio.obtenerMultas(mes = 9)) >= 1
        assert len(multasServicio.obtenerMultas(dia = 12)) >= 1
        assert len(multasServicio.obtenerMultas(hora = 12)) >= 1
        assert len(multasServicio.obtenerMultas(estado = "Pendiente")) >= 1
    finally:
        if multa_id is not None:
            multasServicio.eliminarMulta(multa_id)
        if perro_id is not None:
            perrosServicio.eliminarPerro(perro_id)
        if tutor_id is not None:
            tutoresServicio.eliminaTutor(tutor_id)


def test_ObtenerMultasSinResultados():
    assert multasServicio.obtenerMultas(estado = f"NoExiste-{uuid4().hex}") == []


#obtener multas relacionadas con un perro y un tutor
def test_ObtenerMultasPerroYTutor():
    tutor_id = None
    perro_id = None
    multa_id = None
    try:
        tutor, tutor_id, perro, perro_id = crear_perro_de_prueba()
        multa = crear_multa_de_prueba(tutor_id, perro_id)
        multasServicio.crearMulta(multa)
        multasRepositorio.cursor.execute("SELECT id FROM multas WHERE descripcion = %s", (multa.descripcion,))
        multa_id = multasRepositorio.cursor.fetchone()["id"]
        resultado_perro = multasServicio.obtenerMultasPerro(perro_id)
        resultado_tutor = multasServicio.obtenerMultasTutor(tutor_id)
        assert len(resultado_perro) == 1
        assert len(resultado_tutor) == 1
        assert resultado_perro[0].id == multa_id
        assert resultado_tutor[0].nombreperro == perro.nombreperro
    finally:
        if multa_id is not None:
            multasServicio.eliminarMulta(multa_id)
        if perro_id is not None:
            perrosServicio.eliminarPerro(perro_id)
        if tutor_id is not None:
            tutoresServicio.eliminaTutor(tutor_id)


def test_ObtenerMultasPerroIdInvalido():
    assert multasServicio.obtenerMultasPerro(-1) == []


def test_ObtenerMultasTutorIdInvalido():
    assert multasServicio.obtenerMultasTutor(-1) == []


#editar el estado de una multa
def test_EditarEstadoMulta():
    tutor_id = None
    perro_id = None
    multa_id = None
    try:
        tutor, tutor_id, perro, perro_id = crear_perro_de_prueba()
        multa = crear_multa_de_prueba(tutor_id, perro_id)
        multasServicio.crearMulta(multa)
        multasRepositorio.cursor.execute("SELECT id FROM multas WHERE descripcion = %s", (multa.descripcion,))
        multa_id = multasRepositorio.cursor.fetchone()["id"]
        resultado = multasServicio.editarEstadoMulta(multa_id, "Pagada")
        assert resultado == {"mensaje":"multa editada exitosamente"}
        assert multasRepositorio.buscarMultaId(multa_id).estado == "Pagada"
    finally:
        if multa_id is not None:
            multasServicio.eliminarMulta(multa_id)
        if perro_id is not None:
            perrosServicio.eliminarPerro(perro_id)
        if tutor_id is not None:
            tutoresServicio.eliminaTutor(tutor_id)


def test_EditarEstadoMultaIdInvalido():
    assert multasServicio.editarEstadoMulta(-1, "Pagada") == {"mensaje":"multa editada exitosamente"}


#eliminar multas con ids validos y extremos
def test_EliminarMulta():
    tutor_id = None
    perro_id = None
    multa_id = None
    try:
        tutor, tutor_id, perro, perro_id = crear_perro_de_prueba()
        multa = crear_multa_de_prueba(tutor_id, perro_id)
        multasServicio.crearMulta(multa)
        multasRepositorio.cursor.execute("SELECT id FROM multas WHERE descripcion = %s", (multa.descripcion,))
        multa_id = multasRepositorio.cursor.fetchone()["id"]
        assert multasServicio.eliminarMulta(multa_id) == {"mensaje":"multa eliminada exitosamente"}
        multa_id = None
    finally:
        if multa_id is not None:
            multasServicio.eliminarMulta(multa_id)
        if perro_id is not None:
            perrosServicio.eliminarPerro(perro_id)
        if tutor_id is not None:
            tutoresServicio.eliminaTutor(tutor_id)


def test_EliminarMultaIdInvalido():
    assert multasServicio.eliminarMulta(-1) == {"mensaje":"multa eliminada exitosamente"}


def test_EliminarMultaIdGigante():
    id = 99999999999999999999999999999999999999999999999999999999
    assert multasServicio.eliminarMulta(id) == {"mensaje":"multa eliminada exitosamente"}