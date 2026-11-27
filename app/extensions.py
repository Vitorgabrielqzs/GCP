# qualquer arquivo pode importar "db" sem importar o app inteiro.

from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect


db = SQLAlchemy()

# gerente: controla quem está logado no painel.
login_gerente = LoginManager()

# csrf: exige um token secreto em todo formulário POST (RNF05).
csrf = CSRFProtect()
