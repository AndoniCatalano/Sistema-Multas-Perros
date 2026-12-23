from fastapi import Request


def obtenerIp(request: Request | None) -> str | None:
    if request is None:
        return None
    return request.client.host if request.client else None
