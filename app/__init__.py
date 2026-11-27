# app/__init__.py
# Fábrica do app (create_app): monta o Flask, liga as extensões,
# registra os controllers (blueprints), os comandos e as páginas de erro.

from flask import Flask, render_template
from flask_wtf.csrf import CSRFError

from config import Config
from app.extensions import csrf, db, login_gerente


def create_app():
    # --- 1. Cria o app e carrega as configurações do config.py ---
    app = Flask(__name__)
    app.config.from_object(Config)

    # --- 2. Liga as extensões a este app ---
    db.init_app(app)
    csrf.init_app(app)
    login_gerente.init_app(app)
    login_gerente.login_view = "auth.login"  # para onde vai quem tenta abrir o painel sem login
    login_gerente.login_message = "Entre para acessar o painel."
    login_gerente.login_message_category = "error"
    login_gerente.session_protection = "strong"  # troca a sessão se o navegador mudar

    # --- 3. Importa os models (o Flask-SQLAlchemy precisa conhecê-los) ---
    from app import models  # noqa: F401

    # --- 4. Registra os controllers (cada blueprint é um grupo de rotas) ---
    from app.controllers.admin import admin_bp
    from app.controllers.auth import auth_bp
    from app.controllers.public import public_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    # --- 5. Registra os comandos de terminal (flask create-admin, flask seed-categories) ---
    from app.commands import register_commands

    register_commands(app)

    # --- 6. Páginas de erro em português e sem detalhes técnicos (RNF21) ---
    def error_page(code, title, message):
        return render_template("errors/error.html", code=code, title=title, message=message), code

    @app.errorhandler(404)
    def not_found(error):
        return error_page(404, "Página não encontrada", "O endereço pode estar errado ou o tema saiu do ar.")

    @app.errorhandler(413)
    def too_large(error):
        return error_page(413, "Arquivo muito grande", "A imagem precisa ter no máximo 2 MB.")

    @app.errorhandler(CSRFError)
    def csrf_error(error):
        return error_page(400, "Formulário expirado", "Volte, recarregue a página e tente de novo.")

    @app.errorhandler(500)
    def server_error(error):
        db.session.rollback()  # desfaz qualquer operação pela metade no banco
        return error_page(500, "Algo deu errado", "Tente de novo em alguns minutos.")

    # --- 7. Cabeçalhos de segurança em toda resposta (RNF22) ---
    @app.after_request
    def security_headers(response):
        # CSP: o navegador só carrega arquivos do próprio site e as fontes do Google.
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "style-src 'self' https://fonts.googleapis.com; "
            "font-src https://fonts.gstatic.com; "
            "img-src 'self' data:; "
            "frame-ancestors 'none'"
        )
        response.headers["X-Frame-Options"] = "DENY"  # ninguém coloca o site dentro de um iframe
        response.headers["X-Content-Type-Options"] = "nosniff"  # o navegador não "adivinha" o tipo do arquivo
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    return app
