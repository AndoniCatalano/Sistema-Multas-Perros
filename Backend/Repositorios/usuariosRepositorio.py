from database import cursor,conexion
from Modelos.usuario import Usuario

def buscarUsuarioUsername(username:str):
    sql ="""
        SELECT id, username, password_hash AS password, rol
        FROM usuarios
        WHERE username = %s
    """

    cursor.execute(sql,(username,))
    usuario = cursor.fetchone()

    if usuario is None:
        return None
    
    return Usuario.modelo(usuario)

def crearUsuario(username: str, password: str):
    sql = """
        INSERT INTO usuarios (rol, username, password_hash)
        VALUES (%s, %s, %s)
    """

    cursor.execute(sql, ("USUARIO", username, password))
    conexion.commit()

def cambiarPassword(usuarioId: int, nuevaPassword: str):
    sql = """
    UPDATE usuarios
    SET password_hash = %s
    WHERE id = %s
    """

    cursor.execute(sql, (nuevaPassword, usuarioId))
    conexion.commit()
    return cursor.rowcount > 0

def darDeBaja(usuarioId: int):
    sql = """
    DELETE FROM usuarios
    WHERE id = %s 
    """

    cursor.execute(sql, (usuarioId,))
    conexion.commit()
    return cursor.rowcount > 0
    