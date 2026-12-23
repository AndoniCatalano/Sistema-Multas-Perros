from io import BytesIO
import logging

from PIL import Image, ImageDraw

import database
from Servicios.perrosServicio import guardarFoto, eliminarFoto


logging.basicConfig(level=logging.INFO)

DATOS_PRUEBA = [
    {
        "tutor": ("Alberto Gomez", "2234001122", "Colón 1234", "24555666"),
        "perro": ("Zeus", "Pitbull", "Macho", "Adulto", "Grande", "Marrón, Blanco", "#76513d", "#e9c69b"),
    },
    {
        "tutor": ("Claudia Martínez", "2235334455", "Mitre 567", "27888999"),
        "perro": ("Kira", "Rottweiler", "Hembra", "Adulto", "Grande", "Negro, Canela", "#343638", "#d3a16f"),
    },
    {
        "tutor": ("Gastón Ramirez", "2236778899", "Salta 890", "31222333"),
        "perro": ("Tyson", "Dogo Argentino", "Macho", "Adulto", "Grande", "Blanco", "#eee9dd", "#c8bca9"),
    },
    {
        "tutor": ("Patricia Sosa", None, "Libertad 1500", "34111222"),
        "perro": ("Simba", "Ovejero Alemán", "Macho", "Cachorro", "Mediano", "Canela, Negro", "#bb8050", "#3d3029"),
    },
    {
        "tutor": ("Marcos Benítez", "2237889900", "Constitución 3200", "29444555"),
        "perro": ("Negra", "Mestizo", "Hembra", "Anciano", "Pequeño", "Negro", "#48424a", "#d7c4ae"),
    },
]


def crear_retrato(color_pelaje: str, color_hocico: str) -> bytes:
    """Genera una ilustración propia para usar como imagen de prueba."""
    imagen = Image.new("RGB", (960, 720), "#e8eee8")
    dibujo = ImageDraw.Draw(imagen)
    dibujo.ellipse((95, 55, 865, 825), fill="#d7e2d8")
    dibujo.ellipse((205, 410, 755, 890), fill=color_pelaje)
    dibujo.polygon([(258, 280), (180, 85), (435, 225)], fill=color_pelaje)
    dibujo.polygon([(702, 280), (780, 85), (525, 225)], fill=color_pelaje)
    dibujo.ellipse((230, 145, 730, 640), fill=color_pelaje)
    dibujo.ellipse((330, 335, 405, 410), fill="#242424")
    dibujo.ellipse((555, 335, 630, 410), fill="#242424")
    dibujo.ellipse((355, 360, 378, 383), fill="#ffffff")
    dibujo.ellipse((580, 360, 603, 383), fill="#ffffff")
    dibujo.ellipse((345, 430, 615, 600), fill=color_hocico)
    dibujo.ellipse((435, 438, 525, 500), fill="#292522")
    dibujo.line((480, 495, 480, 545), fill="#292522", width=12)
    dibujo.arc((420, 510, 485, 580), 0, 150, fill="#292522", width=8)
    dibujo.arc((475, 510, 540, 580), 30, 180, fill="#292522", width=8)
    dibujo.rounded_rectangle((255, 612, 705, 690), radius=24, fill="#315e49")

    salida = BytesIO()
    imagen.save(salida, format="JPEG", quality=82, optimize=True, progressive=True)
    return salida.getvalue()


def cargar_datos_prueba() -> tuple[int, int]:
    fotos_creadas = []
    tutores_creados = 0
    perros_creados = 0

    try:
        for dato in DATOS_PRUEBA:
            nombre, telefono, direccion, dni = dato["tutor"]
            cursor = database.cursor
            cursor.execute("SELECT id FROM tutores WHERE dni = %s", (dni,))
            tutor = cursor.fetchone()

            if tutor:
                tutor_id = tutor["id"]
            else:
                cursor.execute(
                    """
                    INSERT INTO tutores (nombretutor, telefono, direccion, dni)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                    """,
                    (nombre, telefono, direccion, dni),
                )
                tutor_id = cursor.fetchone()["id"]
                tutores_creados += 1

            nombre_perro, raza, genero, edad, tamanio, color, pelaje, hocico = dato["perro"]
            cursor.execute(
                """
                SELECT id FROM perros
                WHERE tutorid = %s AND nombreperro = %s
                """,
                (tutor_id, nombre_perro),
            )
            perro_existente = cursor.fetchone()
            if perro_existente:
                cursor.execute(
                    "UPDATE perros SET edad = %s, tamanio = %s WHERE id = %s",
                    (edad, tamanio, perro_existente["id"]),
                )
                continue

            foto = guardarFoto(crear_retrato(pelaje, hocico))
            fotos_creadas.append(foto)
            cursor.execute(
                """
                INSERT INTO perros
                    (raza, genero, nombreperro, color, edad, tamanio, foto, tutorid)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (raza, genero, nombre_perro, color, edad, tamanio, foto, tutor_id),
            )
            perros_creados += 1

        database.conexion.commit()
    except Exception:
        database.conexion.rollback()
        for foto in fotos_creadas:
            eliminarFoto(foto)
        raise

    logging.info(
        "Datos de prueba cargados: %s tutores y %s perros nuevos.",
        tutores_creados,
        perros_creados,
    )
    return tutores_creados, perros_creados


if __name__ == "__main__":
    cargar_datos_prueba()
