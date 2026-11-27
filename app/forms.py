# app/forms.py
# Formulários do painel (Flask-WTF). Cada classe descreve os campos e as regras
# de validação. O Flask-WTF também coloca o token CSRF em todos eles.

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import (
    DateField,
    IntegerField,
    PasswordField,
    RadioField,
    SelectField,
    StringField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional, Regexp, ValidationError

from app.models import Theme

# Regra do slug: só letras minúsculas sem acento, números e hífen (ex.: bolsa-familia).
SLUG_RULE = Regexp(r"^[a-z0-9]+(-[a-z0-9]+)*$", message="Use só letras minúsculas, números e hífen.")


# --- Login do painel ---
class LoginForm(FlaskForm):
    email = StringField("E-mail", validators=[DataRequired(), Length(max=150)])
    password = PasswordField("Senha", validators=[DataRequired()])


# --- Categoria ---
class CategoryForm(FlaskForm):
    name = StringField("Nome", validators=[DataRequired(), Length(max=60)])
    slug = StringField("Endereço (slug)", validators=[Optional(), Length(max=60), SLUG_RULE])
    position = IntegerField("Ordem na faixa", default=0, validators=[Optional(), NumberRange(min=0)])


# --- Fonte oficial ---
class SourceForm(FlaskForm):
    name = StringField("Nome da fonte", validators=[DataRequired(), Length(max=120)])
    url = StringField("Link", validators=[DataRequired(), Length(max=500)])

    # Métodos "validate_<campo>" rodam sozinhos junto com as outras regras do campo.
    def validate_url(self, field):
        if not field.data.strip().startswith("https://"):
            raise ValidationError("O link precisa começar com https://")


# --- Tema ---
class ThemeForm(FlaskForm):
    title = StringField("Título", validators=[DataRequired(), Length(max=150)])
    slug = StringField("Endereço (slug)", validators=[Optional(), Length(max=120), SLUG_RULE])
    # coerce=int: o valor escolhido chega como número (o id da categoria).
    category_id = SelectField("Categoria", coerce=int, validators=[DataRequired()])
    image_file = FileField("Imagem do card", validators=[FileAllowed(["jpg", "jpeg", "png", "webp"], "Envie JPG, PNG ou WEBP.")])

    # Os 7 blocos, na mesma ordem da página pública.
    summary = TextAreaField("Resumo", validators=[Optional()])
    what_is = TextAreaField("O que é", validators=[Optional()])
    who_qualifies = TextAreaField("Quem tem direito", validators=[Optional()])
    documents = TextAreaField("Documentos necessários", validators=[Optional()])
    steps = TextAreaField("Passo a passo", validators=[Optional()])
    where_to_go = TextAreaField("Onde fazer", validators=[Optional()])
    scam_alert = TextAreaField("Alerta contra golpes", validators=[Optional()])

    status = RadioField(
        "Situação",
        choices=[(Theme.STATUS_DRAFT, "Rascunho"), (Theme.STATUS_PUBLISHED, "Publicado")],
        default=Theme.STATUS_DRAFT,
    )
    checked_on = DateField("Conferido no site oficial em", validators=[Optional()])

    def validate(self, extra_validators=None):
        """Regra extra: para publicar, todos os blocos precisam estar preenchidos.
        É a mesma regra do CHECK do banco, mas aqui o usuário vê o aviso no próprio campo."""
        ok = super().validate(extra_validators)  # roda primeiro as regras normais dos campos
        if self.status.data == Theme.STATUS_PUBLISHED:
            for field_name in Theme.BLOCKS:
                field = getattr(self, field_name)
                if not (field.data or "").strip():
                    field.errors.append("Preencha este bloco para publicar.")
                    ok = False
        return ok
