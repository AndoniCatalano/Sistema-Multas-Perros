from Modelos.perros import Perro
from Modelos.tutores import Tutor

class perroListado:
    def __init__(self, perro:Perro, tutor:Tutor):
        self.id = perro.id
        self.raza = perro.raza
        self.genero = perro.genero
        self.nombreperro = perro.nombreperro
        self.edad = perro.edad
        self.foto = perro.foto
        self.color = perro.color
        self.nombretutor = tutor.nombretutor