import os
from pathlib import Path
from config.permissions import permissions

USER_HOME = Path.home()


def search_user_files(query: str, subfolder: str = "", max_results: int = 10) -> list[str]:
    """Busca arquivos e pastas no diretório do usuário contendo o termo pesquisado."""
    base_dir = (USER_HOME / subfolder) if subfolder else USER_HOME
    if not base_dir.exists() or not permissions.is_path_safe(base_dir):
        return ["Diretório inválido ou protegido."]

    matches = []
    q = query.lower()
    for root, dirs, files in os.walk(base_dir):
        # Ignora pastas ocultas e caches pesados
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in {"AppData", "node_modules", "__pycache__"}]
        for name in files + dirs:
            if q in name.lower():
                matches.append(str(Path(root) / name))
                if len(matches) >= max_results:
                    return matches
    return matches


def open_user_file(file_path: str) -> str:
    """Abre um arquivo ou pasta no programa padrão do Windows."""
    path = Path(file_path)
    if not path.exists():
        return f"Arquivo não encontrado: {file_path}"
    if not permissions.is_path_safe(path):
        return "Acesso negado: caminho protegido pelo sistema."

    os.startfile(str(path))
    return f"Arquivo aberto: {path.name}"