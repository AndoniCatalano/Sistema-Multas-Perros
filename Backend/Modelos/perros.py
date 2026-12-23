from typing import Literal, Optional

from pydantic import BaseModel

EtapaEdad = Literal["Cachorro", "Adulto", "Anciano"]
TamanioPerro = Literal["Pequeño", "Mediano", "Grande"]


class Perro(BaseModel):

    id: Optional[int] = None
    tutorid:int
    raza:str
    genero:str
    nombreperro:str
    color:str
    edad:EtapaEdad
    tamanio:TamanioPerro
    foto:str
    
    @classmethod
    def modelo(cls,raw:dict):
        return cls(**raw)

    @classmethod
    def modeloLista(cls,rawLista: list[dict]):
        return[cls(**raw) for raw in rawLista]