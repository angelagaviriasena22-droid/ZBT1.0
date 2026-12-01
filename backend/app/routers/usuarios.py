from app.utils.correo import enviar_codigo_recuperacion  # Asegúrate de importar esto arriba si no está

@router.post("/forgot-password")
def forgot_password(datos: ForgotPasswordRequest, db: Session = Depends(get_db)):
    # 1. Verificar si el usuario existe
    usuario = db.query(Usuario).filter(Usuario.correo == datos.correo).first()
    if not usuario:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="El correo no está registrado.")

    # 2. Generar código de 6 dígitos y expiración de 10 minutos
    codigo = str(random.randint(100000, 999999))
    usuario.reset_code = codigo
    usuario.reset_expires = datetime.utcnow() + timedelta(minutes=10)
    db.commit()

    # 3. Enviar correo usando la pasarela centralizada de Brevo
    try:
        enviar_codigo_recuperacion(
            destinatario=datos.correo,
            nombre=usuario.nombre,
            codigo=codigo
        )
    except Exception as e:
        print(f"Error al enviar correo con Brevo: {e}")
        print(f"🔑 [Respaldo en Terminal] Código para {datos.correo}: {codigo}")
        raise HTTPException(status_code=500, detail="No se pudo enviar el correo de recuperación.")

    return {"success": True, "message": "Código enviado al correo con éxito."}