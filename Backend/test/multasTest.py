import sys
import uuid
from datetime import datetime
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
        from Controladores import multasControlador as controlador
        from Modelos.multas import Multa
        from Modelos.perros import Perro
        from Modelos.tutores import Tutor
        import Repositorios.multasRepositorio as repositorio
        import Repositorios.perrosRepositorio as repositorio_perros
        import Repositorios.tutoresRepositorio as repositorio_tutores
        import Servicios.multasServicio as servicio
    except Exception as error:
        print(f"[ERROR] No se pudo cargar el backend: {type(error).__name__}: {error}")
        return

    identificador = uuid.uuid4().hex[:8]
    tutor = Tutor(
        nombretutor=f"Tutor Multa E2E {identificador}",
        telefono="2234222222",
        direccion="Direccion Multa E2E 789",
        dni=f"7{identificador}",
    )
    tutor_id = None
    perro_id = None
    multa_id = None
    multa_ids = []

    try:
        probar("Repositorio crear tutor de prueba", repositorio_tutores.crearTutor, tutor)
        tutores = probar("Repositorio buscar tutor de prueba", repositorio_tutores.obtenerTutores, dni=tutor.dni) or []
        if tutores:
            tutor_id = tutores[0].id
        if tutor_id is None:
            print("[ERROR] No se obtuvo el tutor de prueba; se omiten operaciones de multas")
            return

        perro = Perro(
            tutorid=tutor_id,
            raza="Raza Multa E2E",
            genero="Hembra",
            nombreperro=f"Perro Multa E2E {identificador}",
            color="Color Multa E2E",
            edad="5",
            foto="multa-e2e.jpg",
        )
        probar("Repositorio crear perro de prueba", repositorio_perros.crearPerro, perro)
        perros = probar("Repositorio listar perro de prueba", repositorio_perros.obtenerPerrosTutor, tutor_id) or []
        for candidato in perros:
            if candidato.nombreperro == perro.nombreperro:
                perro_id = candidato.id
                break
        if perro_id is None:
            print("[ERROR] No se obtuvo el perro de prueba; se omiten operaciones de multas")
            return

        multa = Multa(
            monto=12345.67,
            fechahora=datetime.now(),
            estado="Pendiente",
            descripcion=f"Descripcion multa E2E {identificador}",
            perroid=perro_id,
            tutorid=tutor_id,
        )
        probar("Controlador crear multa", controlador.crearMulta, multa)
        multas = probar("Repositorio listar multas por perro", repositorio.obtenerMultasPerro, perro_id) or []
        for candidato in multas:
            if candidato.descripcion == multa.descripcion:
                multa_id = candidato.id
                multa_ids.append(multa_id)
                break
        if multa_id is None:
            print("[ERROR] No se obtuvo el id de la multa creada; se omiten operaciones dependientes")
            return

        probar("Repositorio buscar multa", repositorio.buscarMultaId, multa_id)
        probar("Servicio buscar multa", servicio.buscarMultaId, multa_id)
        probar("Controlador buscar multa", controlador.buscarMultaId, multa_id)
        probar("Servicio listar multas", servicio.obtenerMultas, None, None, None, None, "Pendiente")
        probar("Controlador listar multas por perro", controlador.obtenerMultasPerro, perro_id)
        probar("Controlador listar multas por tutor", controlador.obtenerMultasTutor, tutor_id)
        probar("Servicio editar estado de multa", servicio.editarEstadoMulta, multa_id, "Pagada")
        probar("Controlador editar estado de multa", controlador.editarEstadoMulta, multa_id, "Pagada")

        print("--- CASOS DE AGREGACION MULTAS ---")
        multas_adicionales = [
            Multa(
                monto=1.0,
                fechahora=datetime.now(),
                estado="Pendiente",
                descripcion=f"Multa Adicional A {identificador}",
                perroid=perro_id,
                tutorid=tutor_id,
            ),
            Multa(
                monto=999999.99,
                fechahora=datetime.now(),
                estado="Pagada",
                descripcion=f"Multa Adicional B {identificador}",
                perroid=perro_id,
                tutorid=tutor_id,
            ),
        ]
        for multa_adicional in multas_adicionales:
            probar("Agregacion correcta: crear multa", controlador.crearMulta, multa_adicional)
            encontrados = probar(
                "Agregacion correcta: recuperar multa",
                repositorio.obtenerMultasPerro,
                perro_id,
            ) or []
            for encontrado in encontrados:
                if encontrado.descripcion == multa_adicional.descripcion:
                    multa_ids.append(encontrado.id)
                    break

        probar(
            "Agregacion incorrecta: multa sin estado",
            lambda: controlador.crearMulta(
                Multa(
                    monto=100.0,
                    fechahora=datetime.now(),
                    descripcion=f"Multa Invalida {identificador}",
                    perroid=perro_id,
                    tutorid=tutor_id,
                )
            ),
        )

        print("--- LIMIT TESTING MULTAS ---")
        probar("Limite multa: buscar id cero", servicio.buscarMultaId, 0)
        probar("Limite multa: fecha con valores cero", servicio.obtenerMultas, 0, 0, 0, 0, None)
        probar("Limite multa: estado de 255 caracteres", servicio.obtenerMultas, None, None, None, None, "E" * 255)
    finally:
        for id_multa in reversed(list(dict.fromkeys(multa_ids))):
            probar("Repositorio eliminar multa", repositorio.eliminarMulta, id_multa)
        if perro_id is not None:
            probar("Repositorio eliminar perro de prueba", repositorio_perros.eliminarPerro, perro_id)
        if tutor_id is not None:
            probar("Repositorio eliminar tutor de prueba", repositorio_tutores.eliminaTutor, tutor_id)


if __name__ == "__main__":
    ejecutar()