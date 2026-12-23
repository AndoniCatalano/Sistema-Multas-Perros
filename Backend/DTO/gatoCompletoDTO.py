from Modelos.gatos import Gato
from Modelos.tutores import Tutor


class gatoCompleto:
    def __init__(self, gato: Gato, tutor: Tutor):
        self.id = gato.id
        self.tutorid = gato.tutorid
        self.raza = gato.raza
        self.genero = gato.genero
        self.nombregato = gato.nombregato
        self.edad = gato.edad
        self.tamanio = gato.tamanio
        self.foto = gato.foto
        self.color = gato.color
        self.nombretutor = tutor.nombretutor
        self.direccion = tutor.direccion
        self.telefono = tutor.telefono
