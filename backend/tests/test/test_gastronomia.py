# tests/test_gastronomia_service_unitario.py
import pytest
from unittest.mock import MagicMock

from app.services import gastronomia_service
from app.models.gastronomia import Gastronomia

def test_listar_gastronomia_sin_destino():
    db = MagicMock()
    gastronomia_mock = Gastronomia(id_gastronomia=1, id_destino=1)
    db.query.return_value.all.return_value = [gastronomia_mock]

    resultado = gastronomia_service.listar_gastronomia(db, id_destino=None)
    
    assert len(resultado) == 1
    db.query.assert_called_once_with(Gastronomia)

def test_listar_gastronomia_con_destino():
    db = MagicMock()
    gastronomia_mock = Gastronomia(id_gastronomia=2, id_destino=5)
    db.query.return_value.filter.return_value.all.return_value = [gastronomia_mock]

    resultado = gastronomia_service.listar_gastronomia(db, id_destino=5)
    
    assert len(resultado) == 1
    assert resultado[0].id_destino == 5
    db.query.assert_called_once_with(Gastronomia)