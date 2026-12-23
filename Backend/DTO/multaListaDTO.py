from Modelos.multas import Multa
from Modelos.tutores import Tutor 

class multaLista:
    def __init__(self, multa:Multa, tutor:Tutor):
        self.id = multa.id
        self.perroid = multa.perroid
        self.tutorid = multa.tutorid
        self.monto = multa.monto
        self.fechahora = multa.fechahora
        self.estado = multa.estado
        self.nombretutor = tutor.nombretutor