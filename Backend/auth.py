
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from pydantic import BaseModel

#Datos que voy a necesitar
#CLAVE_SECRETA string que utiliza para hashear
#ALGORITMO es el algoritmo que se utiliza
#MINUTOS_PARA_EXPIRAR es el tiempo en el que el token se vence y hay que reautenticarce, utiliza 480 por que es para una jornada laboral
CLAVE_SECRETA = "maipu_tiene_muchos_perros_que_hay_que_identificar"
ALGORITMO = "HS256"
MINUTOS_PARA_EXPIRAR = 480

#esto me indica en cual endpoint se me va a dar el token que necesito
oauth2 = OAuth2PasswordBearer(tokenUrl="/login")

#datos que van a estar relacionados a un token
class tokenData(BaseModel):
    username: str
    rol: str

def crearToken(username:str, rol:str):

    #payload = datos que estoy transportando a la hora de crear un token
    payload = {
        "sub": username,
        "rol": rol,
        "exp": datetime.now() + timedelta(minutes = MINUTOS_PARA_EXPIRAR)
    }
    #retorno el token producido por la libreria jwt
    return jwt.encode(payload, CLAVE_SECRETA, ALGORITMO)    


#Esta funcion solo obtiene el usuario actual que esta consultando, si algo llega a fallar devuelve token invalido
def getUsuario(token:str = Depends(oauth2)):
    #preparo la excepcion que voy a levantar si no esta autorizado

    excepcionCredenciales = HTTPException(
        status_code = status.HTTP_401_UNAUTHORIZED,
        detail="Token invalido",
        #es un header estandar, se usa para indicarle al cliente que se autentique con el esquema Bearer
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = jwt.decode(token,CLAVE_SECRETA,ALGORITMO)
        username = payload.get("sub")
        rol = payload.get("rol")

        if username is None or rol is None:
            raise excepcionCredenciales
        return {"username":username, "rol":rol}
    except JWTError:
        raise excepcionCredenciales


# Esta funcion comprueba que el rol exista en los roles permitidos, retorna usuario, en caso de no existir levanta una excepcion
def requiereRoles(*rolesPermitidos):
    def dependencia(user = Depends(getUsuario)):
        if user["rol"] not in rolesPermitidos:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="no tenes permisos para esta operacion"
            )
        return user
    return dependencia