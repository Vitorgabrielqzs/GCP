# app/controllers/admin.py
# Painel do administrador: temas, fontes oficiais e categorias.
# Todas as rotas começam com /painel e exigem login.

from flask import Blueprint, abort, current_app, flash, redirect, render_template, url_for
from flask_login import login_required
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.forms import CategoryForm, SourceForm, ThemeForm
from app.models import Category, OfficialSource, Theme
from app.utils import save_image, slugify

admin_bp = Blueprint("admin", __name__, url_prefix="/painel")


# --- Proteção: roda antes de TODAS as rotas deste blueprint ---
# Sem login, o @login_required manda para /painel/login (RF07).
@admin_bp.before_request
@login_required
def require_login():
    pass


# --- Funções de ajuda ---
def get_or_404(model, item_id):
    """Busca pelo id; se não existir, mostra 404."""
    item = db.session.get(model, item_id)
    if item is None:
        abort(404)
    return item


def category_choices():
    """Opções do campo "Categoria" no formulário de tema: [(id, nome), ...]."""
    categories = db.session.scalars(db.select(Category).order_by(Category.position, Category.name)).all()
    return [(c.id, c.name) for c in categories]


def save_or_rollback(success_message):
    """Tenta gravar no banco. Se o banco recusar (slug repetido, regra CHECK...),
    desfaz e devolve False para a rota mostrar o formulário de novo."""
    try:
        db.session.commit()
        flash(success_message, "success")
        return True
    except IntegrityError:
        db.session.rollback()
        flash("O banco recusou os dados. Confira se o endereço (slug) já existe.", "error")
        return False


# ===================== TEMAS =====================

# --- Lista de temas (página inicial do painel) ---
@admin_bp.route("/")
def theme_list():
    themes = db.session.scalars(db.select(Theme).order_by(Theme.title)).all()
    max_days = current_app.config["OLD_AFTER"]
    # Temas publicados há mais de 3 meses sem conferência: aparecem no alerta.
    stale = [t for t in themes if t.is_published and t.is_stale(max_days)]
    return render_template("admin/themes.html", themes=themes, stale=stale, max_days=max_days)


def fill_theme(theme, form):
    """Copia os dados do formulário para o objeto Theme (usado no criar e no editar)."""
    theme.title = form.title.data.strip()
    # Se o slug ficou vazio, gera a partir do título.
    theme.slug = form.slug.data or slugify(theme.title)
    theme.category_id = form.category_id.data
    for field_name in Theme.BLOCKS:
        setattr(theme, field_name, (getattr(form, field_name).data or "").strip())
    theme.status = form.status.data
    theme.checked_on = form.checked_on.data
    # Só troca a imagem se uma nova foi enviada.
    if form.image_file.data:
        theme.image = save_image(form.image_file.data)


# --- Criar tema ---
@admin_bp.route("/temas/novo", methods=["GET", "POST"])
def theme_create():
    form = ThemeForm()
    form.category_id.choices = category_choices()

    if form.validate_on_submit():
        theme = Theme()
        fill_theme(theme, form)
        db.session.add(theme)
        if save_or_rollback("Tema criado."):
            return redirect(url_for("admin.theme_edit", theme_id=theme.id))

    return render_template("admin/theme_form.html", form=form, theme=None, source_form=None)


# --- Editar tema ---
@admin_bp.route("/temas/<int:theme_id>/editar", methods=["GET", "POST"])
def theme_edit(theme_id):
    theme = get_or_404(Theme, theme_id)
    # obj=theme: preenche o formulário com os dados atuais do tema.
    form = ThemeForm(obj=theme)
    form.category_id.choices = category_choices()

    if form.validate_on_submit():
        fill_theme(theme, form)
        if save_or_rollback("Tema salvo."):
            return redirect(url_for("admin.theme_edit", theme_id=theme.id))

    # source_form: formulário para adicionar fonte oficial, na mesma página.
    return render_template("admin/theme_form.html", form=form, theme=theme, source_form=SourceForm())


# --- Pré-visualizar: mostra a página pública do tema, mesmo se for rascunho ---
@admin_bp.route("/temas/<int:theme_id>/previa")
def theme_preview(theme_id):
    theme = get_or_404(Theme, theme_id)
    return render_template("public/theme.html", theme=theme, related=[], preview=True)


# --- Apagar tema (só POST, com token CSRF) ---
@admin_bp.route("/temas/<int:theme_id>/apagar", methods=["POST"])
def theme_delete(theme_id):
    theme = get_or_404(Theme, theme_id)
    title = theme.title  # guarda o título antes: depois do commit o objeto não existe mais
    db.session.delete(theme)  # o banco apaga as fontes junto (CASCADE)
    db.session.commit()
    flash(f"Tema \"{title}\" apagado.", "success")
    return redirect(url_for("admin.theme_list"))


# ===================== FONTES OFICIAIS =====================

# --- Adicionar fonte a um tema ---
@admin_bp.route("/temas/<int:theme_id>/fontes", methods=["POST"])
def source_add(theme_id):
    theme = get_or_404(Theme, theme_id)
    form = SourceForm()
    if form.validate_on_submit():
        theme.sources.append(OfficialSource(name=form.name.data.strip(), url=form.url.data.strip()))
        save_or_rollback("Fonte adicionada.")
    else:
        # Junta os erros dos campos numa mensagem só.
        for errors in form.errors.values():
            for error in errors:
                flash(error, "error")
    return redirect(url_for("admin.theme_edit", theme_id=theme.id, _anchor="fontes"))


# --- Apagar fonte ---
@admin_bp.route("/fontes/<int:source_id>/apagar", methods=["POST"])
def source_delete(source_id):
    source = get_or_404(OfficialSource, source_id)
    theme_id = source.theme_id
    db.session.delete(source)
    db.session.commit()
    flash("Fonte removida.", "success")
    return redirect(url_for("admin.theme_edit", theme_id=theme_id, _anchor="fontes"))


# ===================== CATEGORIAS =====================

# --- Lista de categorias ---
@admin_bp.route("/categorias")
def category_list():
    categories = db.session.scalars(db.select(Category).order_by(Category.position, Category.name)).all()
    return render_template("admin/categories.html", categories=categories)


# --- Criar e editar categoria (a mesma rota faz os dois) ---
# Sem category_id = criar; com category_id = editar.
@admin_bp.route("/categorias/nova", methods=["GET", "POST"])
@admin_bp.route("/categorias/<int:category_id>/editar", methods=["GET", "POST"])
def category_form(category_id=None):
    category = get_or_404(Category, category_id) if category_id else Category()
    form = CategoryForm(obj=category)

    if form.validate_on_submit():
        category.name = form.name.data.strip()
        category.slug = form.slug.data or slugify(category.name)
        category.position = form.position.data or 0
        db.session.add(category)
        if save_or_rollback("Categoria salva."):
            return redirect(url_for("admin.category_list"))

    return render_template("admin/category_form.html", form=form, category=category)


# --- Apagar categoria ---
@admin_bp.route("/categorias/<int:category_id>/apagar", methods=["POST"])
def category_delete(category_id):
    category = get_or_404(Category, category_id)
    # O banco já bloqueia (RESTRICT), mas avisamos antes com uma mensagem clara.
    if category.themes:
        flash("Esta categoria tem temas. Mude os temas de categoria ou apague-os antes.", "error")
        return redirect(url_for("admin.category_list"))
    db.session.delete(category)
    db.session.commit()
    flash("Categoria apagada.", "success")
    return redirect(url_for("admin.category_list"))
