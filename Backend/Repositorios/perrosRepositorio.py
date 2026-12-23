from database import cursor, conexion, serializarOperacionBD
from Modelos.perros import Perro

@serializarOperacionBD
def buscarPerroId(id:int):
    sql = """
    SELECT *
    FROM perros
    WHERE id = %s
    """
    cursor.execute(sql,(id,))
    perro = cursor.fetchone()
    if perro is None:
        return None
    else:
        return Perro.modelo(perro)

@serializarOperacionBD
def obtenerPerros(
    color: str = None,
    genero: str = None,
    nombre: str = None,
    raza: str = None,
    edad: str = None,
    tamanio: str = None,
):
    sql = """
    SELECT *
    FROM perros 
    """
    condiciones = []
    valores = []

    if color:
        condiciones.append("color ILIKE %s")
        valores.append(f"%{color}%")
    if genero:
        condiciones.append("genero = %s")
        valores.append(genero)
    if nombre:
        condiciones.append("nombreperro ILIKE %s")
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

    cursor.execute(sql,tuple(valores))
    perros = cursor.fetchall()
    return Perro.modeloLista(perros)

@serializarOperacionBD
def obtenerPerrosTutor(id:int):
    sql = """
    SELECT * FROM perros
    WHERE tutorid = %s
    """
    cursor.execute(sql,(id,))
    perros = cursor.fetchall()
    return Perro.modeloLista(perros)

@serializarOperacionBD
def crearPerro(perro:Perro):
    sql = """
    INSERT INTO perros (raza, genero, nombreperro, color, edad, tamanio, foto, tutorid)
     VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """
    cursor.execute(sql,(perro.raza, perro.genero, perro.nombreperro, perro.color, perro.edad, perro.tamanio, perro.foto, perro.tutorid))
    conexion.commit()

@serializarOperacionBD
def editarPerro(perro:Perro, id:int):
    sql = """
    UPDATE perros 
    SET raza = %s, 
        genero = %s,
        nombreperro = %s,
        color = %s,
        edad = %s, 
        tamanio = %s,
        foto = %s, 
        tutorid = %s
    WHERE id = %s
    """
    cursor.execute(sql,(perro.raza, perro.genero, perro.nombreperro, perro.color, perro.edad, perro.tamanio, perro.foto, perro.tutorid,id))
    conexion.commit()

@serializarOperacionBD
def eliminarPerro(id:int):
    sql = """
    DELETE FROM perros
    WHERE id = %s
    """
    cursor.execute(sql,(id,))
    conexion.commit()