#  uvicorn app:app --reload --port 8000


from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from typing import List, Optional
from sqlmodel import SQLModel, Field as SQLField, Session, create_engine, select, Relationship
from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta
import os

# ------------------ Configuración ------------------
DATABASE_URL = os.path.join(os.path.dirname(__file__), "secure.db")
engine = create_engine(f"sqlite:///{DATABASE_URL}", echo=False)

# ✔ Uso de bcrypt con Passlib en lugar de contraseñas planas
pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ✔ Clave secreta fuerte configurable por entorno
JWT_SECRET = os.getenv("JWT_SECRET", "cambiame")  
# ✔ Tiempo de expiración para los tokens JWT
JWT_EXPIRE_MIN = int(os.getenv("JWT_EXPIRE_MIN", 120))


# ------------------ Modelos de base de datos ------------------
# ✔ SQLModel evita SQL injection al usar ORM en lugar de concatenar strings
class User(SQLModel, table=True):
    id: Optional[int] = SQLField(default=None, primary_key=True)
    username: str = SQLField(index=True, unique=True, nullable=False)  # ✔ usuario único
    password_hash: str  # ✔ ahora se almacena el hash, no el texto plano


class Guest(SQLModel, table=True):
    id: Optional[int] = SQLField(default=None, primary_key=True)
    name: str
    table_number: int
    side: str
    obsequio: Optional[str] = None
    # ✔ relación con regalos, evita datos huérfanos
    gifts: Optional["Gift"] = Relationship(back_populates="guest")


class Gift(SQLModel, table=True):
    id: Optional[int] = SQLField(default=None, primary_key=True)
    cerveza: Optional[str] = None
    dinero: Optional[float] = None
    presente: Optional[str] = None
    id_guest: int = SQLField(foreign_key="guest.id")  # ✔ integridad referencial
    guest: Optional[Guest] = Relationship(back_populates="gifts")


# ✔ Crear tablas si no existen (evita depender de un schema.sql inseguro)
SQLModel.metadata.create_all(engine)


# ------------------ Configuración de FastAPI + CORS ------------------
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],  # ✔ CORS restringido al frontend real
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Lista de tokens invalidados (para logout "manual")
blacklist_tokens = set()

# ------------------ Utilidades de seguridad ------------------
# ✔ Se usa bcrypt para guardar contraseñas seguras
def hash_password(p: str) -> str:
    return pwd_ctx.hash(p)

def verify_password(p: str, h: str) -> bool:
    return pwd_ctx.verify(p, h)

# ✔ Token JWT con expiración
def make_token(sub: str) -> str:
    exp = datetime.utcnow() + timedelta(minutes=JWT_EXPIRE_MIN)
    return jwt.encode({"sub": sub, "exp": exp}, JWT_SECRET, algorithm="HS256")

# ✔ Se añade dependencia HTTPBearer para proteger endpoints
security = HTTPBearer()
def get_current_user(token: HTTPAuthorizationCredentials = Depends(security)) -> User:
    try:
        if token.credentials in blacklist_tokens:   # 🔴 token invalidado
            raise HTTPException(status_code=401, detail="Sesión expirada. Haz login otra vez.")

        payload = jwt.decode(token.credentials, JWT_SECRET, algorithms=["HS256"])
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Token inválido")

        # ✔ Validación del usuario en base de datos (antes no se validaba token con BD)
        with Session(engine) as session:
            user = session.exec(select(User).where(User.username == username)).first()
            if not user:
                raise HTTPException(status_code=401, detail="No autorizado")
            return user
    except JWTError:
        raise HTTPException(status_code=401, detail="No autorizado")


# ------------------ Schemas Pydantic ------------------
# ✔ Se validan los datos de entrada (antes se recibía todo sin restricciones)
class Creds(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)

class GuestIn(BaseModel):
    name: str
    table_number: int
    side: str
    obsequio: Optional[str] = None
    cerveza: Optional[str] = None
    dinero: Optional[float] = 0
    presente: Optional[str] = None

class GuestOut(BaseModel):
    # ✔ salida controlada: solo lo necesario
    id: int
    name: str
    table_number: int
    side: str
    obsequio: Optional[str]
    gift_id: Optional[int]
    cerveza: Optional[str]
    dinero: Optional[float]
    presente: Optional[str]


# ------------------ Endpoints ------------------

# Registro de usuario
@app.post("/api/register")
def register(c: Creds):
    print("############ c")
    print(c)
    with Session(engine) as session:
        exists = session.exec(select(User).where(User.username == c.username)).first()
        if exists:
            return {"ok": False, "msg": "Usuario ya existe"}
            #raise HTTPException(400, detail="Usuario ya existe")  # ✔ evita duplicados
        u = User(username=c.username, password_hash=hash_password(c.password))
        session.add(u)
        session.commit()
        return {"ok": True, "msg": "Usuario registrado"}
        #return {"ok": True}


# Login
@app.post("/api/login")
def login(c: Creds):
    print("############ login c")
    print(c)
    with Session(engine) as session:
        u = session.exec(select(User).where(User.username == c.username)).first()
        # ✔ compara contraseña hasheada (antes era texto plano)
        if not u or not verify_password(c.password, u.password_hash):
            raise HTTPException(401, detail="Credenciales inválidas")
        return {"token": make_token(u.username)}

#logout
@app.post("/api/logout")
def logout(token: HTTPAuthorizationCredentials = Depends(security)):
    # Guardamos el token en blacklist para que no se pueda usar de nuevo
    blacklist_tokens.add(token.credentials)
    return {"ok": True, "msg": "Sesión cerrada"}

# Listar invitados con regalos
@app.get("/api/guests", response_model=List[GuestOut])
def list_guests(user: User = Depends(get_current_user)):
    with Session(engine) as session:
        guests = session.exec(select(Guest)).all()
        gifts = session.exec(select(Gift)).all()

        # ✔ unimos guests con gifts sin SQL manual
        gifts_map = {g.id_guest: g for g in gifts}
        result = []
        for guest in guests:
            gift = gifts_map.get(guest.id)
            result.append(GuestOut(
                id=guest.id,
                name=guest.name,
                table_number=guest.table_number,
                side=guest.side,
                obsequio=guest.obsequio,
                gift_id=gift.id if gift else None,
                cerveza=gift.cerveza if gift else None,
                dinero=gift.dinero if gift else None,
                presente=gift.presente if gift else None
            ))
        return result


# Crear invitado + regalo
@app.post("/api/guests", response_model=GuestOut)
def create_guest(g: GuestIn, user: User = Depends(get_current_user)):
    with Session(engine) as session:
        # ✔ Inserción segura con ORM, sin f-strings
        guest = Guest(
            name=g.name,
            table_number=g.table_number,
            side=g.side,
            obsequio=g.obsequio
        )
        session.add(guest)
        session.commit()
        session.refresh(guest)

        gift = Gift(
            cerveza=g.cerveza,
            dinero=g.dinero,
            presente=g.presente,
            id_guest=guest.id
        )
        session.add(gift)
        session.commit()
        session.refresh(gift)

        return GuestOut(
            id=guest.id,
            name=guest.name,
            table_number=guest.table_number,
            side=guest.side,
            obsequio=guest.obsequio,
            gift_id=gift.id,
            cerveza=gift.cerveza,
            dinero=gift.dinero,
            presente=gift.presente
        )


# Actualizar invitado + regalo
@app.put("/api/guests/{gid}", response_model=GuestOut)
def update_guest(gid: int, g: GuestIn, user: User = Depends(get_current_user)):
    with Session(engine) as session:
        guest = session.get(Guest, gid)
        if not guest:
            raise HTTPException(404, detail="Invitado no encontrado")

        # ✔ Se actualiza con ORM, sin concatenar strings
        guest.name = g.name
        guest.table_number = g.table_number
        guest.side = g.side
        guest.obsequio = g.obsequio
        session.add(guest)

        gift = session.exec(select(Gift).where(Gift.id_guest == gid)).first()
        if gift:
            gift.cerveza = g.cerveza
            gift.dinero = g.dinero
            gift.presente = g.presente
            session.add(gift)

        session.commit()
        session.refresh(guest)

        return GuestOut(
            id=guest.id,
            name=guest.name,
            table_number=guest.table_number,
            side=guest.side,
            obsequio=guest.obsequio,
            gift_id=gift.id if gift else None,
            cerveza=gift.cerveza if gift else None,
            dinero=gift.dinero if gift else None,
            presente=gift.presente if gift else None
        )


# Eliminar invitado + regalo
@app.delete("/api/guests/{gid}")
def delete_guest(gid: int, user: User = Depends(get_current_user)):
    with Session(engine) as session:
        guest = session.get(Guest, gid)
        if not guest:
            raise HTTPException(404, detail="Invitado no encontrado")

        # ✔ Se elimina primero el regalo asociado (integridad)
        gift = session.exec(select(Gift).where(Gift.id_guest == gid)).first()
        if gift:
            session.delete(gift)

        session.delete(guest)
        session.commit()
        return {"ok": True}

#if __name__ == '__main__':
#    app.run(debug=True, host='127.0.0.1', port=8000)
