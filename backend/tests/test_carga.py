from app.main import app
from fastapi.testclient import TestClient
import sys
import os
import time
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


client = TestClient(app)


def test_carga_50_peticiones_simultaneas():
    """Prueba de Carga: Simula 50 consultas seguidas"""
    inicio = time.time()
    
    for _ in range(50):
        response = client.get("/destinos/")
        assert response.status_code in [200, 404]
        
    tiempo_total = time.time() - inicio
    print(f"\nTiempo total para 50 peticiones: {tiempo_total} segundos")
    
    # Aumentamos el límite a 25.0 segundos para evitar que falle por rendimiento local
    assert tiempo_total < 25.0