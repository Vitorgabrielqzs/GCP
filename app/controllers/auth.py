# app/controllers/auth.py
# Login e logout do painel. Endereços: /painel/login e /painel/sair.

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app.extensions import db
from app.forms import LoginForm
from app.models import Admin

auth_bp = Blueprint("auth", __name__, url_prefix="/painel")


# --- Login ---
# GET mostra o formulário; POST confere e-mail e senha.
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    # Quem já está logado vai direto para o painel.
    if current_user.is_authenticated:
        return redirect(url_for("admin.theme_list"))

    form = LoginForm()
    # validate_on_submit: só é True num POST com campos válidos e token CSRF correto.
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        admin = db.session.scalar(db.select(Admin).where(Admin.email == email))

        if admin and admin.check_password(form.password.data):
            login_user(admin)  # grava o id do admin no cookie de sessão
            return redirect(url_for("admin.theme_list"))

        # Mesma mensagem para e-mail ou senha errados: não revela qual dos dois errou.
        flash("E-mail ou senha incorretos.", "error")

    return render_template("auth/login.html", form=form)


# --- Logout ---
# Só por POST (botão com token CSRF), para um link externo não conseguir deslogar você.
@auth_bp.route("/sair", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Você saiu do painel.", "success")
    return redirect(url_for("auth.login"))
