import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
import database
from Servicios.tutoresServicio import *

#crear tutor valido
def test_CrearTutor():
    tutor = Tutor(
        nombretutor = "Jorge",
        telefono = "232323232323",
        direccion = "calle 123",
        dni = "999999"
    )

    tutor_id = None

    try:
        resultado = crearTutor(tutor)
        tutor_id = obtenerTutores(dni = tutor.dni)[0].id
        assert resultado == {"mensaje":"Tutor creado exitosamente"}

    finally:
        if tutor_id is not None:
            eliminaTutor(tutor_id)


#si ya hay uno con su dni no deberia poderse crear otro duplicado
def test_CrearTutorDuplicado():
    tutor = Tutor(
        nombretutor = "Jorge",
        telefono = "232323232323",
        direccion = "calle 123",
        dni = "999999"
    )

    tutor_id = None
    try:
        resultado = crearTutor(tutor)
        tutor_id = obtenerTutores(dni = tutor.dni)[0].id
        assert resultado == {"mensaje":"Tutor creado exitosamente"}

        with pytest.raises(RuntimeError):
            crearTutor(tutor)
        database.conexion.rollback()

    finally:
        if tutor_id is not None:
            eliminaTutor(tutor_id)


#buscar un tutor por un id
def test_BuscarTutorId():

    tutor = Tutor(
        nombretutor = "aawawaw",
        telefono = "232323232323",
        direccion = "calle 123",
        dni = "1414111"
    )
    id = None
    try:
        crearTutor(tutor)
        id = obtenerTutores(dni = tutor.dni)[0].id
        resultado = buscarTutorId(id)
        assert resultado.nombretutor == tutor.nombretutor
        assert resultado.dni == tutor.dni

    finally:
        if id is not None:
            eliminaTutor(id)



#buscar por un id que no existe
def test_BuscarTutorIdInvalido():
    id = -1
    resultado = buscarTutorId(id)
    assert resultado is None

def test_BuscarTutorIdGigante():
    id = 99999999999999999999999999999999999999999999999999999999
    resultado = buscarTutorId(id)
    assert resultado is None


#obtener todos los tutores
def test_ObtenerTutores():
    resultado = obtenerTutores()
    assert isinstance(resultado, list)


#buscar un tutor por su dni
def test_ObtenerTutorPorDni():
    tutor = Tutor(
        nombretutor = "Carlos",
        telefono = "232323232324",
        direccion = "calle 124",
        dni = uuid4().hex[:8]
    )

    tutor_id = None

    try:
        crearTutor(tutor)
        tutor_id = obtenerTutores(dni = tutor.dni)[0].id
        resultado = obtenerTutores(dni = tutor.dni)
        assert len(resultado) == 1
        assert resultado[0].nombretutor == tutor.nombretutor
        assert resultado[0].dni == tutor.dni

    finally:
        if tutor_id is not None:
            eliminaTutor(tutor_id)


#buscar un tutor por su telefono
def test_ObtenerTutorPorTelefono():
    tutor = Tutor(
        nombretutor = "Maria",
        telefono = uuid4().hex[:12],
        direccion = "calle 125",
        dni = uuid4().hex[:8]
    )

    tutor_id = None

    try:
        crearTutor(tutor)
        tutor_id = obtenerTutores(dni = tutor.dni)[0].id
        resultado = obtenerTutores(telefono = tutor.telefono)
        assert len(resultado) == 1
        assert resultado[0].telefono == tutor.telefono

    finally:
        if tutor_id is not None:
            eliminaTutor(tutor_id)


#buscar tutores por nombre parcial
def test_ObtenerTutorPorNombre():
    tutor = Tutor(
        nombretutor = "NombreExtremo",
        telefono = "232323232325",
        direccion = "calle 126",
        dni = uuid4().hex[:8]
    )

    tutor_id = None

    try:
        crearTutor(tutor)
        tutor_id = obtenerTutores(dni = tutor.dni)[0].id
        resultado = obtenerTutores(nombre = "extremo")
        assert len(resultado) == 1
        assert resultado[0].nombretutor == tutor.nombretutor

    finally:
        if tutor_id is not None:
            eliminaTutor(tutor_id)


#buscar usando filtros sin resultados
def test_ObtenerTutorSinResultados():
    resultado_dni = obtenerTutores(dni = uuid4().hex)
    resultado_nombre = obtenerTutores(nombre = "NombreQueNoExiste")
    resultado_telefono = obtenerTutores(telefono = "")

    assert resultado_dni == []
    assert resultado_nombre == []
    assert resultado_telefono == []


#editar un tutor existente
def test_EditarTutor():
    tutor = Tutor(
        nombretutor = "Antes",
        telefono = "232323232326",
        direccion = "calle 127",
        dni = uuid4().hex[:8]
    )
    tutor_editado = Tutor(
        nombretutor = "Despues",
        telefono = "232323232327",
        direccion = "calle editada",
        dni = tutor.dni
    )

    tutor_id = None

    try:
        crearTutor(tutor)
        tutor_id = obtenerTutores(dni = tutor.dni)[0].id
        resultado = editarTutor(tutor_editado, tutor_id)
        tutor_actualizado = buscarTutorId(tutor_id)
        assert resultado == {"mensaje":"Tutor editado exitosamente"}
        assert tutor_actualizado.nombretutor == tutor_editado.nombretutor
        assert tutor_actualizado.direccion == tutor_editado.direccion

    finally:
        if tutor_id is not None:
            eliminaTutor(tutor_id)


#editar y eliminar usando ids extremos no debe romper el servicio
def test_EditarTutorIdInvalido():
    tutor = Tutor(
        nombretutor = "TutorInvalido",
        telefono = "232323232328",
        direccion = "calle 128",
        dni = uuid4().hex[:8]
    )

    resultado = editarTutor(tutor, -1)
    assert resultado == {"mensaje":"Tutor editado exitosamente"}


def test_EditarTutorIdGigante():
    tutor = Tutor(
        nombretutor = "TutorGigante",
        telefono = "232323232329",
        direccion = "calle 129",
        dni = uuid4().hex[:8]
    )

    id = 99999999999999999999999999999999999999999999999999999999
    resultado = editarTutor(tutor, id)
    assert resultado == {"mensaje":"Tutor editado exitosamente"}


def test_EliminarTutorIdInvalido():
    resultado = eliminaTutor(-1)
    assert resultado == {"mensaje":"Tutor eliminado exitosamente"}


def test_EliminarTutorIdGigante():
    id = 99999999999999999999999999999999999999999999999999999999
    resultado = eliminaTutor(id)
    assert resultado == {"mensaje":"Tutor eliminado exitosamente"}