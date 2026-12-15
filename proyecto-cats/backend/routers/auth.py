from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database import get_db
from backend import models, schemas
from backend.security import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
)

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: schemas.UserRegister, db: Session = Depends(get_db)):
    # Normalizamos el correo a minúsculas
    email_normalizado = user_data.email.lower().strip()

    # Validación de correo duplicado
    usuario_existente = db.query(models.User).filter(models.User.email == email_normalizado).first()
    if usuario_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo electrónico ya está registrado"
        )

    # Creamos el usuario guardando únicamente la contraseña hasheada
    nuevo_usuario = models.User(
        nombre=user_data.nombre.strip(),
        apellido=user_data.apellido.strip(),
        email=email_normalizado,
        hashed_password=hash_password(user_data.password)
    )

    db.add(nuevo_usuario)
    db.commit()
    db.refresh(nuevo_usuario)

    return nuevo_usuario


@router.post("/login", response_model=schemas.TokenResponse)
def login(credentials: schemas.UserLogin, db: Session = Depends(get_db)):
    email_normalizado = credentials.email.lower().strip()

    # Buscamos el usuario por correo
    user = db.query(models.User).filter(models.User.email == email_normalizado).first()

    # Validamos que exista y que la contraseña coincida con el hash guardado
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo electrónico o contraseña incorrectos"
        )

    # Generamos el token JWT con el ID del usuario
    access_token = create_access_token(data={"sub": str(user.id), "email": user.email})

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }


@router.get("/me", response_model=schemas.UserResponse)
def get_me(current_user: models.User = Depends(get_current_user)):
    return current_user