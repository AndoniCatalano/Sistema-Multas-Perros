from typing import Optional

from pydantic import BaseModel


class Perro(BaseModel):

    id: Optional[int] = None
    tutorid:int
    raza:str
    genero:str
    nombreperro:str
    color:str
    edad:str
    foto:str
    
    @classmethod
    def modelo(cls,raw:dict):
        return cls(**raw)

    @classmethod
    def modeloLista(cls,rawLista: list[dict]):
        return[cls(**raw) for raw in rawLista]