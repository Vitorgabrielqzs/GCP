# Tabela "fonte_oficial": os links do governo de cada tema.

from app.extensions import db

class OfficialSource(db.Model):
    __tablename__ = "fonte_oficial"

    id = db.Column(db.Integer, primary_key=True)
    # ondelete="CASCADE": se o tema for apagado, o banco apaga as fontes dele.
    theme_id = db.Column("tema_id", db.Integer, db.ForeignKey("tema.id", ondelete="CASCADE"), nullable=False)
    name = db.Column("nome", db.String(120), nullable=False)
    url = db.Column(db.String(500), nullable=False)  # o banco só aceita https:// (CHECK)

    # Relacionamento de volta: cada fonte pertence a um tema.
    theme = db.relationship("Theme", back_populates="sources")
