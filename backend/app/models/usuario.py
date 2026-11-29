from sqlalchemy import Column, String, DateTime, Boolean, Integer, ForeignKey
from sqlalchemy.sql import func
from app.database.connection import Base


class Usuario(Base):
    __tablename__ = "usuario"

    id_usuario = Column(String, primary_key=True)
    nombre = Column(String, nullable=False)
    apellidos = Column(String)
    ciudad = Column(String)
    direccion = Column(String)
    correo = Column(String, unique=True, nullable=False)
    telefono = Column(String)
    documento = Column(String)

    rol = Column(
        String,
        nullable=False,
        default="usuario"
    )  # usuario | admin_hotel | super_admin

    id_depto = Column(
        Integer,
        ForeignKey("deptos.id_depto"),
        nullable=True
    )

    contrasena = Column(String, nullable=False)
    google_id = Column(String, unique=True, nullable=True)
    activo = Column(Boolean, nullable=False, default=True)
    fecha_registro = Column(DateTime, server_default=func.now())

    # Columnas para recuperación de contraseña
    reset_code = Column(String(6), nullable=True)
    reset_expires = Column(DateTime, nullable=True)
