# Comandos de terminal. Rodam com o .venv ativo, na pasta do projeto:
#   flask create-admin      -> cria o administrador (não existe tela de cadastro)
#   flask seed-categories   -> cria as 4 categorias iniciais, se ainda não existirem

import click
from flask.cli import with_appcontext

from app.extensions import db
from app.models import Admin, Category


@click.command("create-admin")
@with_appcontext
def create_admin():
    """Pergunta nome, e-mail e senha no terminal e cria o administrador."""
    name = click.prompt("Nome")
    email = click.prompt("E-mail").strip().lower()
    # hide_input esconde a senha; confirmation_prompt pede para digitar duas vezes.
    password = click.prompt("Senha", hide_input=True, confirmation_prompt=True)

    if len(password) < 8:
        raise click.ClickException("A senha precisa ter pelo menos 8 caracteres.")

    if db.session.scalar(db.select(Admin).where(Admin.email == email)):
        raise click.ClickException("Já existe um administrador com esse e-mail.")

    admin = Admin(name=name, email=email)
    admin.set_password(password)  # guarda só o hash, nunca a senha (RNF03)
    db.session.add(admin)
    db.session.commit()
    click.echo(f"Administrador {email} criado.")


@click.command("seed-categories")
@with_appcontext
def seed_categories():
    """Cria as categorias iniciais. Se uma já existir (mesmo slug), pula."""
    initial = [
        ("Benefícios", "beneficios", 1),
        ("Moradia", "moradia", 2),
        ("Documentos", "documentos", 3),
        ("Deveres", "deveres", 4),
    ]
    created = 0
    for name, slug, position in initial:
        exists = db.session.scalar(db.select(Category).where(Category.slug == slug))
        if not exists:
            db.session.add(Category(name=name, slug=slug, position=position))
            created += 1
    db.session.commit()
    click.echo(f"{created} categoria(s) criada(s).")


def register_commands(app):
    """Liga os comandos acima ao "flask" do terminal."""
    app.cli.add_command(create_admin)
    app.cli.add_command(seed_categories)
