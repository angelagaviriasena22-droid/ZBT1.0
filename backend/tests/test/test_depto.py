# tests/test_depto_service_unitario.py
import pytest
from fastapi import HTTPException
from unittest.mock import MagicMock

from app.services import depto_service
from app.models.depto import Depto
from app.models.destino import Destino

def test_listar_deptos():
    db = MagicMock()
    depto_mock = Depto(id_depto=1, nombre="Antioquia")
    db.query.return_value.all.return_value = [depto_mock]

    resultado = depto_service.listar_deptos(db)
    assert len(resultado) == 1
    assert resultado[0].nombre == "Antioquia"

def test_obtener_depto_no_encontrado():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc:
        depto_service.obtener_depto(db, 999)
    assert exc.value.status_code == 404

def test_obtener_depto_exito():
    db = MagicMock()
    depto_mock = Depto(id_depto=1, nombre="Antioquia")
    db.query.return_value.filter.return_value.first.return_value = depto_mock

    resultado = depto_service.obtener_depto(db, 1)
    assert resultado.nombre == "Antioquia"

def test_obtener_depto_con_destinos():
    db = MagicMock()
    depto_mock = Depto(
        id_depto=1, 
        nombre="Antioquia", 
        foto_referencia="foto.jpg", 
        descripcion="Desc"
    )
    destino_mock = Destino(
        id_destino=10, 
        nombre="Medellín", 
        foto_referencia="med.jpg", 
        id_depto=1
    )
    
    db.query.return_value.filter.return_value.first.return_value = depto_mock
    db.query.return_value.filter.return_value.all.return_value = [destino_mock]

    resultado = depto_service.obtener_depto_con_destinos(db, 1)
    
    assert resultado["id_depto"] == 1
    assert resultado["nombre"] == "Antioquia"
    assert len(resultado["destinos"]) == 1
    assert resultado["destinos"][0]["nombre"] == "Medellín"