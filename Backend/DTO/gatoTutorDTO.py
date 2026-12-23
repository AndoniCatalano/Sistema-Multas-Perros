from Modelos.gatos import Gato


class gatoTutor:
    def __init__(self, gato: Gato):
        self.id = gato.id
        self.raza = gato.raza
        self.genero = gato.genero
        self.nombregato = gato.nombregato
        self.edad = gato.edad
        self.tamanio = gato.tamanio
        self.foto = gato.foto
        self.color = gato.color
