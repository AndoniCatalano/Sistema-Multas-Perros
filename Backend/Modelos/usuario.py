from pydantic import BaseModel
from typing import Literal


class Usuario(BaseModel):
    id: int
    rol: Literal["ADMIN","USUARIO"] = "USUARIO"
    username: str
    password: str
    activo: bool = True
