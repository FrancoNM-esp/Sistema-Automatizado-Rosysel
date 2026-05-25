import os

class Config:
    SECRET_KEY = "rosysel_v1_secret_key"

    MYSQL_HOST = "localhost"
    MYSQL_USER = "root"
    MYSQL_PASSWORD = ""
    MYSQL_DATABASE = "rosysel"

    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "app", "static", "uploads")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024

    # APISPERU
    APISPERU_TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJlbWFpbCI6ImkyNTEzMjAyQGNvbnRpbmVudGFsLmVkdS5wZSJ9.CCbdJffA2E8L-lBNBfj-9n1gK32xty7Y6R5QyLDXJWk"
    APISPERU_DNI_URL = "https://dniruc.apisperu.com/api/v1/dni/"
    APISPERU_RUC_URL = "https://dniruc.apisperu.com/api/v1/ruc/"

    # MERCADO PAGO
    MP_ACCESS_TOKEN = "TEST-xxxxxxxxxxxxxxxx"
    MP_PUBLIC_KEY = "TEST-xxxxxxxxxxxxxxxx"
    
    MP_BACK_URL_SUCCESS = "http://127.0.0.1:5000/pago/exito"
    MP_BACK_URL_FAILURE = "http://127.0.0.1:5000/pago/error"
    MP_BACK_URL_PENDING = "http://127.0.0.1:5000/pago/pendiente"

    # CORREO / SMTP - BREVO
    MAIL_SERVER = os.getenv("MAIL_SERVER", "smtp-relay.brevo.com")
    MAIL_PORT = int(os.getenv("MAIL_PORT", 587))
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.getenv("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "")
    MAIL_DEFAULT_SENDER = os.getenv(
        "MAIL_DEFAULT_SENDER",
        "Rosysel V.G. <eblancasdelarosa@gmail.com>"
    )