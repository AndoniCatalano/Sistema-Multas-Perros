from typing import Literal, Optional

from pydantic import BaseModel

EtapaEdadGato = Literal["Cachorro", "Adulto", "Anciano"]
TamanioGato = Literal["Pequeño", "Mediano", "Grande"]


class Gato(BaseModel):
    id: Optional[int] = None
    tutorid: int
    raza: str
    genero: str
    nombregato: str
    color: str
    edad: EtapaEdadGato
    tamanio: TamanioGato
    foto: str

    @classmethod
    def modelo(cls, raw: dict):
        return cls(**raw)

    @classmethod
    def modeloLista(cls, rawLista: list[dict]):
        return [cls(**raw) for raw in rawLista]
