# tests/test_solicitudes_router.py
import pytest
from unittest.mock import MagicMock, patch
from fastapi import HTTPException

from app.routers.solicitudes import enviar_solicitud
from app.schemas.solicitud_admin import SolicitudCrear

@patch("app.routers.solicitudes.hash_password")
def test_enviar_solicitud_exito(mock_hash):
    mock_hash.return_value = "hashed_pw"
    db = MagicMock()
    
    destino_mock = MagicMock(id_depto=1)
    db.query.return_value.filter.return_value.first.side_effect = [None, None]
    db.get.return_value = destino_mock

    datos = SolicitudCrear.model_construct(
        correo="nuevo@hotel.com",
        contrasena="123456",
        id_destino=5,
        nombre="Hotel Test",
        apellidos="Dueño",
        direccion_hotel="Calle Principal",
        telefono="3001234567",
        documento="12345678",
        nombre_hotel="Hotel Sol",
        descripcion="Hermoso hotel",
        contacto="3001234567",
        contacto_hotel="3001234567",
        categoria="5",
        politicas="Sin reembolso"
    )

    response = enviar_solicitud(datos=datos, db=db)
    
    assert "Solicitud enviada" in response.mensaje
    db.commit.assert_called_once()

def test_enviar_solicitud_correo_ya_existe():
    db = MagicMock()
    usuario_existente = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = usuario_existente

    datos = SolicitudCrear.model_construct(
        correo="existente@hotel.com",
        contrasena="123456",
        id_destino=5,
        nombre="Hotel Test",
        apellidos="Dueño",
        direccion_hotel="Calle",
        telefono="3001234567",
        documento="12345678",
        nombre_hotel="Hotel",
        descripcion="Desc",
        contacto="300",
        contacto_hotel="300",
        categoria="3",
        politicas="Politicas"
    )

    with pytest.raises(HTTPException) as exc:
        enviar_solicitud(datos=datos, db=db)
    assert exc.value.status_code == 409

def test_enviar_solicitud_pendiente_existente():
    db = MagicMock()
    pendiente_mock = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [None, pendiente_mock]

    datos = SolicitudCrear.model_construct(
        correo="pendiente@hotel.com",
        contrasena="123456",
        id_destino=5,
        nombre="Hotel Test",
        apellidos="Dueño",
        direccion_hotel="Calle",
        telefono="3001234567",
        documento="12345678",
        nombre_hotel="Hotel",
        descripcion="Desc",
        contacto="300",
        contacto_hotel="300",
        categoria="3",
        politicas="Politicas"
    )

    with pytest.raises(HTTPException) as exc:
        enviar_solicitud(datos=datos, db=db)
    assert exc.value.status_code == 409

def test_enviar_solicitud_destino_no_existe():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [None, None]
    db.get.return_value = None

    datos = SolicitudCrear.model_construct(
        correo="test@hotel.com",
        contrasena="123456",
        id_destino=999,
        nombre="Hotel Test",
        apellidos="Dueño",
        direccion_hotel="Calle",
        telefono="3001234567",
        documento="12345678",
        nombre_hotel="Hotel",
        descripcion="Desc",
        contacto="300",
        contacto_hotel="300",
        categoria="3",
        politicas="Politicas"
    )

    with pytest.raises(HTTPException) as exc:
        enviar_solicitud(datos=datos, db=db)
    assert exc.value.status_code == 404

def test_enviar_solicitud_destino_sin_depto():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [None, None]
    destino_sin_depto = MagicMock(id_depto=None)
    db.get.return_value = destino_sin_depto

    datos = SolicitudCrear.model_construct(
        correo="test@hotel.com",
        contrasena="123456",
        id_destino=5,
        nombre="Hotel Test",
        apellidos="Dueño",
        direccion_hotel="Calle",
        telefono="3001234567",
        documento="12345678",
        nombre_hotel="Hotel",
        descripcion="Desc",
        contacto="300",
        contacto_hotel="300",
        categoria="3",
        politicas="Politicas"
    )

    with pytest.raises(HTTPException) as exc:
        enviar_solicitud(datos=datos, db=db)
    assert exc.value.status_code == 400

def test_enviar_solicitud_exception_db():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [None, None]
    destino_mock = MagicMock(id_depto=1)
    db.get.return_value = destino_mock
    db.commit.side_effect = Exception("DB Error")

    datos = SolicitudCrear.model_construct(
        correo="test@hotel.com",
        contrasena="123456",
        id_destino=5,
        nombre="Hotel Test",
        apellidos="Dueño",
        direccion_hotel="Calle",
        telefono="3001234567",
        documento="12345678",
        nombre_hotel="Hotel",
        descripcion="Desc",
        contacto="300",
        contacto_hotel="300",
        categoria="3",
        politicas="Politicas"
    )

    with pytest.raises(HTTPException) as exc:
        enviar_solicitud(datos=datos, db=db)
    assert exc.value.status_code == 400