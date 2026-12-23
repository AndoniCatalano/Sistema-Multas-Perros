from database import cursor, conexion, serializarOperacionBD


@serializarOperacionBD
def revocarToken(jti: str, expira: int, usuario: str) -> None:
    cursor.execute(
        "INSERT INTO tokens_revocados (jti, expira, usuario) VALUES (%s, to_timestamp(%s), %s)",
        (jti, expira, usuario),
    )
    conexion.commit()


@serializarOperacionBD
def tokenRevocado(jti: str) -> bool:
    cursor.execute("SELECT 1 FROM tokens_revocados WHERE jti = %s", (jti,))
    return cursor.fetchone() is not None


@serializarOperacionBD
def registrarAuditoria(
    usuario: str | None,
    accion: str,
    resultado: str,
    detalle: str | None = None,
    ip: str | None = None,
) -> None:
    cursor.execute(
        """
        INSERT INTO auditoria_seguridad (usuario, accion, resultado, detalle, ip)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (usuario, accion, resultado, detalle, ip),
    )
    conexion.commit()
