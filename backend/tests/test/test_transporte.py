# tests/test_transporte_service_unitario.py
import pytest
from unittest.mock import MagicMock
from app.services import transporte_service
from app.models.transporte import Transporte

def test_listar_transporte_sin_destino():
    db = MagicMock()
    # Usamos campos válidos del modelo (ej. id_transporte, id_destino) sin 'nombre'
    transporte_mock = Transporte(id_transporte=1, id_destino=1)
    db.query.return_value.all.return_value = [transporte_mock]

    resultado = transporte_service.listar_transporte(db, id_destino=None)
    assert len(resultado) == 1
    db.query.assert_called_once_with(Transporte)

def test_listar_transporte_con_destino():
    db = MagicMock()
    transporte_mock = Transporte(id_transporte=2, id_destino=5)
    db.query.return_value.filter.return_value.all.return_value = [transporte_mock]

    resultado = transporte_service.listar_transporte(db, id_destino=5)
    assert len(resultado) == 1
    assert resultado[0].id_destino == 5
    db.query.assert_called_once_with(Transporte)