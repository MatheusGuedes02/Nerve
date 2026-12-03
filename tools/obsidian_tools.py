from datetime import datetime
from pathlib import Path
from config.settings import get_settings


def _get_vault() -> Path:
    vault = Path(get_settings().obsidian_vault_path)
    if not vault.exists():
        raise FileNotFoundError("Caminho do Vault do Obsidian não configurado ou inexistente.")
    return vault


def read_obsidian_note(note_name: str) -> str:
    """Lê o conteúdo de uma nota .md no Vault do Obsidian pelo nome (com ou sem .md)."""
    try:
        vault = _get_vault()
        filename = note_name if note_name.endswith(".md") else f"{note_name}.md"
        matches = list(vault.rglob(filename))
        if not matches:
            return f"Nota '{filename}' não encontrada no Vault."
        return matches[0].read_text(encoding="utf-8")[:6000]
    except Exception as e:
        return f"Erro ao ler nota: {e}"


def write_or_append_obsidian_note(note_name: str, content: str, append: bool = True) -> str:
    """Cria uma nova nota .md ou adiciona texto a uma nota existente (ex: nota diária)."""
    try:
        vault = _get_vault()
        filename = note_name if note_name.endswith(".md") else f"{note_name}.md"
        target = vault / filename
        timestamp = datetime.now().strftime("%H:%M")

        if append and target.exists():
            with target.open("a", encoding="utf-8") as f:
                f.write(f"\n\n- [{timestamp}] {content}")
            return f"Informação adicionada à nota '{filename}'."
        else:
            target.write_text(content, encoding="utf-8")
            return f"Nota '{filename}' criada no Obsidian."
    except Exception as e:
        return f"Erro ao salvar nota: {e}"