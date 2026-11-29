# tests/test_viaje_service_unitario.py
from datetime import date, timedelta
from decimal import Decimal
import pytest
from fastapi import HTTPException
from unittest.mock import MagicMock

from app.services import viaje_service
from app.schemas.viaje_personalizado import ViajeCrear, HabitacionPedida, SugerirPeticion

def test_ocupadas():
    db = MagicMock()
    db.execute.return_value = [(1,), (2,)]
    res = viaje_service._ocupadas(db, date.today(), date.today() + timedelta(days=3))
    assert res == {1, 2}

def test_finalizar_vencidos():
    db = MagicMock()
    viaje_service.finalizar_vencidos(db)
    db.commit.assert_called_once()

def test_crear_viaje_hotel_no_encontrado():
    db = MagicMock()
    db.get.return_value = None
    usuario = MagicMock()
    
    # Usamos model_construct para evitar errores por campos internos de Pydantic
    datos = ViajeCrear.model_construct(
        id_hotel=999,
        fecha_inicial=date.today(), 
        fecha_final=date.today() + timedelta(days=2),
        num_personas=2, 
        habitaciones=[]
    )
    
    with pytest.raises(HTTPException) as exc:
        viaje_service.crear_viaje(db, usuario, datos)
    assert exc.value.status_code == 404

def test_crear_viaje_habitacion_duplicada():
    db = MagicMock()
    hotel = MagicMock(activo=True, id_hotel=1)
    db.get.return_value = hotel
    usuario = MagicMock()
    datos = ViajeCrear.model_construct(
        id_hotel=1, 
        fecha_inicial=date.today(), 
        fecha_final=date.today() + timedelta(days=2),
        num_personas=2,
        habitaciones=[
            HabitacionPedida(id_habitacion=10, personas=1),
            HabitacionPedida(id_habitacion=10, personas=1)
        ]
    )
    with pytest.raises(HTTPException) as exc:
        viaje_service.crear_viaje(db, usuario, datos)
    assert exc.value.status_code == 400

def test_sugerir_fechas_invalidas():
    db = MagicMock()
    datos = SugerirPeticion.model_construct(
        id_hotel=1,
        fecha_inicial=date.today() + timedelta(days=2),
        fecha_final=date.today(),
        num_personas=2
    )
    with pytest.raises(HTTPException) as exc:
        viaje_service.sugerir(db, datos)
    assert exc.value.status_code == 400

def test_sugerir_sin_capacidad():
    db = MagicMock()
    db.query.return_value.filter.return_value.all.return_value = []
    datos = SugerirPeticion.model_construct(
        id_hotel=1,
        fecha_inicial=date.today(),
        fecha_final=date.today() + timedelta(days=2),
        num_personas=10
    )
    res = viaje_service.sugerir(db, datos)
    assert res.posible is False

def test_cancelar_viaje_no_encontrado():
    db = MagicMock()
    db.get.return_value = None
    usuario = MagicMock(id_usuario=1)
    with pytest.raises(HTTPException) as exc:
        viaje_service.cancelar_viaje(db, usuario, 999)
    assert exc.value.status_code == 404