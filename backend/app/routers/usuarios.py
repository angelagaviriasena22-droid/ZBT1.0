import random
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models import Usuario
from app.schemas.usuario import (
    EliminarCuenta, GoogleLogin, TokenOut, UsuarioEditar, UsuarioLogin, UsuarioOut,
    UsuarioRegistro, LoginCodigoIn, LoginInicioOut,
)
from app.services.usuario_service import (
    autenticar,
    ingresar_con_google,
    registrar_usuario,
    iniciar_verificacion,
    verificar_codigo,
)
from app.utils.deps import usuario_actual
from app.utils.security import crear_token, verify_password, get_password_hash
from app.utils.correo import enviar_codigo_recuperacion

router = APIRouter(
    prefix="/usuarios",
    tags=["Usuarios"]
)


@router.post("/registro", response_model=TokenOut, status_code=201)
def registro(datos: UsuarioRegistro, db: Session = Depends(get_db)):
    usuario = registrar_usuario(db, datos)
    return TokenOut(access_token=crear_token(usuario.id_usuario, usuario.rol), usuario=usuario)


@router.post("/login", response_model=LoginInicioOut)
def login(datos: UsuarioLogin, db: Session = Depends(get_db)):
    usuario = autenticar(db, datos.correo, datos.contrasena)

    if usuario.rol == "super_admin":
        return LoginInicioOut(
            requiere_verificacion=False,
            access_token=crear_token(usuario.id_usuario, usuario.rol),
            usuario=usuario,
        )

    if usuario.rol not in ("usuario", "admin_hotel"):
        raise HTTPException(403, "Rol no autorizado para iniciar sesión")

    id_verificacion = iniciar_verificacion(db, usuario)

    return LoginInicioOut(
        requiere_verificacion=True,
        mensaje="Enviamos un código de verificación a tu correo.",
        id_verificacion=id_verificacion,
    )


@router.post("/verificar-codigo", response_model=TokenOut)
def confirmar_codigo(
    datos: LoginCodigoIn,
    db: Session = Depends(get_db),
):
    usuario = verificar_codigo(
        db,
        datos.id_verificacion,
        datos.codigo,
    )

    return TokenOut(
        access_token=crear_token(usuario.id_usuario, usuario.rol),
        usuario=usuario,
    )


@router.post("/google", response_model=TokenOut)
def login_google(datos: GoogleLogin, db: Session = Depends(get_db)):
    usuario = ingresar_con_google(db, datos.credential)
    return TokenOut(access_token=crear_token(usuario.id_usuario, usuario.rol), usuario=usuario)


# --- ENDPOINTS DE RECUPERACIÓN Y RESTABLECIMIENTO DE CONTRASEÑA ---

class ForgotPasswordRequest(BaseModel):
    correo: EmailStr


@router.post("/forgot-password")
def forgot_password(datos: ForgotPasswordRequest, db: Session = Depends(get_db)):
    # 1. Verificar si el usuario existe
    usuario = db.query(Usuario).filter(Usuario.correo == datos.correo).first()
    if not usuario:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="El correo no está registrado.")

    # 2. Generar código de 6 dígitos y expiración de 10 minutos
    codigo = str(random.randint(100000, 999999))
    usuario.reset_code = codigo
    usuario.reset_expires = datetime.utcnow() + timedelta(minutes=10)
    db.commit()

    # 3. Enviar correo usando la pasarela centralizada de Brevo
    try:
        enviar_codigo_recuperacion(
            destinatario=datos.correo,
            nombre=usuario.nombre,
            codigo=codigo
        )
    except Exception as e:
        print(f"Error al enviar correo con Brevo: {e}")
        print(f"🔑 [Respaldo en Terminal] Código para {datos.correo}: {codigo}")
        raise HTTPException(status_code=500, detail="No se pudo enviar el correo de recuperación.")

    return {"success": True, "message": "Código enviado al correo con éxito."}


class ResetPasswordRequest(BaseModel):
    correo: EmailStr
    codigo: str
    nueva_contrasena: str


@router.post("/reset-password")
def reset_password(datos: ResetPasswordRequest, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.correo == datos.correo).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado.")

    if usuario.reset_code != datos.codigo:
        raise HTTPException(status_code=400, detail="El código de verificación es incorrecto.")

    if usuario.reset_expires and usuario.reset_expires < datetime.utcnow():
        raise HTTPException(status_code=400, detail="El código ha expirado.")

    # Actualizar la contraseña encriptada y limpiar los campos de recuperación
    usuario.contrasena = get_password_hash(datos.nueva_contrasena)
    usuario.reset_code = None
    usuario.reset_expires = None
    db.commit()

    return {"success": True, "message": "Contraseña actualizada con éxito."}


@router.get("/me", response_model=UsuarioOut)
def mi_perfil(usuario: Usuario = Depends(usuario_actual)):
    return usuario


@router.put("/me", response_model=UsuarioOut)
def editar_perfil(
    datos: UsuarioEditar,
    usuario: Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    for campo, valor in datos.model_dump(exclude_unset=True).items():
        setattr(usuario, campo, valor)
    db.commit()
    db.refresh(usuario)
    return usuario


@router.delete("/me", status_code=204)
def eliminar_cuenta(
    datos: EliminarCuenta,
    usuario: Usuario = Depends(usuario_actual),
    db: Session = Depends(get_db),
):
    if not verify_password(datos.contrasena, usuario.contrasena):
        raise HTTPException(401, "Contraseña incorrecta")
    usuario.activo = False  # se desactiva, no se borra: conserva el historial de viajes
    db.commit()