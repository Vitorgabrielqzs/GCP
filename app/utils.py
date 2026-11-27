import os
import re
import unicodedata
import uuid

from flask import current_app


def slugify(text):
    """Transforma um título em endereço: "Bolsa Família" -> "bolsa-familia"."""
    # 1. Tira os acentos (á -> a, ç -> c).
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    # 2. Deixa minúsculo e troca tudo que não é letra ou número por hífen.
    text = re.sub(r"[^a-z0-9]+", "-", text.lower())
    # 3. Tira hífens das pontas.
    return text.strip("-")


def save_image(file_storage):
    """Salva a imagem enviada com um nome aleatório e devolve o caminho dentro de /static."""
    # Pega a extensão original (.png, .jpg...) em minúsculas.
    extension = os.path.splitext(file_storage.filename)[1].lower()
    # Nome aleatório: evita nomes repetidos e nomes perigosos vindos do usuário.
    filename = f"{uuid.uuid4().hex}{extension}"
    folder = current_app.config["UPLOAD_IMG"]
    os.makedirs(folder, exist_ok=True)
    file_storage.save(os.path.join(folder, filename))
    return f"uploads/{filename}"
