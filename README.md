# Guia do Cidadão Perdido — MVP

Site em Flask que explica direitos e serviços públicos em linguagem simples, sempre com o link da fonte oficial.

## Como o código está organizado (MVC)

| Camada | Pasta / arquivo | O que faz |
|---|---|---|
| **Model** | `app/models/` | Uma classe por tabela do banco (`Category`, `Theme`, `OfficialSource`, `Admin`). Os nomes são em inglês no Python, mas apontam para as tabelas e colunas em português do banco. |
| **View** | `app/templates/` | O HTML (Jinja2) que o navegador recebe. `public/` = site, `admin/` = painel, `auth/` = login, `errors/` = páginas de erro, `partials/` = pedaços reaproveitados. |
| **Controller** | `app/controllers/` | As rotas. Recebem o pedido, usam os models e escolhem a view. `public.py`, `auth.py`, `admin.py`. |
| Formulários | `app/forms.py` | Campos e regras de validação do painel (Flask-WTF). |
| Visual | `app/static/` | `css/style.css` (site), `css/admin.css` (painel), `js/main.js`. |
| Montagem | `app/__init__.py` | `create_app()`: liga as extensões, os controllers, os comandos, as páginas de erro e os cabeçalhos de segurança. |
| Comandos | `app/commands.py` | `flask create-admin` e `flask seed-categories`. |

## Endereços

| Endereço | Página |
|---|---|
| `/` | Início (busca, categorias, temas) |
| `/?categoria=moradia` | Início filtrado por categoria |
| `/tema/<slug>` | Página do tema |
| `/busca?q=cnh` | Resultado da busca |
| `/painel/login` | Login do administrador |
| `/painel/` | Lista de temas |
| `/painel/temas/novo` · `/painel/temas/<id>/editar` · `/painel/temas/<id>/previa` | Criar, editar e pré-visualizar tema |
| `/painel/categorias` | Categorias |

## Como rodar (Windows, PowerShell, dentro da pasta Guia)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # depois abra o .env e coloque a SECRET_KEY e a senha do banco
flask seed-categories       # só se as categorias ainda não existirem no banco
flask create-admin          # cria o seu usuário do painel
flask run                   # abre em http://127.0.0.1:5000
```

O banco usado é o mesmo `guia_cidadao` já criado no pgAdmin (as tabelas não mudam). Se o site ficar carregando, inicie o serviço do PostgreSQL em `services.msc`.

## Regra de escrita dos blocos (no painel)

| Bloco | Como escrever | Como aparece |
|---|---|---|
| Quem tem direito | Uma condição por linha | Lista com ✓ |
| Documentos | `Nome do documento: explicação`, um por linha | Cartão com nome e explicação |
| Passo a passo | `Título do passo: descrição`, um por linha | Número, título e descrição |
