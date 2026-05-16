from fastapi_mail import ConnectionConfig

conf = ConnectionConfig(
    MAIL_USERNAME="gogogo123690@gmail.com",
    MAIL_PASSWORD="narc dquh bqbi svwn",
    MAIL_FROM="gogogo123690@gmail.com",
    MAIL_PORT=587,
    MAIL_SERVER="smtp.gmail.com",
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
)