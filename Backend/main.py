import os
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from Controladores import multasControlador, tutoresControlador, perrosControlador, gatosControlador, usuariosControlador
from Servicios.perrosServicio import PUBLIC_DIR

from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from seguridad import limiter

PUBLIC_DIR.mkdir(parents=True, exist_ok=True)

ENTORNO = os.getenv("APP_ENV", "development").lower()
app = FastAPI(
    title="Sistema de Multas de Perros API",
    version="1.0.0",
    docs_url=None if ENTORNO == "production" else "/docs",
    redoc_url=None if ENTORNO == "production" else "/redoc",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)


origenesPermitidos = [
    origen.strip()
    for origen in os.getenv(
        "CORS_ORIGINS",
        "http://127.0.0.1:5500,http://localhost:5500",
    ).split(",")
    if origen.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origenesPermitidos,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


# Incluir las rutas de los controladores
app.include_router(multasControlador.router)
app.include_router(tutoresControlador.router)
app.include_router(perrosControlador.router)
app.include_router(gatosControlador.router)
app.include_router(usuariosControlador.router)
app.mount("/Public", StaticFiles(directory=PUBLIC_DIR), name="public")


@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    if request.url.scheme == "https":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


@app.exception_handler(Exception)
async def manejarErrorInterno(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"detail": "Error interno del servidor"})


@app.get("/")
def read_root():
    return {"mensaje": "Bienvenido al Sistema de Multas de Perros API"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)