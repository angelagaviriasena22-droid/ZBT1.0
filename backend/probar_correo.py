import os
import requests
from dotenv import load_dotenv

load_dotenv()

BREVO_API_KEY = os.getenv("BREVO_API_KEY")
print(f"Clave leída: {BREVO_API_KEY[:10]}..." if BREVO_API_KEY else "¡CLAVE NO ENCONTRADA!")

url = "https://api.brevo.com/v3/smtp/email"
headers = {
    "accept": "application/json",
    "api-key": BREVO_API_KEY,
    "content-type": "application/json"
}
payload = {
    "sender": {"name": "Zafiro Bloom Tours", "email": "angelagaviria.sena22@gmail.com"},
    "to": [{"email": "angelasofiagaviriaco@gmail.com"}],
    "subject": "Prueba Brevo",
    "htmlContent": "<h1>¡Funciona!</h1>"
}

response = requests.post(url, json=payload, headers=headers)
print("Código de estado:", response.status_code)
print("Respuesta de Brevo:", response.text)