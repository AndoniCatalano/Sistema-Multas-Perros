from database import cursor,conexion,serializarOperacionBD
from Modelos.usuario import Usuario

@serializarOperacionBD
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

@serializarOperacionBD
def buscarUsuarioId(usuarioId: int):
    cursor.execute(
        "SELECT id, username, password_hash AS password, rol FROM usuarios WHERE id = %s",
        (usuarioId,),
    )
    usuario = cursor.fetchone()
    return Usuario.modelo(usuario) if usuario else None


@serializarOperacionBD
def obtenerUsuarios():
    sql = """
        SELECT id, username, password_hash AS password, rol
        FROM usuarios
        ORDER BY username
    """

    cursor.execute(sql)
    usuarios = cursor.fetchall()
    return [Usuario.modelo(usuario) for usuario in usuarios]

@serializarOperacionBD
def crearUsuario(username: str, password: str):
    sql = """
        INSERT INTO usuarios (rol, username, password_hash)
        VALUES (%s, %s, %s)
    """

    cursor.execute(sql, ("USUARIO", username, password))
    conexion.commit()

@serializarOperacionBD
def cambiarPassword(usuarioId: int, nuevaPassword: str):
    sql = """
    UPDATE usuarios
    SET password_hash = %s
    WHERE id = %s
    """

    cursor.execute(sql, (nuevaPassword, usuarioId))
    conexion.commit()
    return cursor.rowcount > 0

@serializarOperacionBD
def darDeBaja(usuarioId: int):
    sql = """
    DELETE FROM usuarios
    WHERE id = %s 
    """

    cursor.execute(sql, (usuarioId,))
    conexion.commit()
    return cursor.rowcount > 0
    