from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class Multa(BaseModel):

    id: Optional[int] = None
    monto:float
    fechahora: Optional[datetime] = None
    estado: str = "Pendiente"
    descripcion:str
    perroid: Optional[int] = None
    gatoid: Optional[int] = None
    tutorid:int

    @classmethod
    def modelo(cls,raw:dict):
        return cls(**raw)

    @classmethod
    def modeloLista(cls,rawLista: list[dict]):
        return [cls(**raw) for raw in rawLista]