import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.database import engine, Base
from backend import models
from backend.routers import auth, cats
#carga las variables de el archivo .env
load_dotenv()

# Crea las tablas en app.db
Base.metadata.create_all(bind=engine)

#creamos las instancias de fastapi
app = FastAPI(
    title="Cat API Auth App",
    description="Backend con autentificacion JWT y consumo de the Cat API",
    version="1.0.0"
)

#Configura CORS para permitir peticiones desde el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],  
    allow_headers=["*"],
)
app.include_router(auth.router)
app.include_router(cats.router)
#Ruta de prueba para verificar que el servidor y el .env funcionan 

@app.get("/")
def root():
    api_key = os.getenv("CAT_API_KEY")
    return {
        "mensaje": "Backend de FastAPI funcionando correctamente",
        "api_key_cargada": bool(api_key)
    }

