# backend-seguro

FastAPI backend seguro (ejemplo educativo).

Requisitos:
- Python 3.10+
- Crear un entorno virtual

Pasos:
1. Copiar `.env.example` a `.env` y editar `JWT_SECRET`.
2. Crear/activar virtualenv:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Levantar:
   ```bash
   uvicorn main:app --reload
   ```
La API quedará en `http://127.0.0.1:8000`.
