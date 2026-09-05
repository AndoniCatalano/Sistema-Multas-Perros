from Modelos.tutores import Tutor

class tutorListado:
    def __init__(self, tutor:Tutor):
        self.id = tutor.id
        self.telefono = tutor.telefono
        self.direccion = tutor.direccion
        self.dni = tutor.dni
        self.nombretutor = tutor.nombretutor