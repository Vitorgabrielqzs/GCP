# app/models/__init__.py
# MODEL (o "M" do MVC): cada classe representa uma tabela do banco.
# Os nomes no Python são em inglês, mas o banco continua em português:
# por isso cada coluna diz o nome real entre aspas, ex.: db.Column("titulo", ...).
#
# Este arquivo junta todos os models para importar de um lugar só:
#   from app.models import Theme, Category

from app.models.admin import Admin
from app.models.category import Category
from app.models.official_source import OfficialSource
from app.models.theme import Theme

__all__ = ["Admin", "Category", "OfficialSource", "Theme"]
