# tests/test_habitacion_service_unitario.py
from datetime import date, timedelta
import pytest
from fastapi import HTTPException
from unittest.mock import MagicMock, patch

from app.services import habitacion_service

def test_listar_habitaciones_fechas_incompletas():
    db = MagicMock()
    with pytest.raises(HTTPException) as exc:
        habitacion_service.listar_habitaciones(db, fecha_inicial=date.today())
    assert exc.value.status_code == 400

def test_listar_habitaciones_fechas_invalidas():
    db = MagicMock()
    hoy = date.today()
    with pytest.raises(HTTPException) as exc:
        habitacion_service.listar_habitaciones(
            db, 
            fecha_inicial=hoy, 
            fecha_final=hoy - timedelta(days=1)
        )
    assert exc.value.status_code == 400

@patch("app.services.habitacion_service.HabitacionOut.model_validate")
def test_listar_habitaciones_exito(mock_model_validate):
    db = MagicMock()
    habitacion_mock = MagicMock(id_habitacion=1, ocupada=False)
    db.query.return_value.order_by.return_value.filter.return_value.all.return_value = [habitacion_mock]
    
    item_mock = MagicMock()
    mock_model_validate.return_value = item_mock

    res = habitacion_service.listar_habitaciones(
        db, 
        id_hotel=1, 
        fecha_inicial=date.today(), 
        fecha_final=date.today() + timedelta(days=2)
    )
    
    assert len(res) == 1
    assert item_mock.disponible is True

def test_obtener_habitacion_no_encontrada():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None
    
    with pytest.raises(HTTPException) as exc:
        habitacion_service.obtener_habitacion(db, 999)
    assert exc.value.status_code == 404

@patch("app.services.habitacion_service.HabitacionOut.model_validate")
def test_obtener_habitacion_exito(mock_model_validate):
    db = MagicMock()
    # Cambiamos ocupada a False para que item.disponible sea True
    habitacion_mock = MagicMock(id_habitacion=1, ocupada=False)
    db.query.return_value.filter.return_value.first.return_value = habitacion_mock
    
    item_mock = MagicMock(disponible=True)
    mock_model_validate.return_value = item_mock

    res = habitacion_service.obtener_habitacion(db, 1)
    
    assert res == item_mock
    assert item_mock.disponible is True