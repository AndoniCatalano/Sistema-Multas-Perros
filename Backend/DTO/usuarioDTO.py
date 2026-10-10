from Modelos.usuario import Usuario

class usuarioDTO:
    def __init__(self, usuario: Usuario):
        self.id = usuario.id
        self.username = usuario.username
        self.rol = usuario.rol