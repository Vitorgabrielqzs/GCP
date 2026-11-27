# Tabela "administrador": quem entra no painel. Só existe um, criado pelo comando
# "flask create-admin" (não há tela de cadastro pública).

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db, login_gerente


class Admin(UserMixin, db.Model):
    # UserMixin dá ao model o que o Flask-Login precisa (is_authenticated, get_id...).
    __tablename__ = "administrador"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column("nome", db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column("senha_hash", db.String(255), nullable=False)

    # --- Senha: o banco guarda só o hash (uma "impressão digital" da senha) ---
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        # Calcula o hash da senha digitada e compara com o guardado.
        return check_password_hash(self.password_hash, password)


# O Flask-Login guarda só o id na sessão. A cada pedido, esta função
# busca o administrador no banco a partir desse id.
@login_gerente.user_loader
def load_admin(admin_id):
    return db.session.get(Admin, int(admin_id))
