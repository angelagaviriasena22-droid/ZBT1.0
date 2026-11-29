# tests/test_buscar_service_unitario.py
import pytest
from unittest.mock import MagicMock

from app.services import buscar_service
from app.models.depto import Depto
from app.models.destino import Destino

def test_normalizar():
    assert buscar_service.normalizar("Nariño") == "narino"
    assert buscar_service.normalizar("ÁÉÍÓÚ") == "aeiou"

def test_buscar_termino_vacio():
    db = MagicMock()
    resultado = buscar_service.buscar(db, "   ")
    assert resultado == {"departamentos": [], "destinos": []}

def test_buscar_con_coincidencias():
    db = MagicMock()
    
    depto1 = Depto(id_depto=1, nombre="Antioquia")
    depto2 = Depto(id_depto=2, nombre="Cundinamarca")
    
    destino1 = Destino(id_destino=10, nombre="Medellín", id_depto=1)
    destino2 = Destino(id_destino=20, nombre="Bogotá", id_depto=2)
    
    db.query.return_value.order_by.return_value.all.side_effect = [
        [depto1, depto2],
        [destino1, destino2]
    ]
    
    resultado = buscar_service.buscar(db, "antioquia")
    
    assert len(resultado["departamentos"]) == 1
    assert resultado["departamentos"][0].nombre == "Antioquia"
    assert len(resultado["destinos"]) == 1
    assert resultado["destinos"][0].nombre == "Medellín"