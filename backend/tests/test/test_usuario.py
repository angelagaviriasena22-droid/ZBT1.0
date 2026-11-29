# tests/test_usuario_service_unitario.py
from datetime import datetime, timezone, timedelta
import pytest
from fastapi import HTTPException
from unittest.mock import MagicMock, patch

from app.services import usuario_service
from app.models import Usuario, Depto
from app.models.codigo_verificacion import CodigoVerificacion
from app.schemas.usuario import UsuarioRegistro

def test_normalizar_texto():
    resultado = usuario_service.normalizar_texto("  Bogotá D.C.  ")
    assert resultado == "bogota d.c."

def test_registrar_usuario_existente():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = Usuario(correo="test@example.com")
    
    # Construcción segura usando model_construct para evitar validaciones estrictas de Pydantic en pruebas unitarias
    datos = UsuarioRegistro.model_construct(
        nombre="Angel", 
        apellidos="Test", 
        ciudad="Bogota", 
        direccion="Calle 123",
        telefono="123456789", 
        correo="TEST@example.com", 
        contrasena="123456"
    )
    with pytest.raises(HTTPException) as exc:
        usuario_service.registrar_usuario(db, datos)
    assert exc.value.status_code == 409

def test_autenticar_usuario_no_encontrado():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc:
        usuario_service.autenticar(db, "no@existe.com", "123")
    assert exc.value.status_code == 401

def test_autenticar_super_admin_sin_depto():
    db = MagicMock()
    usuario = Usuario(rol="super_admin", id_depto=None, activo=True)
    db.query.return_value.filter.return_value.first.side_effect = [usuario, None]
    
    with pytest.raises(HTTPException) as exc:
        usuario_service.autenticar(db, "admin@test.com", "clave")
    assert exc.value.status_code == 401

@patch("app.services.usuario_service.enviar_codigo_verificacion")
def test_iniciar_verificacion_exito(mock_enviar_correo):
    db = MagicMock()
    usuario = Usuario(id_usuario=1, correo="test@example.com", nombre="Angel")
    
    id_verif = usuario_service.iniciar_verificacion(db, usuario)
    assert id_verif is not None
    mock_enviar_correo.assert_called_once()

def test_verificar_codigo_invalido():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc:
        usuario_service.verificar_codigo(db, "uuid-falso", "123456")
    assert exc.value.status_code == 400

def test_verificar_codigo_expirado():
    db = MagicMock()
    registro = CodigoVerificacion(
        fecha_expiracion=datetime.now(timezone.utc) - timedelta(minutes=1),
        intentos=0
    )
    db.query.return_value.filter.return_value.first.return_value = registro
    with pytest.raises(HTTPException) as exc:
        usuario_service.verificar_codigo(db, "uuid-valido", "123456")
    assert exc.value.status_code == 400

def test_ingresar_con_google_sin_config():
    with patch("app.services.usuario_service.settings") as mock_settings:
        mock_settings.GOOGLE_CLIENT_ID = None
        with pytest.raises(HTTPException) as exc:
            usuario_service.ingresar_con_google(MagicMock(), "token")
        assert exc.value.status_code == 503