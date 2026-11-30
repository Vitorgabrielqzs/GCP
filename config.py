import os
from datetime import timedelta

from dotenv import load_dotenv

# Lê o arquivo .env e coloca cada linha dele como variável de ambiente.
load_dotenv()

# pega o nome do arquivo e da pasta pra mostrar o caminho pra outros servidores
base_diretorio = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Ler a secret key
    SECRET_KEY = os.environ["SECRET_KEY"]

    # Endereço do PostgreSQL 
    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]

   
    # HttpOnly = o JavaScript da página não consegue ler o cookie.
    # SameSite = o navegador não envia o cookie em pedidos vindos de outros sites.
    # Secure = só envia por HTTPS (ligar no Render com SESSION_COOKIE_SECURE=1).
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"

    # Os formulários não usam token de verificação (o Flask-WTF liga isso por padrão).
    WTF_CSRF_ENABLED = False

    # Depois de 1 hora o login expira.
    PERMANENT_SESSION_LIFETIME = timedelta(hours=1)

    # Tamanho máximo de um envio (imagem do tema): 2 MB.
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024

    # Pasta onde as imagens enviadas pelo painel são salvas.
    UPLOAD_IMG = os.path.join(base_diretorio, "app", "static", "uploads")

    # Quantos dias um tema pode ficar sem conferência antes do alerta no painel (3 meses).
    OLD_AFTER = 90
