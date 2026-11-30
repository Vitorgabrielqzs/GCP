# qualquer arquivo pode importar "db" sem importar o app inteiro.

from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()

# gerente: controla quem está logado no painel.
login_gerente = LoginManager()
