from database import cursor, conexion, serializarOperacionBD
from Modelos.gatos import Gato


@serializarOperacionBD
def buscarGatoId(id: int):
    cursor.execute("SELECT * FROM gatos WHERE id = %s", (id,))
    gato = cursor.fetchone()
    return Gato.modelo(gato) if gato else None


@serializarOperacionBD
def obtenerGatos(
    color: str = None,
    genero: str = None,
    nombre: str = None,
    raza: str = None,
    edad: str = None,
    tamanio: str = None,
):
    sql = "SELECT * FROM gatos"
    condiciones = []
    valores = []

    if color:
        condiciones.append("color ILIKE %s")
        valores.append(f"%{color}%")
    if genero:
        condiciones.append("genero = %s")
        valores.append(genero)
    if nombre:
        condiciones.append("nombregato ILIKE %s")
        valores.append(f"%{nombre}%")
    if raza:
        condiciones.append("raza ILIKE %s")
        valores.append(f"%{raza}%")
    if edad:
        condiciones.append("edad = %s")
        valores.append(edad)
    if tamanio:
        condiciones.append("tamanio = %s")
        valores.append(tamanio)

    if condiciones:
        sql += " WHERE " + " AND ".join(condiciones)

    cursor.execute(sql, tuple(valores))
    gatos = cursor.fetchall()
    return Gato.modeloLista(gatos)


@serializarOperacionBD
def obtenerGatosTutor(id: int):
    cursor.execute("SELECT * FROM gatos WHERE tutorid = %s", (id,))
    return Gato.modeloLista(cursor.fetchall())


@serializarOperacionBD
def crearGato(gato: Gato):
    sql = """
    INSERT INTO gatos (raza, genero, nombregato, color, edad, tamanio, foto, tutorid)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    cursor.execute(sql, (gato.raza, gato.genero, gato.nombregato, gato.color,
                         gato.edad, gato.tamanio, gato.foto, gato.tutorid))
    conexion.commit()


@serializarOperacionBD
def editarGato(gato: Gato, id: int):
    sql = """
    UPDATE gatos
    SET raza = %s, genero = %s, nombregato = %s, color = %s,
        edad = %s, tamanio = %s, foto = %s, tutorid = %s
    WHERE id = %s
    """
    cursor.execute(sql, (gato.raza, gato.genero, gato.nombregato, gato.color,
                         gato.edad, gato.tamanio, gato.foto, gato.tutorid, id))
    conexion.commit()


@serializarOperacionBD
def eliminarGato(id: int):
    cursor.execute("DELETE FROM gatos WHERE id = %s", (id,))
    conexion.commit()
