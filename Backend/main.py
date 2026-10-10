from fastapi import FastAPI
from Controladores import multasControlador, tutoresControlador, perrosControlador, usuariosControlador

app = FastAPI(
    title="Sistema de Multas de Perros API",
    version="1.0.0"
)

# Incluir las rutas de los controladores
app.include_router(multasControlador.router)
app.include_router(tutoresControlador.router)
app.include_router(perrosControlador.router)
app.include_router(usuariosControlador.router)


@app.get("/")
def read_root():
    return {"mensaje": "Bienvenido al Sistema de Multas de Perros API"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)