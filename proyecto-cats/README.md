# CatApi — Documentación del Sistema

Aplicación web con autenticación de usuarios (Registro, Inicio de Sesión y Verificación de Sesión JWT) construida con **FastAPI** en el backend y **Vue 3 + TypeScript** en el frontend, conectada a **http.cat** (`https://http.cat/`).

---

## 1. Estructura del Proyecto

```text
proyecto-cats/
├── requirements.txt             # Dependencias de Python
├── backend/
│   ├── main.py                  # App FastAPI, CORS, creación de tablas y rutas
│   ├── database.py              # Conexión SQLAlchemy a SQLite (app.db) y get_db
│   ├── models.py                # Modelo User (tabla users)
│   ├── schemas.py               # Validaciones Pydantic (UserRegister, UserLogin, etc.)
│   ├── security.py              # Hashing bcrypt, generación JWT y get_current_user
│   └── routers/
│       ├── auth.py              # Endpoints /auth/register, /auth/login y /auth/me
│       └── cats.py              # Endpoints /cats/http y /cats/search (http.cat)
└── frontend/
    ├── index.html
    └── src/
        ├── App.vue              # Control de vistas y verificación de sesión al cargar
        ├── services/api.ts      # Cliente HTTP (fetch) y manejo de token JWT
        ├── assets/              # Estilos base y sistema visual minimalista
        └── views/
            ├── LoginView.vue    # Vista de inicio de sesión
            ├── RegisterView.vue # Vista de registro
            └── MainView.vue     # Vista principal post-login (explorador http.cat)
```

---

## 2. Cómo funciona el sistema

### A. Registro de usuario
1. En `RegisterView.vue`, el usuario completa **Nombre**, **Apellido**, **Correo electrónico**, **Contraseña** y **Confirmación de contraseña**.
2. El frontend valida longitud mínima y coincidencia de contraseñas antes de enviar los datos a `POST /auth/register`.
3. En `backend/routers/auth.py`:
   - `UserRegister` (`schemas.py`) limpia espacios en nombre/apellido, valida el formato del correo y comprueba que ambas contraseñas coincidan.
   - Se verifica que el correo (en minúsculas) no exista previamente en la tabla `users`.
   - La contraseña se cifra con **bcrypt** (`hash_password` en `security.py`) y nunca se guarda en texto plano.
4. Si todo es correcto (`201 Created`), el frontend redirige al **Login** mostrando un aviso de confirmación y el correo prellenado.

### B. Inicio de sesión (Login)
1. En `LoginView.vue`, el usuario ingresa correo y contraseña y se envía a `POST /auth/login`.
2. El backend busca el usuario por correo y compara la contraseña recibida contra el hash guardado usando `verify_password`.
3. Si las credenciales son válidas, `create_access_token` genera un **JWT** firmado (`HS256`, expiración por defecto de 60 minutos) con el `id` y correo del usuario.
4. El frontend guarda el token en `localStorage` (`catapi_access_token`) y abre `MainView.vue`.

### C. Verificación de sesión al recargar (`GET /auth/me`)
1. Cada vez que se abre o recarga la aplicación, `App.vue` revisa si hay un token guardado en `localStorage`.
2. Si existe, consulta `GET /auth/me` enviando la cabecera `Authorization: Bearer <token>`.
3. En el backend, la dependencia `get_current_user` (`security.py`):
   - Decodifica y valida la firma y expiración del JWT.
   - Comprueba que el usuario asociado siga existiendo en SQLite.
4. Si el token es válido, el usuario entra directo a `MainView.vue`. Si expiró o es inválido (`401`), el frontend elimina el token guardado y vuelve a `LoginView.vue`.

### D. Vista principal, consumo de `http.cat` y cierre de sesión
- `MainView.vue` consulta al backend (`GET /cats/http` y `GET /cats/search?q=...`) enviando el JWT en `Authorization: Bearer <token>`.
- El backend (`backend/routers/cats.py`) valida los parámetros de entrada, consulta **http.cat** (`https://http.cat/{codigo}.json`) mediante `httpx.AsyncClient` con caché en memoria y devuelve los datos normalizados (`HttpCatResponse`).
- Incluye una barra de búsqueda en tiempo real (por código exacto, prefijo, categoría como `4xx` o nombre), filtros por categoría (`1xx`–`5xx`), códigos rápidos, paginación y botón **Cerrar sesión**.

---

## 3. Endpoints actuales del Backend

| Método | Ruta | Autenticación | Descripción |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Pública | Verifica que FastAPI esté activo y apunta a `https://http.cat`. |
| `POST` | `/auth/register` | Pública | Registra un usuario nuevo y devuelve sus datos básicos (`201`). |
| `POST` | `/auth/login` | Pública | Valida credenciales y devuelve `access_token` + datos del usuario. |
| `GET` | `/auth/me` | Bearer JWT | Verifica el token activo y devuelve los datos del usuario autenticado. |
| `GET` | `/cats/http` | Bearer JWT | Lista códigos HTTP desde `http.cat` con paginación y filtro `category` (`1xx`–`5xx`). |
| `GET` | `/cats/search` | Bearer JWT | Busca en tiempo real por código HTTP, prefijo, categoría o nombre (`q`, `limit`). |

---

## 4. Cómo ejecutar el proyecto en local

### Backend (FastAPI)
Desde la carpeta raíz `proyecto-cats/`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

- API disponible en `http://localhost:8000`
- Documentación interactiva Swagger en `http://localhost:8000/docs`

*(Opcional)* Puedes crear un archivo `.env` en la raíz `proyecto-cats/` con:

```env
SECRET_KEY=tu_clave_secreta_segura
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### Frontend (Vue 3 + Vite)
En otra terminal, dentro de `proyecto-cats/frontend/`:

```powershell
npm install
npm run dev
```

La interfaz se abrirá en la URL que indique Vite (normalmente `http://localhost:5173`) y se comunicará con `http://localhost:8000` (configurable con `VITE_API_URL`).
