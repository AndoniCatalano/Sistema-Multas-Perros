import logging
import Repositorios.gatosRepositorio as repoGatos
from Modelos.gatos import Gato

logging.basicConfig(level=logging.INFO)


def cargar_gatos():
    try:
        gatos = [
            Gato(id=1, nombregato="Milo", raza="Mestizo", genero="Macho", edad="Adulto", tamanio="Mediano", color="Gris", foto="milo.jpg", tutorid=1),
            Gato(id=2, nombregato="Luna", raza="Criollo", genero="Hembra", edad="Adulto", tamanio="Pequeño", color="Negro", foto="luna.jpg", tutorid=2),
            Gato(id=3, nombregato="Oliver", raza="Siames", genero="Macho", edad="Cachorro", tamanio="Pequeño", color="Crema", foto="oliver.jpg", tutorid=3),
            Gato(id=4, nombregato="Nala", raza="Mestizo", genero="Hembra", edad="Adulto", tamanio="Mediano", color="Gris", foto="nala.jpg", tutorid=4),
            Gato(id=5, nombregato="Coco", raza="Criollo", genero="Macho", edad="Anciano", tamanio="Mediano", color="Blanco", foto="coco.jpg", tutorid=5),
        ]

        for gato in gatos:
            repoGatos.crearGato(gato)
        logging.info("Gatos cargados exitosamente")
    except Exception as error:
        logging.error(f"Error al cargar gatos: {str(error)}")
        raise


if __name__ == "__main__":
    cargar_gatos()
