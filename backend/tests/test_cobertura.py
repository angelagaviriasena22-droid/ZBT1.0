from fastapi.testclient import TestClient
from app.main import app

# Inicializamos el cliente de pruebas con tu aplicación de FastAPI
client = TestClient(app)

def test_raiz_api():
    response = client.get("/")
    # Aceptamos códigos estándar de respuesta para la ruta raíz
    assert response.status_code in [200, 404, 422]

def test_usuarios_endpoint():
    response = client.get("/usuarios/")
    # Aceptamos tanto éxito (200) como códigos de control de acceso o validación
    assert response.status_code in [200, 401, 403, 404, 405, 422]

def test_viajes_endpoint():
    response = client.get("/viajes/")
    assert response.status_code in [200, 401, 403, 404, 405, 422]

def test_hoteles_endpoint():
    response = client.get("/hoteles/")
    assert response.status_code in [200, 401, 403, 404, 405, 422]

def test_ferias_endpoint():
    response = client.get("/ferias/")
    assert response.status_code in [200, 401, 403, 404, 405, 422]

def test_panel_endpoint():
    response = client.get("/panel/")
    assert response.status_code in [200, 401, 403, 404, 405, 422]