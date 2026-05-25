import os
import uuid
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "pdf"}


def archivo_permitido(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def guardar_archivo(file, carpeta_destino, upload_folder):
    if not file or file.filename == "":
        return None

    if not archivo_permitido(file.filename):
        return None

    nombre_seguro = secure_filename(file.filename)
    extension = nombre_seguro.rsplit(".", 1)[1].lower()
    nombre_unico = f"{uuid.uuid4().hex}.{extension}"

    ruta_carpeta = os.path.join(upload_folder, carpeta_destino)
    os.makedirs(ruta_carpeta, exist_ok=True)

    ruta_absoluta = os.path.join(ruta_carpeta, nombre_unico)
    file.save(ruta_absoluta)

    ruta_relativa = f"uploads/{carpeta_destino}/{nombre_unico}"
    return ruta_relativa