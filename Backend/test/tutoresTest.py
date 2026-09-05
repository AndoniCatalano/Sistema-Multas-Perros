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
        from Controladores import tutoresControlador as controlador
        from Modelos.tutores import Tutor
        import Repositorios.tutoresRepositorio as repositorio
        import Servicios.tutoresServicio as servicio
    except Exception as error:
        print(f"[ERROR] No se pudo cargar el backend: {type(error).__name__}: {error}")
        return

    identificador = uuid.uuid4().hex[:8]
    dni = f"9{identificador}"
    tutor = Tutor(
        nombretutor=f"Tutor E2E {identificador}",
        telefono="2234000000",
        direccion="Direccion E2E 123",
        dni=dni,
    )
    tutor_id = None
    tutor_ids = []

    try:
        probar("Controlador crear tutor", controlador.crearTutor, tutor)
        tutores = probar("Repositorio buscar tutor por DNI", repositorio.obtenerTutores, dni=dni) or []
        if tutores:
            tutor_id = tutores[0].id
            tutor_ids.append(tutor_id)

        if tutor_id is None:
            print("[ERROR] No se obtuvo el id del tutor creado; se omiten operaciones dependientes")
            return

        probar("Servicio buscar tutor", servicio.buscarTutorId, tutor_id)
        probar("Controlador buscar tutor", controlador.buscarTutorId, tutor_id)
        probar("Servicio listar tutores", servicio.obtenerTutores, None, f"Tutor E2E {identificador}", None)
        probar("Repositorio buscar tutor por id", repositorio.buscarTutorId, tutor_id)

        tutor_editado = Tutor(
            nombretutor=f"Tutor E2E Editado {identificador}",
            telefono=tutor.telefono,
            direccion=tutor.direccion,
            dni=tutor.dni,
        )
        probar("Servicio editar tutor", servicio.editarTutor, tutor_editado, tutor_id)
        probar("Controlador editar tutor", controlador.editarTutor, tutor_editado, tutor_id)

        print("--- CASOS DE AGREGACION TUTORES ---")
        tutores_adicionales = [
            Tutor(
                nombretutor=f"Tutor Adicional A {identificador}",
                telefono="2234333333",
                direccion="Direccion Adicional A",
                dni=f"6{identificador}1",
            ),
            Tutor(
                nombretutor=f"Tutor Adicional B {identificador}",
                telefono="2234444444",
                direccion="Direccion Adicional B",
                dni=f"5{identificador}2",
            ),
        ]
        for tutor_adicional in tutores_adicionales:
            probar("Agregacion correcta: crear tutor", controlador.crearTutor, tutor_adicional)
            encontrados = probar(
                "Agregacion correcta: recuperar tutor",
                repositorio.obtenerTutores,
                dni=tutor_adicional.dni,
            ) or []
            if encontrados:
                tutor_ids.append(encontrados[0].id)

        probar(
            "Agregacion incorrecta: tutor sin DNI",
            lambda: controlador.crearTutor(
                Tutor(
                    nombretutor=f"Tutor Invalido {identificador}",
                    telefono="2234555555",
                    direccion="Direccion Invalida",
                )
            ),
        )

        print("--- LIMIT TESTING TUTORES ---")
        probar("Limite tutor: buscar id cero", servicio.buscarTutorId, 0)
        probar("Limite tutor: DNI vacio", repositorio.obtenerTutores, dni="")
        probar("Limite tutor: nombre de 255 caracteres", servicio.obtenerTutores, None, "T" * 255, None)
    finally:
        for id_tutor in reversed(list(dict.fromkeys(tutor_ids))):
            probar("Repositorio eliminar tutor", repositorio.eliminaTutor, id_tutor)


if __name__ == "__main__":
    ejecutar()