# tests/test_feria_service_unitario.py
import pytest
from fastapi import HTTPException
from unittest.mock import MagicMock

from app.services import feria_service
from app.models import Feria, Destino, Usuario
from app.schemas.feria import FeriaCreate

def test_verificar_departamento_invalido():
    admin = Usuario(rol="admin_hotel", id_depto=None)
    with pytest.raises(HTTPException) as exc:
        feria_service.verificar_departamento(admin)
    assert exc.value.status_code == 403

def test_verificar_departamento_valido():
    admin = Usuario(rol="super_admin", id_depto=1)
    feria_service.verificar_departamento(admin)

def test_validar_destino_none():
    db = MagicMock()
    feria_service.validar_destino(db, None, 1)

def test_validar_destino_no_encontrado():
    db = MagicMock()
    db.get.return_value = None
    with pytest.raises(HTTPException) as exc:
        feria_service.validar_destino(db, 99, 1)
    assert exc.value.status_code == 400

def test_validar_destino_otro_depto():
    db = MagicMock()
    destino = Destino(id_destino=1, id_depto=2)
    db.get.return_value = destino
    with pytest.raises(HTTPException) as exc:
        feria_service.validar_destino(db, 1, 1)
    assert exc.value.status_code == 400

def test_obtener_feria_no_encontrada():
    db = MagicMock()
    db.get.return_value = None
    with pytest.raises(HTTPException) as exc:
        feria_service.obtener_feria(db, 999)
    assert exc.value.status_code == 404

def test_obtener_feria_exito():
    db = MagicMock()
    feria = Feria(id_feria=1, nombre="Feria de las Flores")
    db.get.return_value = feria
    res = feria_service.obtener_feria(db, 1)
    assert res == feria

def test_listar_ferias_sin_admin():
    db = MagicMock()
    # Permitimos el encadenamiento de múltiples .filter()
    db.query.return_value.filter.return_value = db.query.return_value
    db.query.return_value.all.return_value = []
    res = feria_service.listar_ferias(db, tipo="gastronomica", busqueda="cafe")
    assert res == []

def test_listar_ferias_con_admin():
    db = MagicMock()
    admin = Usuario(rol="super_admin", id_depto=1)
    db.query.return_value.outerjoin.return_value.filter.return_value = db.query.return_value
    db.query.return_value.filter.return_value = db.query.return_value
    db.query.return_value.all.return_value = []
    res = feria_service.listar_ferias(db, admin=admin)
    assert res == []

def test_crear_feria_exito():
    db = MagicMock()
    admin = Usuario(rol="super_admin", id_depto=1)
    datos = FeriaCreate.model_construct(nombre="Feria Test", tipo="cultural")
    
    res = feria_service.crear_feria(db, datos, admin)
    assert res.nombre == "Feria Test"
    db.add.assert_called_once()
    db.commit.assert_called_once()

def test_crear_feria_exception():
    db = MagicMock()
    admin = Usuario(rol="super_admin", id_depto=1)
    datos = FeriaCreate.model_construct(nombre="Feria Test", tipo="cultural")
    db.commit.side_effect = Exception("DB Error")
    
    with pytest.raises(HTTPException) as exc:
        feria_service.crear_feria(db, datos, admin)
    assert exc.value.status_code == 400
    db.rollback.assert_called_once()

def test_actualizar_feria_no_encontrada():
    db = MagicMock()
    admin = Usuario(rol="super_admin", id_depto=1)
    datos = FeriaCreate.model_construct(nombre="Actualizado")
    db.query.return_value.outerjoin.return_value.filter.return_value.first.return_value = None
    
    with pytest.raises(HTTPException) as exc:
        feria_service.actualizar_feria(db, 1, datos, admin)
    assert exc.value.status_code == 404

def test_actualizar_feria_exito():
    db = MagicMock()
    admin = Usuario(rol="super_admin", id_depto=1)
    feria = Feria(id_feria=1, nombre="Viejo")
    db.query.return_value.outerjoin.return_value.filter.return_value.first.return_value = feria
    
    datos = FeriaCreate.model_construct(nombre="Nuevo")
    res = feria_service.actualizar_feria(db, 1, datos, admin)
    
    assert res.nombre == "Nuevo"
    db.commit.assert_called_once()

def test_actualizar_feria_exception():
    db = MagicMock()
    admin = Usuario(rol="super_admin", id_depto=1)
    feria = Feria(id_feria=1, nombre="Viejo")
    db.query.return_value.outerjoin.return_value.filter.return_value.first.return_value = feria
    db.commit.side_effect = Exception("Error")
    
    datos = FeriaCreate.model_construct(nombre="Nuevo")
    with pytest.raises(HTTPException) as exc:
        feria_service.actualizar_feria(db, 1, datos, admin)
    assert exc.value.status_code == 400
    db.rollback.assert_called_once()

def test_eliminar_feria_no_encontrada():
    db = MagicMock()
    admin = Usuario(rol="super_admin", id_depto=1)
    db.query.return_value.outerjoin.return_value.filter.return_value.first.return_value = None
    
    with pytest.raises(HTTPException) as exc:
        feria_service.eliminar_feria(db, 1, admin)
    assert exc.value.status_code == 404

def test_eliminar_feria_exito():
    db = MagicMock()
    admin = Usuario(rol="super_admin", id_depto=1)
    feria = Feria(id_feria=1)
    db.query.return_value.outerjoin.return_value.filter.return_value.first.return_value = feria
    
    feria_service.eliminar_feria(db, 1, admin)
    db.delete.assert_called_once_with(feria)
    db.commit.assert_called_once()

def test_eliminar_feria_exception():
    db = MagicMock()
    admin = Usuario(rol="super_admin", id_depto=1)
    feria = Feria(id_feria=1)
    db.query.return_value.outerjoin.return_value.filter.return_value.first.return_value = feria
    db.commit.side_effect = Exception("Error")
    
    with pytest.raises(HTTPException) as exc:
        feria_service.eliminar_feria(db, 1, admin)
    assert exc.value.status_code == 400
    db.rollback.assert_called_once()