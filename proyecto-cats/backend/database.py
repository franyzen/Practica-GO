from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Ruta del archivo local donde SQLite guardará toda la base de datos
DATABASE_URL = "sqlite:///./app.db"

# Motor de conexión a SQLite
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Fábrica de sesiones para interactuar con la base de datos
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Clase base de la que heredarán todos nuestros modelos (tablas)
Base = declarative_base()

# Dependencia que abre una sesión por cada petición HTTP y la cierra al terminar
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()