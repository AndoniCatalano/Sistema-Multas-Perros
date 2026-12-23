import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
import database
import Repositorios.perrosRepositorio as perrosRepositorio
import Repositorios.tutoresRepositorio as tutoresRepositorio
import Servicios.perrosServicio as perrosServicio
import Servicios.tutoresServicio as tutoresServicio
from Modelos.perros import Perro
from Modelos.tutores import Tutor


def test_PerrosRechazaEdadNumericaYTamanioInvalido():
    perro = {
        "tutorid": 1,
        "raza": "Mestizo",
        "genero": "Macho",
        "nombreperro": "PerroValidacion",
        "color": "Negro",
        "edad": "Adulto",
        "tamanio": "Mediano",
        "foto": "perro.jpg",
    }

    with pytest.raises(ValueError):
        Perro(**{**perro, "edad": "3"})
    with pytest.raises(ValueError):
        Perro(**{**perro, "tamanio": "Enorme"})


#crear perro valido
def test_CrearPerro():
    tutor = Tutor(
        nombretutor = "TutorPerro",
        telefono = "232323232330",
        direccion = "calle 130",
        dni = uuid4().hex[:8]
    )
    tutor_id = None
    perro_id = None
    perro = None

    try:
        tutoresServicio.crearTutor(tutor)
        tutor_id = tutoresRepositorio.obtenerTutores(dni = tutor.dni)[0].id
        perro = Perro(
            tutorid = tutor_id,
            raza = "Mestizo",
            genero = "Macho",
            nombreperro = f"Perro-{uuid4().hex}",
            color = "Negro",
            edad = "Adulto",
            tamanio = "Mediano",
            foto = "perro.jpg"
        )
        resultado = perrosServicio.crearPerro(perro)
        perro_id = perrosRepositorio.obtenerPerros(nombre = perro.nombreperro)[0].id
        assert resultado == {"mensaje":"Perro creado exitosamente"}

    finally:
        if perro_id is not None:
            perrosServicio.eliminarPerro(perro_id)
        if tutor_id is not None:
            tutoresServicio.eliminaTutor(tutor_id)


#crear perro con un tutor que no existe
def test_CrearPerroTutorInvalido():
    perro = Perro(
        tutorid = 999999999999999999999999,
        raza = "Mestizo",
        genero = "Macho",
        nombreperro = f"PerroInvalido-{uuid4().hex}",
        color = "Negro",
        edad = "Adulto",
        tamanio = "Mediano",
        foto = "perro.jpg"
    )

    with pytest.raises(RuntimeError):
        perrosServicio.crearPerro(perro)
    database.conexion.rollback()


#buscar un perro por un id
def test_BuscarPerroId():
    tutor = Tutor(
        nombretutor = "TutorBuscarPerro",
        telefono = "232323232331",
        direccion = "calle 131",
        dni = uuid4().hex[:8]
    )
    tutor_id = None
    perro_id = None

    try:
        tutoresServicio.crearTutor(tutor)
        tutor_id = tutoresRepositorio.obtenerTutores(dni = tutor.dni)[0].id
        perro = Perro(tutorid = tutor_id, raza = "Caniche", genero = "Hembra",
                      nombreperro = f"Buscar-{uuid4().hex}", color = "Blanco",
                      edad = "Adulto", tamanio = "Pequeño", foto = "buscar.jpg")
        perrosServicio.crearPerro(perro)
        perro_id = perrosRepositorio.obtenerPerros(nombre = perro.nombreperro)[0].id
        resultado = perrosServicio.buscarPerroId(perro_id)
        assert resultado.nombreperro == perro.nombreperro
        assert resultado.nombretutor == tutor.nombretutor

    finally:
        if perro_id is not None:
            perrosServicio.eliminarPerro(perro_id)
        if tutor_id is not None:
            tutoresServicio.eliminaTutor(tutor_id)


#buscar por un id que no existe
def test_BuscarPerroIdInvalido():
    id = -1
    resultado = perrosServicio.buscarPerroId(id)
    assert resultado is None


def test_BuscarPerroIdGigante():
    id = 99999999999999999999999999999999999999999999999999999999
    resultado = perrosServicio.buscarPerroId(id)
    assert resultado is None


#obtener todos los perros
def test_ObtenerPerros():
    resultado = perrosServicio.obtenerPerros()
    assert isinstance(resultado, list)


#buscar perros usando todos los filtros disponibles
def test_ObtenerPerrosPorFiltros():
    tutor = Tutor(nombretutor = "TutorFiltros", telefono = "232323232332",
                  direccion = "calle 132", dni = uuid4().hex[:8])
    tutor_id = None
    perro_id = None

    try:
        tutoresServicio.crearTutor(tutor)
        tutor_id = tutoresRepositorio.obtenerTutores(dni = tutor.dni)[0].id
        perro = Perro(tutorid = tutor_id, raza = "Labrador", genero = "Hembra",
                      nombreperro = f"Filtro-{uuid4().hex}", color = "Dorado, Negro",
                      edad = "Cachorro", tamanio = "Grande", foto = "filtro.jpg")
        perrosServicio.crearPerro(perro)
        perro_id = perrosRepositorio.obtenerPerros(nombre = perro.nombreperro)[0].id

        assert any(
            resultado.id == perro_id
            for resultado in perrosServicio.obtenerPerros(color = "dorado")
        )
        assert any(
            resultado.id == perro_id
            for resultado in perrosServicio.obtenerPerros(color = "nEgRo")
        )
        assert any(
            resultado.id == perro_id
            for resultado in perrosServicio.obtenerPerros(color = "dorado, nEgRo")
        )
        assert len(perrosServicio.obtenerPerros(genero = "Hembra")) >= 1
        assert len(perrosServicio.obtenerPerros(nombre = perro.nombreperro)) == 1
        assert len(perrosServicio.obtenerPerros(raza = "Labrador")) >= 1
        assert len(perrosServicio.obtenerPerros(edad = "Cachorro")) >= 1
        assert len(perrosServicio.obtenerPerros(tamanio = "Grande")) >= 1
        assert perrosServicio.obtenerPerros(
            edad = "Cachorro", tamanio = "Grande"
        )[0].id == perro_id

    finally:
        if perro_id is not None:
            perrosServicio.eliminarPerro(perro_id)
        if tutor_id is not None:
            tutoresServicio.eliminaTutor(tutor_id)


def test_ObtenerPerrosSinResultados():
    resultado = perrosServicio.obtenerPerros(nombre = f"NoExiste-{uuid4().hex}")
    assert resultado == []


#obtener perros de un tutor
def test_ObtenerPerrosTutor():
    tutor = Tutor(nombretutor = "TutorRelacion", telefono = "232323232333",
                  direccion = "calle 133", dni = uuid4().hex[:8])
    tutor_id = None
    perro_id = None

    try:
        tutoresServicio.crearTutor(tutor)
        tutor_id = tutoresRepositorio.obtenerTutores(dni = tutor.dni)[0].id
        perro = Perro(tutorid = tutor_id, raza = "Beagle", genero = "Macho",
                      nombreperro = f"Relacion-{uuid4().hex}", color = "Tricolor",
                      edad = "Adulto", tamanio = "Mediano", foto = "relacion.jpg")
        perrosServicio.crearPerro(perro)
        perro_id = perrosRepositorio.obtenerPerros(nombre = perro.nombreperro)[0].id
        resultado = perrosServicio.obtenerPerrosTutor(tutor_id)
        assert len(resultado) == 1
        assert resultado[0].nombreperro == perro.nombreperro

    finally:
        if perro_id is not None:
            perrosServicio.eliminarPerro(perro_id)
        if tutor_id is not None:
            tutoresServicio.eliminaTutor(tutor_id)


def test_ObtenerPerrosTutorInvalido():
    assert perrosServicio.obtenerPerrosTutor(-1) == []


def test_ObtenerPerrosTutorGigante():
    id = 99999999999999999999999999999999999999999999999999999999
    assert perrosServicio.obtenerPerrosTutor(id) == []


#editar un perro existente
def test_EditarPerro():
    tutor = Tutor(nombretutor = "TutorEditarPerro", telefono = "232323232334",
                  direccion = "calle 134", dni = uuid4().hex[:8])
    tutor_id = None
    perro_id = None

    try:
        tutoresServicio.crearTutor(tutor)
        tutor_id = tutoresRepositorio.obtenerTutores(dni = tutor.dni)[0].id
        perro = Perro(tutorid = tutor_id, raza = "Boxer", genero = "Macho",
                      nombreperro = f"Editar-{uuid4().hex}", color = "Cafe",
                      edad = "Adulto", tamanio = "Mediano", foto = "editar.jpg")
        perrosServicio.crearPerro(perro)
        perro_id = perrosRepositorio.obtenerPerros(nombre = perro.nombreperro)[0].id
        perro_editado = Perro(tutorid = tutor_id, raza = "Boxer", genero = "Macho",
                              nombreperro = perro.nombreperro, color = "Blanco",
                              edad = "Anciano", tamanio = "Grande", foto = "editado.jpg")
        resultado = perrosServicio.editarPerro(perro_editado, perro_id)
        actualizado = perrosRepositorio.buscarPerroId(perro_id)
        assert resultado == {"mensaje":"Perro editado exitosamente"}
        assert actualizado.color == "Blanco"
        assert actualizado.edad == "Anciano"
        assert actualizado.tamanio == "Grande"

    finally:
        if perro_id is not None:
            perrosServicio.eliminarPerro(perro_id)
        if tutor_id is not None:
            tutoresServicio.eliminaTutor(tutor_id)


def test_EditarPerroIdInvalido():
    perro = Perro(tutorid = 1, raza = "Mestizo", genero = "Macho",
                  nombreperro = "EditarInvalido", color = "Negro",
                  edad = "Cachorro", tamanio = "Pequeño", foto = "foto.jpg")
    assert perrosServicio.editarPerro(perro, -1) == {"mensaje":"Perro editado exitosamente"}
    database.conexion.rollback()


#eliminar perros con ids extremos
def test_EliminarPerroIdInvalido():
    assert perrosServicio.eliminarPerro(-1) == {"mensaje":"Perro eliminado exitosamente"}


def test_EliminarPerroIdGigante():
    id = 99999999999999999999999999999999999999999999999999999999
    assert perrosServicio.eliminarPerro(id) == {"mensaje":"Perro eliminado exitosamente"}