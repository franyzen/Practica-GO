from enum import Enum
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

app = FastAPI(
    title="API de Control Académico",
    description="Práctica de API REST con FastAPI - Gestión de notas estudiantiles",
    version="1.1.0",
)


class EscalaLetra(str, Enum):
    A = "A"
    B = "B"
    C = "C"
    F = "F"


class EstudianteCrear(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=60)
    cedula: str = Field(..., min_length=7, max_length=8, pattern=r"^\d{7,8}$")
    nota: float = Field(..., ge=0, le=20)
    activo: bool = True

    @field_validator("nombre")
    @classmethod
    def limpiar_nombre(cls, valor: str) -> str:
        texto = valor.strip()
        if len(texto) < 2:
            raise ValueError("El nombre debe tener al menos 2 caracteres válidos")
        return texto

    @field_validator("nota")
    @classmethod
    def redondear_nota(cls, valor: float) -> float:
        return round(valor, 2)


class EstudianteRespuesta(EstudianteCrear):
    id: int
    letra: EscalaLetra


def asignar_letra(nota: float) -> str:
    if nota >= 17:
        return EscalaLetra.A.value
    if nota >= 14:
        return EscalaLetra.B.value
    if nota >= 10:
        return EscalaLetra.C.value
    return EscalaLetra.F.value


# Datos de prueba iniciales en memoria
registro_estudiantes: List[dict] = [
    {"id": 1, "nombre": "Carlos Mendoza", "cedula": "29451230", "nota": 18.5, "activo": True, "letra": "A"},
    {"id": 2, "nombre": "Valeria Rojas", "cedula": "30112458", "nota": 14.0, "activo": True, "letra": "B"},
    {"id": 3, "nombre": "Luis Herrera", "cedula": "28765432", "nota": 8.5, "activo": True, "letra": "F"},
]
ultimo_id = 3


@app.get("/", tags=["General"])
def inicio():
    return {
        "mensaje": "API de Control Académico en línea",
        "version": "1.1.0",
        "documentacion": "/docs",
    }


@app.get("/salud", tags=["General"])
def verificar_estado():
    return {"estado": "OK"}


@app.get("/hola/{nombre}", tags=["General"])
def saludar_usuario(nombre: str):
    return {"saludo": f"Hola, {nombre}!"}


@app.get("/estadisticas", tags=["Reportes"])
def obtener_estadisticas():
    total = len(registro_estudiantes)
    conteo_letras = {letra.value: 0 for letra in EscalaLetra}

    if total == 0:
        return {
            "total_estudiantes": 0,
            "promedio_general": 0.0,
            "aprobados": 0,
            "reprobados": 0,
            "conteo_por_letra": conteo_letras,
        }

    suma_notas = 0.0
    aprobados = 0
    for est in registro_estudiantes:
        suma_notas += est["nota"]
        conteo_letras[est["letra"]] += 1
        if est["nota"] >= 10:
            aprobados += 1

    return {
        "total_estudiantes": total,
        "promedio_general": round(suma_notas / total, 2),
        "aprobados": aprobados,
        "reprobados": total - aprobados,
        "conteo_por_letra": conteo_letras,
    }



@app.get("/estudiantes/promedio", tags=["Reportes"])
def calcular_promedio():
    if not registro_estudiantes:
        return {"promedio": 0.0, "total": 0}
    promedio = sum(est["nota"] for est in registro_estudiantes) / len(registro_estudiantes)
    return {"promedio": round(promedio, 2), "total": len(registro_estudiantes)}


@app.get("/estudiantes/aprobados", response_model=List[EstudianteRespuesta], tags=["Reportes"])
def listar_aprobados():
    return [est for est in registro_estudiantes if est["nota"] >= 10]


@app.get("/estudiantes/reprobados", response_model=List[EstudianteRespuesta], tags=["Reportes"])
def listar_reprobados():
    return [est for est in registro_estudiantes if est["nota"] < 10]


@app.get("/estudiantes", response_model=List[EstudianteRespuesta], tags=["Estudiantes"])
def listar_estudiantes(
    q: Optional[str] = Query(None, description="Búsqueda parcial por nombre"),
    letra: Optional[EscalaLetra] = Query(None, description="Filtrar por calificación en letra"),
    ordenar_por: Optional[str] = Query(None, pattern="^(nombre|nota)$"),
    orden: str = Query("asc", pattern="^(asc|desc)$"),
):
    lista = registro_estudiantes.copy()

    if q:
        termino = q.strip().lower()
        lista = [est for est in lista if termino in est["nombre"].lower()]

    if letra is not None:
        lista = [est for est in lista if est["letra"] == letra.value]

    if ordenar_por:
        descendente = orden == "desc"
        if ordenar_por == "nombre":
            lista.sort(key=lambda est: est["nombre"].lower(), reverse=descendente)
        else:
            lista.sort(key=lambda est: est["nota"], reverse=descendente)

    return lista


@app.get("/estudiantes/{estudiante_id}", response_model=EstudianteRespuesta, tags=["Estudiantes"])
def buscar_estudiante(estudiante_id: int):
    encontrado = next((est for est in registro_estudiantes if est["id"] == estudiante_id), None)
    if not encontrado:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")
    return encontrado


@app.post("/estudiantes", response_model=EstudianteRespuesta, status_code=201, tags=["Estudiantes"])
def registrar_estudiante(datos: EstudianteCrear):
    global ultimo_id

    if any(est["cedula"] == datos.cedula for est in registro_estudiantes):
        raise HTTPException(status_code=400, detail="Ya existe un estudiante registrado con esa cédula")

    ultimo_id += 1
    nuevo_registro = {
        "id": ultimo_id,
        **datos.model_dump(),
        "letra": asignar_letra(datos.nota),
    }
    registro_estudiantes.append(nuevo_registro)
    return nuevo_registro


@app.put("/estudiantes/{estudiante_id}", response_model=EstudianteRespuesta, tags=["Estudiantes"])
def modificar_estudiante(estudiante_id: int, datos: EstudianteCrear):
    for est in registro_estudiantes:
        if est["cedula"] == datos.cedula and est["id"] != estudiante_id:
            raise HTTPException(status_code=400, detail="Esa cédula ya pertenece a otro estudiante")

    for indice, est in enumerate(registro_estudiantes):
        if est["id"] == estudiante_id:
            registro_estudiantes[indice] = {
                "id": estudiante_id,
                **datos.model_dump(),
                "letra": asignar_letra(datos.nota),
            }
            return registro_estudiantes[indice]

    raise HTTPException(status_code=404, detail="Estudiante no encontrado")


@app.delete("/estudiantes/{estudiante_id}", status_code=204, tags=["Estudiantes"])
def borrar_estudiante(estudiante_id: int):
    global registro_estudiantes
    cantidad_previa = len(registro_estudiantes)
    registro_estudiantes = [est for est in registro_estudiantes if est["id"] != estudiante_id]
    if len(registro_estudiantes) == cantidad_previa:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")