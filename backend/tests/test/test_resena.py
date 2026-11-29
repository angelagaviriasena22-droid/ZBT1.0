# tests/test_resena_service_unitario.py
from datetime import date, datetime
import pytest
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from unittest.mock import MagicMock, patch

from app.services import resena_service
from app.models import Usuario, Resena, ViajePersonalizado, Hotel, Destino
from app.schemas.resena import ResenaCrear

def test_autor_con_apellidos():
    usuario_str = Usuario(nombre="Ana", apellidos="Pérez Gómez")
    assert resena_service._autor(usuario_str) == "Ana P."

def test_autor_sin_apellidos():
    usuario = Usuario(nombre="Ana", apellidos=None)
    assert resena_service._autor(usuario) == "Ana"

@patch("app.services.resena_service.finalizar_vencidos")
def test_crear_resena_viaje_no_encontrado(mock_finalizar):
    db = MagicMock()
    usuario = Usuario(id_usuario=1)
    db.get.return_value = None
    
    datos = ResenaCrear.model_construct(id_vp=10, calificacion=5, comentario="Excelente")
    
    with pytest.raises(HTTPException) as exc:
        resena_service.crear_resena(db, usuario, datos)
    assert exc.value.status_code == 404

@patch("app.services.resena_service.finalizar_vencidos")
def test_crear_resena_viaje_no_finalizado(mock_finalizar):
    db = MagicMock()
    usuario = Usuario(id_usuario=1)
    viaje = ViajePersonalizado(id_vp=10, id_usuario=1, estado="reservado")
    db.get.return_value = viaje
    
    datos = ResenaCrear.model_construct(id_vp=10, calificacion=5, comentario="Excelente")
    
    with pytest.raises(HTTPException) as exc:
        resena_service.crear_resena(db, usuario, datos)
    assert exc.value.status_code == 400

@patch("app.services.resena_service.finalizar_vencidos")
def test_crear_resena_ya_existe(mock_finalizar):
    db = MagicMock()
    usuario = Usuario(id_usuario=1)
    viaje = ViajePersonalizado(id_vp=10, id_usuario=1, estado="finalizado")
    db.get.return_value = viaje
    db.query.return_value.filter.return_value.first.return_value = Resena()
    
    datos = ResenaCrear.model_construct(id_vp=10, calificacion=5, comentario="Excelente")
    
    with pytest.raises(HTTPException) as exc:
        resena_service.crear_resena(db, usuario, datos)
    assert exc.value.status_code == 409

@patch("app.services.resena_service.ResenaOut")
@patch("app.services.resena_service.finalizar_vencidos")
def test_crear_resena_exito(mock_finalizar, mock_resena_out):
    db = MagicMock()
    usuario = Usuario(id_usuario=1, nombre="Ana", apellidos="Pérez")
    viaje = ViajePersonalizado(id_vp=10, id_usuario=1, id_hotel=2, estado="finalizado")
    db.get.return_value = viaje
    db.query.return_value.filter.return_value.first.return_value = None
    
    mock_out_instance = MagicMock()
    mock_resena_out.return_value = mock_out_instance
    
    datos = ResenaCrear.model_construct(id_vp=10, calificacion=5, comentario="Excelente")
    
    res = resena_service.crear_resena(db, usuario, datos)
    assert res == mock_out_instance
    db.commit.assert_called_once()

@patch("app.services.resena_service.finalizar_vencidos")
def test_crear_resena_integrity_error(mock_finalizar):
    db = MagicMock()
    usuario = Usuario(id_usuario=1, nombre="Ana", apellidos="Pérez")
    viaje = ViajePersonalizado(id_vp=10, id_usuario=1, id_hotel=2, estado="finalizado")
    db.get.return_value = viaje
    db.query.return_value.filter.return_value.first.return_value = None
    db.commit.side_effect = IntegrityError("stmt", "params", "orig")
    
    datos = ResenaCrear.model_construct(id_vp=10, calificacion=5, comentario="Excelente")
    
    with pytest.raises(HTTPException) as exc:
        resena_service.crear_resena(db, usuario, datos)
    assert exc.value.status_code == 409
    db.rollback.assert_called_once()

@patch("app.services.resena_service.ResenaOut")
def test_listar_por_hotel(mock_resena_out):
    db = MagicMock()
    resena = Resena(id_resena=1, id_vp=10, id_hotel=2, calificacion=4, comentario="Bueno", fecha_registro=datetime.now())
    usuario = Usuario(nombre="Juan", apellidos="Gómez")
    db.query.return_value.join.return_value.filter.return_value.order_by.return_value.all.return_value = [(resena, usuario)]
    
    mock_out = MagicMock()
    mock_resena_out.return_value = mock_out

    resultado = resena_service.listar_por_hotel(db, 2)
    assert len(resultado) == 1
    assert resultado[0] == mock_out

def test_viajes_calificados():
    db = MagicMock()
    db.query.return_value.filter.return_value.all.return_value = [(10,), (15,)]
    usuario = Usuario(id_usuario=1)
    
    res = resena_service.viajes_calificados(db, usuario)
    assert res == [10, 15]

@patch("app.services.resena_service.ResenaPublicaOut")
def test_recientes(mock_resena_publica_out):
    db = MagicMock()
    resena = Resena(id_resena=1, calificacion=5, comentario="Top", fecha_registro=datetime.now())
    usuario = Usuario(nombre="Maria", apellidos="Lopez")
    hotel = Hotel(id_hotel=1, nombre="Hotel Sol")
    destino = Destino(id_destino=1, nombre="Cartagena")
    
    db.query.return_value.join.return_value.join.return_value.join.return_value.order_by.return_value.limit.return_value.all.return_value = [
        (resena, usuario, hotel, destino)
    ]
    
    mock_out = MagicMock()
    mock_resena_publica_out.return_value = mock_out

    res = resena_service.recientes(db, limite=1)
    assert len(res) == 1
    assert res[0] == mock_out

@patch("app.services.resena_service.finalizar_vencidos")
def test_pendientes(mock_finalizar):
    db = MagicMock()
    usuario = Usuario(id_usuario=1)
    viaje = ViajePersonalizado(id_vp=5, fecha_inicial=date.today(), fecha_final=date.today())
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [viaje]
    
    res = resena_service.pendientes(db, usuario, 2)
    assert len(res) == 1
    assert res[0].id_vp == 5