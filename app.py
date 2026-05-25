from app import create_app
import os

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)

os.makedirs("app/static/uploads/comprobantes", exist_ok=True)
os.makedirs("app/static/uploads/evidencias_envio", exist_ok=True)