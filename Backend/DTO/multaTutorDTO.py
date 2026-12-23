from Modelos.multas import Multa

class multaTutor:
    def __init__(self, multa:Multa, animal):
        self.id = multa.id
        self.monto = multa.monto
        self. fechahora = multa.fechahora
        self.nombreperro = getattr(animal, "nombreperro", getattr(animal, "nombregato", None))
        self.descripcion = multa.descripcion
        self.estado = multa.estado