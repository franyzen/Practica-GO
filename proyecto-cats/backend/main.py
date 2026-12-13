import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

#carga las variables de el archivo .env
load_dotenv()

#creamos las instancias de fastapi
app = FastAPI(
    title="Cat API Auth App",
    description="Backend con autentificacion JWT y consumo de the Cat API",
    version="1.0.0"
)