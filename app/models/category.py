# Tabela "categoria": Benefícios, Moradia, Documentos, Deveres.
from app.extensions import db

class Category(db.Model):
    __tablename__ = "categoria"  # nome da tabela no Postgre

    # db.Column("nome_no_banco", tipo) ---
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column("nome", db.String(60), unique=True, nullable=False)
    slug = db.Column(db.String(60), unique=True, nullable=False)
    position = db.Column("ordem", db.Integer, default=0)  # ordem em que aparece na faixa

    # passive_deletes="all": quem decide o que acontece ao apagar é o banco (RESTRICT),
    # então o banco bloqueia apagar uma categoria que ainda tem temas.
    themes = db.relationship("Theme", back_populates="category", passive_deletes="all")