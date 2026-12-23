from Modelos.multas import Multa
from Modelos.perros import Perro
from Modelos.gatos import Gato
from Modelos.tutores import Tutor 

class multaCompleta:
    def __init__(self, multa:Multa, animal, tutor:Tutor):
        self.id = multa.id
        self.perroid = multa.perroid
        self.gatoid = multa.gatoid
        self.tutorid = multa.tutorid
        self.estado = multa.estado
        self.monto = multa.monto
        self.descripcion = multa.descripcion
        self.fechahora = multa.fechahora
        self.direccion = tutor.direccion
        self.telefono = tutor.telefono
        self.nombretutor = tutor.nombretutor
        self.nombreperro = getattr(animal, "nombreperro", getattr(animal, "nombregato", None))
