# tests/test_correo_unitario.py
import os
from unittest.mock import patch, MagicMock
import pytest
from app.utils import correo

@patch("app.utils.correo.smtplib.SMTP_SSL")
@patch.dict(os.environ, {"SMTP_CORREO": "test@gmail.com", "SMTP_PASSWORD": "password123"})
def test_enviar_correo_aprobacion_exito(mock_smtp_ssl):
    # Simulamos el comportamiento del servidor SMTP y su contexto
    mock_servidor = MagicMock()
    mock_smtp_ssl.return_value.__enter__.return_value = mock_servidor

    correo.enviar_correo_aprobacion(
        destinatario="usuario@example.com",
        nombre="Angel",
        nombre_hotel="Hotel Paraíso"
    )

    # Verificamos que se conectó y envió el correo
    mock_smtp_ssl.assert_called_once_with("smtp.gmail.com", 465)
    mock_servidor.login.assert_called_once_with("test@gmail.com", "password123")
    mock_servidor.sendmail.assert_called_once()


@patch.dict(os.environ, {"SMTP_CORREO": "", "SMTP_PASSWORD": ""}, clear=False)
def test_enviar_correo_aprobacion_sin_credenciales():
    # Debe retornar sin hacer nada si faltan las variables de entorno
    resultado = correo.enviar_correo_aprobacion(
        destinatario="usuario@example.com",
        nombre="Angel",
        nombre_hotel="Hotel Paraíso"
    )
    assert resultado is None


@patch("app.utils.correo.smtplib.SMTP_SSL")
@patch.dict(os.environ, {"SMTP_CORREO": "test@gmail.com", "SMTP_PASSWORD": "password123"})
def test_enviar_codigo_verificacion_exito(mock_smtp_ssl):
    mock_servidor = MagicMock()
    mock_smtp_ssl.return_value.__enter__.return_value = mock_servidor

    correo.enviar_codigo_verificacion(
        destinatario="usuario@example.com",
        nombre="Angel",
        codigo="123456"
    )

    mock_smtp_ssl.assert_called_once_with("smtp.gmail.com", 465)
    mock_servidor.login.assert_called_once()
    mock_servidor.sendmail.assert_called_once()


@patch.dict(os.environ, {"SMTP_CORREO": "", "SMTP_PASSWORD": ""}, clear=False)
def test_enviar_codigo_verificacion_sin_credenciales():
    with pytest.raises(RuntimeError):
        correo.enviar_codigo_verificacion(
            destinatario="usuario@example.com",
            nombre="Angel",
            codigo="123456"
        )