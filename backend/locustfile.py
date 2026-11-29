from locust import HttpUser, task, between

class UsuarioAutenticado(HttpUser):
    host = "http://127.0.0.1:8000"
    wait_time = between(1, 3)

    def on_start(self):
        """Se ejecuta al iniciar cada usuario virtual. Inicia sesión y guarda el token."""
        response = self.client.post("/usuarios/login", json={
            "correo": "superadmin_sucre@gmail.com",
            "contrasena": "sucre"
        })
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token") or data.get("token")
            self.client.headers = {"Authorization": f"Bearer {token}"}
        else:
            print(f"Error al autenticar ({response.status_code}):", response.text)

    @task(3)
    def consultar_destinos(self):
        self.client.get("/destinos/")

    @task(1)
    def consultar_hoteles(self):
        self.client.get("/hoteles/?id_destino=2")