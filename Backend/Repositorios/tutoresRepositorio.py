from Modelos.tutores import Tutor
from database import cursor, conexion

def buscarTutorId(id:int):
    sql = """
    SELECT * FROM tutores
    WHERE id = %s
    """
    cursor.execute (sql,(id,))
    tutor = cursor.fetchone()
    if tutor is None:
        return None
    else:
        return Tutor.modelo(tutor)

def obtenerTutores(dni: str = None, nombre: str = None, telefono: str = None):
    sql = "SELECT * FROM tutores"

    if dni is not None:
        sql += " WHERE dni = %s"
        cursor.execute(sql, (dni,))
        tutor = cursor.fetchone()
        return [Tutor.modelo(tutor)] if tutor else []
    elif telefono is not None:
        sql += " WHERE telefono = %s"
        cursor.execute(sql, (telefono,))
        tutor = cursor.fetchone()
        return [Tutor.modelo(tutor)] if tutor else []
    elif nombre is not None:
        sql += " WHERE nombretutor LIKE %s"
        cursor.execute(sql, (f"%{nombre}%",))
        tutores = cursor.fetchall()
        return Tutor.modeloLista(tutores)
    else:
        cursor.execute(sql)
        tutores = cursor.fetchall()
        return Tutor.modeloLista(tutores)

def crearTutor(tutor:Tutor):
    sql = """
    INSERT INTO tutores (nombretutor, telefono, direccion, dni)
    VALUES (%s, %s, %s, %s)
    RETURNING id;
    """
    cursor.execute(sql,(tutor.nombretutor, tutor.telefono, tutor.direccion, tutor.dni))
    conexion.commit()

def editarTutor(tutor:Tutor, id:int):
    sql = """
    UPDATE tutores
    SET nombretutor = %s,
        telefono = %s,
        direccion = %s,
        dni = %s
    WHERE id = %s
    """
    cursor.execute(sql,(tutor.nombretutor, tutor.telefono, tutor.direccion, tutor.dni, id))
    conexion.commit()

def eliminaTutor(id:int):
    sql = """
    DELETE FROM tutores
    WHERE id = %s
    """
    cursor.execute(sql,(id,))
    conexion.commit()