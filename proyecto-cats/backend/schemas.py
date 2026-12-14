from pydantic import BaseModel, EmailStr, Field, model_validator, ConfigDict

# Esquema para validar los datos que llegan al registrarse
class UserRegister(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=50)
    apellido: str = Field(..., min_length=2, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=72)
    confirm_password: str = Field(..., min_length=6, max_length=72)

    @model_validator(mode="after")
    def validar_contrasenas(self):
        if self.password != self.confirm_password:
            raise ValueError("Las contraseñas no coinciden")
        return self

# Esquema para validar los datos del inicio de sesión
class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)

# Esquema seguro para devolver datos del usuario 
class UserResponse(BaseModel):
    id: int
    nombre: str
    apellido: str
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)

# Esquema de respuesta cuando el login es exitoso
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse