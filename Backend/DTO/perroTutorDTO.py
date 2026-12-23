from Modelos.perros import Perro
from Modelos.tutores import Tutor

class perroTutor:
    def __init__(self, perro:Perro):
        self.id = perro.id
        self.raza = perro.raza
        self.genero = perro.genero
        self.nombreperro = perro.nombreperro
        self.edad = perro.edad
        self.tamanio = perro.tamanio
        self.foto = perro.foto
        self.color = perro.color