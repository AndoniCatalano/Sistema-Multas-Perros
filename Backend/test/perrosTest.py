import sys
import uuid
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))


def probar(nombre, funcion, *args, **kwargs):
    try:
        resultado = funcion(*args, **kwargs)
        print(f"[OK] {nombre}: {resultado}")
        return resultado
    except Exception as error:
        print(f"[ERROR] {nombre}: {type(error).__name__}: {error}")
        try:
            from database import conexion
            conexion.rollback()
        except Exception:
            pass
        return None


def ejecutar():
    try:
        from Controladores import perrosControlador as controlador
        from Modelos.perros import Perro
        from Modelos.tutores import Tutor
        import Repositorios.perrosRepositorio as repositorio
        import Repositorios.tutoresRepositorio as repositorio_tutores
        import Servicios.perrosServicio as servicio
    except Exception as error:
        print(f"[ERROR] No se pudo cargar el backend: {type(error).__name__}: {error}")
        return

    identificador = uuid.uuid4().hex[:8]
    tutor = Tutor(
        nombretutor=f"Tutor Perro E2E {identificador}",
        telefono="2234111111",
        direccion="Direccion Perro E2E 456",
        dni=f"8{identificador}",
    )
    tutor_id = None
    perro_id = None

    try:
        probar("Repositorio crear tutor de prueba", repositorio_tutores.crearTutor, tutor)
        tutores = probar("Repositorio buscar tutor de prueba", repositorio_tutores.obtenerTutores, dni=tutor.dni) or []
        if tutores:
            tutor_id = tutores[0].id
        if tutor_id is None:
            print("[ERROR] No se obtuvo el tutor de prueba; se omiten operaciones de perros")
            return

        perro = Perro(
            tutorid=tutor_id,
            raza="Raza E2E",
            genero="Macho",
            nombreperro=f"Perro E2E {identificador}",
            color="Color E2E",
            edad="4",
            foto="e2e.jpg",
        )
        probar("Controlador crear perro", controlador.crearPerro, perro)
        perros = probar("Repositorio listar perros por tutor", repositorio.obtenerPerrosTutor, tutor_id) or []
        for candidato in perros:
            if candidato.nombreperro == perro.nombreperro:
                perro_id = candidato.id
                break

        if perro_id is None:
            print("[ERROR] No se obtuvo el id del perro creado; se omiten operaciones dependientes")
            return

        probar("Repositorio buscar perro", repositorio.buscarPerroId, perro_id)
        probar("Servicio buscar perro", servicio.buscarPerroId, perro_id)
        probar("Controlador buscar perro", controlador.buscarPerroId, perro_id)
        probar("Servicio listar perros", servicio.obtenerPerros, "Color E2E", "Macho", None, "Raza E2E")
        probar("Controlador listar perros del tutor", controlador.obtenerPerrosTutor, tutor_id)

        perro_editado = Perro(
            id=perro.id,
            tutorid=perro.tutorid,
            raza=perro.raza,
            genero=perro.genero,
            nombreperro=f"Perro Editado {identificador}",
            color=perro.color,
            edad=perro.edad,
            foto=perro.foto,
        )
        probar("Servicio editar perro", servicio.editarPerro, perro_editado, perro_id)
        probar("Controlador editar perro", controlador.editarPerro, perro_editado, perro_id)

        print("--- LIMIT TESTING PERROS ---")
        probar("Limite perro: buscar id cero", servicio.buscarPerroId, 0)
        probar("Limite perro: filtros vacios", servicio.obtenerPerros, "", "", "", "")
        probar("Limite perro: nombre de 255 caracteres", servicio.obtenerPerros, None, None, "P" * 255, None)
    finally:
        if perro_id is not None:
            probar("Repositorio eliminar perro", repositorio.eliminarPerro, perro_id)
        if tutor_id is not None:
            probar("Repositorio eliminar tutor de prueba", repositorio_tutores.eliminaTutor, tutor_id)


if __name__ == "__main__":
    ejecutar()