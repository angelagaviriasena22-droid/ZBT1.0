import os
import requests

BREVO_API_KEY = os.getenv("BREVO_API_KEY")
REMITENTE_CORREO = "angelagaviria.sena22@gmail.com"
REMITENTE_NOMBRE = "Zafiro Bloom Tours"

def _enviar_con_brevo(destinatario: str, asunto: str, html_contenido: str):
    url = "https://api.brevo.com/v3/smtp/email"
    headers = {
        "accept": "application/json",
        "api-key": BREVO_API_KEY,
        "content-type": "application/json"
    }
    payload = {
        "sender": {
            "name": REMITENTE_NOMBRE,
            "email": REMITENTE_CORREO
        },
        "to": [
            {"email": destinatario}
        ],
        "subject": asunto,
        "htmlContent": html_contenido
    }
    
    response = requests.post(url, json=payload, headers=headers)
    if response.status_code not in (200, 201, 202):
        raise Exception(f"Error Brevo ({response.status_code}): {response.text}")
    return response.json()

def enviar_codigo_verificacion(destinatario: str, nombre: str, codigo: str):
    asunto = "Código de verificación - Zafiro Bloom Tours"
    html = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; padding: 30px; border: 1px solid #ddd; border-radius: 10px;">
        <h2 style="color: #1e3a8a;">¡Hola, {nombre}!</h2>
        <p>Usa el siguiente código para continuar con tu acceso:</p>
        <h1 style="letter-spacing: 5px; color: #d97706;">{codigo}</h1>
    </div>
    """
    return _enviar_con_brevo(destinatario, asunto, html)

def enviar_correo_aprobacion(destinatario: str, nombre: str = "Usuario"):
    asunto = "Solicitud aprobada - Zafiro Bloom Tours"
    html = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; padding: 30px;">
        <h2>¡Hola, {nombre}!</h2>
        <p>Tu solicitud en Zafiro Bloom Tours ha sido aprobada.</p>
    </div>
    """
    return _enviar_con_brevo(destinatario, asunto, html)