@echo off
set "MAIL_SERVER=smtp-relay.brevo.com"
set "MAIL_PORT=587"
set "MAIL_USERNAME=TU_USUARIO_SMTP_BREVO"
set "MAIL_PASSWORD=TU_CLAVE_SMTP_BREVO"
set "MAIL_DEFAULT_SENDER=Instituto Continental <i2513406@continental.edu.pe>"

python app.py
pause