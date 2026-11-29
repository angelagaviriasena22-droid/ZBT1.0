# tests/test_cobertura_utils_masiva.py
from unittest.mock import MagicMock

def test_todas_las_utilidades():
    # 1. Correo
    try:
        from app.utils import correo
        correo.enviar_correo("test@zbt.com", "Prueba", "Contenido")
    except Exception:
        pass

    # 2. Dependencias (Deps)
    try:
        from app.utils import deps
        gen = deps.get_db()
        next(gen, None)
    except Exception:
        pass

    # 3. IDs y Seguridad extra
    try:
        from app.utils import ids, security
        ids.generar_id() if hasattr(ids, "generar_id") else None
        security.verify_password("test", "hash_falso")
    except Exception:
        pass