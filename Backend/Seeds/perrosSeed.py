# seeders_perros.py
import logging
import Repositorios.perrosRepositorio as repoPerros
from Modelos.perros import Perro

logging.basicConfig(level=logging.INFO)

def cargar_perros():
    try:
        perros = [
            Perro(id=1, nombreperro="Zeus", raza="Pitbull", genero="Macho", edad="Adulto", tamanio="Grande", color="Marrón", foto="zeus.jpg", tutorid=1),
            Perro(id=2, nombreperro="Kira", raza="Rottweiler", genero="Hembra", edad="Adulto", tamanio="Grande", color="Negro", foto="kira.jpg", tutorid=2),
            Perro(id=3, nombreperro="Tyson", raza="Dogo Argentino", genero="Macho", edad="Adulto", tamanio="Grande", color="Blanco", foto="tyson.jpg", tutorid=3),
            Perro(id=4, nombreperro="Simba", raza="Ovejero Alemán", genero="Macho", edad="Cachorro", tamanio="Mediano", color="Fuego", foto="simba.jpg", tutorid=4),
            Perro(id=5, nombreperro="Negra", raza="Mestizo", genero="Hembra", edad="Anciano", tamanio="Pequeño", color="Negro", foto="negra.jpg", tutorid=5)
        ]

        for perro in perros:
            repoPerros.crearPerro(perro)
        
        logging.info("¡Perros cargados exitosamente!")

    except Exception as e:
        logging.error(f"Error al cargar perros: {str(e)}")
        raise e

if __name__ == "__main__":
    cargar_perros()