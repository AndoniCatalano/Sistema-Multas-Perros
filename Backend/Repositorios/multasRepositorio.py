from database import cursor, conexion, serializarOperacionBD
from Modelos.multas import Multa

@serializarOperacionBD
def buscarMultaId(id:int):
    sql = """
        SELECT *
        FROM multas
        WHERE id = %s
    """
    cursor.execute(sql,(id,))
    multa = cursor.fetchone()

    if multa is None:
        return None
    else:
        return Multa.modelo(multa)


@serializarOperacionBD
def obtenerMultas(anio: int = None, mes: int = None, dia: int = None, hora: int = None, estado: str = None):    
    sql = """
    SELECT *
    FROM multas
    """
    condiciones = []
    valores = []

    if anio is not None:
        condiciones.append("EXTRACT(YEAR FROM fechahora) = %s")
        valores.append(anio)
    if mes is not None:
        condiciones.append("EXTRACT(MONTH FROM fechahora) = %s")
        valores.append(mes)
    if dia is not None:
        condiciones.append("EXTRACT(DAY FROM fechahora) = %s")
        valores.append(dia)
    if hora is not None:
        condiciones.append("EXTRACT(HOUR FROM fechahora) = %s")
        valores.append(hora)
    if estado is not None:
        condiciones.append("estado = %s")
        valores.append(estado)

    if condiciones:
        sql += " WHERE " + " AND ".join(condiciones)

    cursor.execute(sql, tuple(valores))
    multas = cursor.fetchall()

    if multas is None:
        return None
    else:
        return Multa.modeloLista(multas)


@serializarOperacionBD
def obtenerMultasPerro(id:int):
    sql = """
    SELECT * FROM multas
    WHERE perroid = %s
    """
    cursor.execute(sql,(id,))
    multas = cursor.fetchall()
    if multas is None:
        return None
    else:
        return Multa.modeloLista(multas)


@serializarOperacionBD
def obtenerMultasGato(id:int):
    sql = """
    SELECT * FROM multas
    WHERE gatoid = %s
    """
    cursor.execute(sql,(id,))
    multas = cursor.fetchall()
    return Multa.modeloLista(multas)
    
@serializarOperacionBD
def obtenerMultasTutor(id:int):
    sql = """
    SELECT *
    FROM multas
    WHERE tutorid = %s
    """
    cursor.execute(sql,(id,))
    multas = cursor.fetchall()

    if multas is None:
        return None
    else:
        return Multa.modeloLista(multas)

@serializarOperacionBD
def crearMulta(multa:Multa):
    sql = """
    INSERT INTO multas (monto, fechahora, perroid, gatoid, tutorid, descripcion, estado)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    cursor.execute(sql,(multa.monto, multa.fechahora,multa.perroid,multa.gatoid,
                        multa.tutorid,multa.descripcion,multa.estado))
    conexion.commit()

@serializarOperacionBD
def editarEstadoMulta(estado:chr, id:int):
    sql = """
    UPDATE multas
    SET estado = %s
    WHERE id = %s
    """
    cursor.execute(sql,(estado, id))
    conexion.commit()

@serializarOperacionBD
def eliminarMulta(id:int):
    sql = """
    DELETE FROM multas
    WHERE id = %s
    """
    cursor.execute(sql,(id,))
    conexion.commit()
