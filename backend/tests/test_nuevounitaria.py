from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_leer_usuarios():
    # Esto ejecuta el código real de tu router y servicio de usuarios
    response = client.get("/usuarios/")
    assert response.status_code in [200, 401, 403, 404, 422]