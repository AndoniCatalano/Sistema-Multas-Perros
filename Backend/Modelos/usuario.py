from pydantic import BaseModel
from typing import Literal


class Usuario(BaseModel):
    id: int
    rol: Literal["ADMIN","USUARIO"] = "USUARIO"
    username: str
    password: str

    @classmethod
    def modelo(cls, raw: dict):
        return cls(**raw)
