# tests/test_panel_service_unitario.py
from datetime import date
import pytest
from fastapi import HTTPException
from unittest.mock import MagicMock, patch

from app.services import panel_service
from app.models import Hotel, Usuario, Habitacion, ViajePersonalizado, ViajeHabitacion
from app.models.destino import Destino
from app.schemas.panel import HotelEditar, HabitacionCrear, HabitacionEditar

def test_mis_hoteles_super_admin_sin_depto():
    db = MagicMock()
    usuario = Usuario(rol="super_admin", id_depto=None)
    
    with pytest.raises(HTTPException) as exc:
        panel_service.mis_hoteles(db, usuario)
    assert exc.value.status_code == 403

def test_mis_hoteles_super_admin_con_depto():
    db = MagicMock()
    usuario = Usuario(rol="super_admin", id_depto=1)
    
    db.query.return_value.filter.return_value.join.return_value.filter.return_value.order_by.return_value.all.return_value = []
    
    res = panel_service.mis_hoteles(db, usuario)
    assert res == []

def test_mis_hoteles_propietario():
    db = MagicMock()
    usuario = Usuario(rol="admin_hotel", id_usuario=5)
    
    db.query.return_value.filter.return_value.filter.return_value.order_by.return_value.all.return_value = []
    
    res = panel_service.mis_hoteles(db, usuario)
    assert res == []

def test_hotel_propio_no_encontrado():
    db = MagicMock()
    usuario = Usuario(rol="admin_hotel", id_usuario=5)
    db.query.return_value.filter.return_value.filter.return_value.first.return_value = None
    
    with pytest.raises(HTTPException) as exc:
        panel_service.hotel_propio(db, usuario, 1)
    assert exc.value.status_code == 404

def test_hotel_propio_super_admin_sin_depto():
    db = MagicMock()
    usuario = Usuario(rol="super_admin", id_depto=None)
    
    with pytest.raises(HTTPException) as exc:
        panel_service.hotel_propio(db, usuario, 1)
    assert exc.value.status_code == 403

def test_hotel_propio_super_admin_valido():
    db = MagicMock()
    usuario = Usuario(rol="super_admin", id_depto=1)
    hotel = Hotel(id_hotel=1, nombre="Hotel Test")
    
    db.query.return_value.filter.return_value.join.return_value.filter.return_value.first.return_value = hotel
    
    res = panel_service.hotel_propio(db, usuario, 1)
    assert res == hotel

@patch("app.services.panel_service.hotel_propio")
def test_editar_hotel(mock_hotel_propio):
    db = MagicMock()
    usuario = Usuario(rol="admin_hotel")
    hotel = Hotel(id_hotel=1, nombre="Viejo")
    mock_hotel_propio.return_value = hotel
    
    datos = HotelEditar.model_construct(nombre="Nuevo")
    res = panel_service.editar_hotel(db, usuario, 1, datos)
    
    assert res.nombre == "Nuevo"
    db.commit.assert_called_once()

@patch("app.services.panel_service.hotel_propio")
def test_habitaciones_de(mock_hotel_propio):
    db = MagicMock()
    usuario = Usuario(rol="admin_hotel")
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = []
    
    res = panel_service.habitaciones_de(db, usuario, 1)
    assert res == []

@patch("app.services.panel_service.hotel_propio")
def test_crear_habitacion(mock_hotel_propio):
    db = MagicMock()
    usuario = Usuario(rol="admin_hotel")
    
    datos = HabitacionCrear.model_construct(nombre="Dobles", capacidad=2, precio=100)
    res = panel_service.crear_habitacion(db, usuario, 1, datos)
    
    assert res.id_hotel == 1
    db.add.assert_called_once()
    db.commit.assert_called_once()

def test_habitacion_propia_no_encontrada():
    db = MagicMock()
    usuario = Usuario(rol="admin_hotel")
    db.get.return_value = None
    
    with pytest.raises(HTTPException) as exc:
        panel_service._habitacion_propia(db, usuario, 10)
    assert exc.value.status_code == 404

@patch("app.services.panel_service.hotel_propio")
def test_editar_habitacion(mock_hotel_propio):
    db = MagicMock()
    usuario = Usuario(rol="admin_hotel")
    habitacion = Habitacion(id_habitacion=1, id_hotel=1, nombre="Antigua")
    db.get.return_value = habitacion
    
    datos = HabitacionEditar.model_construct(nombre="Moderna")
    res = panel_service.editar_habitacion(db, usuario, 1, datos)
    
    assert res.nombre == "Moderna"
    db.commit.assert_called_once()

@patch("app.services.panel_service.hotel_propio")
def test_desactivar_habitacion_con_reservas_activas(mock_hotel_propio):
    db = MagicMock()
    usuario = Usuario(rol="admin_hotel")
    habitacion = Habitacion(id_habitacion=1, id_hotel=1, activa=True)
    db.get.return_value = habitacion
    
    db.query.return_value.filter.return_value.first.return_value = ViajeHabitacion(id_vh=1)
    
    with pytest.raises(HTTPException) as exc:
        panel_service.desactivar_habitacion(db, usuario, 1)
    assert exc.value.status_code == 409

@patch("app.services.panel_service.hotel_propio")
def test_desactivar_habitacion_exito(mock_hotel_propio):
    db = MagicMock()
    usuario = Usuario(rol="admin_hotel")
    habitacion = Habitacion(id_habitacion=1, id_hotel=1, activa=True)
    db.get.return_value = habitacion
    
    db.query.return_value.filter.return_value.first.return_value = None
    
    panel_service.desactivar_habitacion(db, usuario, 1)
    assert habitacion.activa is False
    db.commit.assert_called_once()

@patch("app.services.panel_service.hotel_propio")
def test_reservas_del_hotel(mock_hotel_propio):
    db = MagicMock()
    usuario = Usuario(rol="admin_hotel")
    
    viaje = ViajePersonalizado(
        id_vp=1,
        id_usuario=10,
        id_hotel=1,
        fecha_inicial=date.today(),
        fecha_final=date.today(),
        num_personas=2,
        precio=200,
        estado="reservado",
        habitaciones=[]
    )
    cliente = Usuario(id_usuario=10, nombre="Carlos", apellidos="Gómez", correo="carlos@test.com")
    
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [viaje]
    db.get.return_value = cliente
    
    res = panel_service.reservas_del_hotel(db, usuario, 1)
    assert len(res) == 1
    assert res[0].cliente == "Carlos Gómez"
    assert res[0].correo_cliente == "carlos@test.com"