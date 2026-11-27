# Tabela "tema": cada guia (Bolsa Família, CNH...).
# Além das colunas, o model tem métodos que transformam o texto dos blocos
# em listas para a página (regra de escrita: um item por linha, "título: descrição").

from datetime import date
from app.extensions import db


class Theme(db.Model):
    __tablename__ = "tema"

    # Valores aceitos na coluna status (o banco confere com CHECK).
    STATUS_DRAFT = "rascunho"
    STATUS_PUBLISHED = "publicado"

    # Os 7 blocos de texto, na ordem da página, com o nome que aparece para o usuário.
    # Para publicar, todos precisam estar preenchidos (o banco também garante com CHECK).
    BLOCKS = {
        "summary": "Resumo",
        "what_is": "O que é",
        "who_qualifies": "Quem tem direito",
        "documents": "Documentos necessários",
        "steps": "Passo a passo",
        "where_to_go": "Onde fazer",
        "scam_alert": "Alerta contra golpes",
    }

    # --- Colunas ---
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column("categoria_id", db.Integer, db.ForeignKey("categoria.id"), nullable=False)
    title = db.Column("titulo", db.String(150), nullable=False)
    slug = db.Column(db.String(120), unique=True, nullable=False)
    image = db.Column("imagem", db.String(255))
    summary = db.Column("resumo", db.Text)
    what_is = db.Column("o_que_e", db.Text)
    who_qualifies = db.Column("quem_tem_direito", db.Text)
    documents = db.Column("documentos", db.Text)
    steps = db.Column("passo_a_passo", db.Text)
    where_to_go = db.Column("onde_fazer", db.Text)
    scam_alert = db.Column("alerta_golpe", db.Text)
    status = db.Column(db.String(10), default=STATUS_DRAFT, nullable=False)
    checked_on = db.Column("data_conferencia", db.Date)
    created_at = db.Column("criado_em", db.DateTime, server_default=db.func.now())
    # onupdate: o SQLAlchemy atualiza a data sozinho a cada UPDATE.
    updated_at = db.Column("atualizado_em", db.DateTime, server_default=db.func.now(), onupdate=db.func.now())

    # --- Relacionamentos ---
    category = db.relationship("Category", back_populates="themes")
    # cascade + passive_deletes: apagar o tema apaga as fontes (o banco faz o CASCADE).
    sources = db.relationship(
        "OfficialSource",
        back_populates="theme",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="OfficialSource.id",
    )

    # --- Situação do tema ---
    @property
    def is_published(self):
        return self.status == self.STATUS_PUBLISHED

    def missing_blocks(self):
        """Lista o nome dos blocos que ainda estão vazios."""
        return [label for field, label in self.BLOCKS.items() if not (getattr(self, field) or "").strip()]

    def is_stale(self, max_days):
        """True se o tema está sem conferência há mais de max_days dias (ou nunca foi conferido)."""
        if self.checked_on is None:
            return True
        return (date.today() - self.checked_on).days > max_days

    # --- Transformar o texto dos blocos em listas para a página ---
    @staticmethod
    def _lines(text):
        """Separa o texto em linhas e ignora as linhas vazias."""
        return [line.strip() for line in (text or "").splitlines() if line.strip()]

    @staticmethod
    def _split_pair(line):
        """'CPF: do responsável' -> ('CPF', 'do responsável'). Sem ':' -> (linha, '')."""
        head, separator, tail = line.partition(":")
        if not separator:
            return line, ""
        return head.strip(), tail.strip()

    def who_qualifies_items(self):
        # Quem tem direito: cada linha vira um item com ✓.
        return self._lines(self.who_qualifies)

    def document_items(self):
        # Documentos: cada linha vira (nome, explicação).
        return [self._split_pair(line) for line in self._lines(self.documents)]

    def step_items(self):
        # Passo a passo: cada linha vira (título, descrição).
        return [self._split_pair(line) for line in self._lines(self.steps)]
