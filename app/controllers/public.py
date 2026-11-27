# Rotas públicas: página inicial (com filtro por categoria), página do tema e busca.
# Os endereços ficam em português porque são o que o visitante vê na barra do navegador.

from flask import Blueprint, render_template, request

from app.extensions import db
from app.models import Category, Theme

public_bp = Blueprint("public", __name__)


def published_themes():
    """Consulta base: só temas publicados, em ordem alfabética.
    Rascunho nunca aparece no site público."""
    return db.select(Theme).where(Theme.status == Theme.STATUS_PUBLISHED).order_by(Theme.title)


# --- Página inicial: busca em destaque, faixa de categorias e grade de temas ---
# Filtro: /?categoria=moradia mostra só os temas daquela categoria.
@public_bp.route("/")
def home():
    categories = db.session.scalars(db.select(Category).order_by(Category.position, Category.name)).all()

    # Procura a categoria escolhida na lista (se o slug não existir, mostra todas).
    selected_slug = request.args.get("categoria", "").strip()
    selected = next((c for c in categories if c.slug == selected_slug), None)

    query = published_themes()
    if selected:
        query = query.where(Theme.category_id == selected.id)
    themes = db.session.scalars(query).all()

    return render_template("public/home.html", categories=categories, selected=selected, themes=themes)


# --- Página do tema: /tema/bolsa-familia ---
@public_bp.route("/tema/<slug>")
def theme_detail(slug):
    # first_or_404: se não achar (ou se for rascunho), mostra a página 404.
    theme = db.first_or_404(published_themes().where(Theme.slug == slug))

    # "Veja também": até 3 outros temas publicados.
    related = db.session.scalars(published_themes().where(Theme.id != theme.id).limit(3)).all()

    return render_template("public/theme.html", theme=theme, related=related, preview=False)


# --- Busca: /busca?q=cnh ---
@public_bp.route("/busca")
def search():
    # Limita a 100 caracteres para ninguém mandar um texto gigante.
    term = request.args.get("q", "").strip()[:100]
    results = []

    if term:
        # ilike = "contém", sem diferenciar maiúscula de minúscula.
        # O SQLAlchemy manda o termo separado do SQL (consulta parametrizada),
        # então "' OR 1=1 --" é tratado como texto comum (RNF04).
        pattern = f"%{term}%"
        query = published_themes().where(db.or_(Theme.title.ilike(pattern), Theme.summary.ilike(pattern)))
        results = db.session.scalars(query).all()

    return render_template("public/search.html", term=term, results=results)
