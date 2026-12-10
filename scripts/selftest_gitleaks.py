"""Controle positivo do gitleaks: prova que a configuração do repositório detecta.

Um scanner que nunca acusa nada pode estar quebrado. O script cria, numa pasta
temporária, um token falso gerado na hora (nunca gravado no repositório) e espera
que o gitleaks falhe; depois espera que uma pasta limpa passe.
"""

import pathlib
import secrets
import string
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONFIG = ROOT / ".gitleaks.toml"


def scan(folder: pathlib.Path) -> int:
    result = subprocess.run(
        ["gitleaks", "dir", str(folder), "--config", str(CONFIG), "--no-banner", "--redact", "--exit-code", "1"],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode


def fake_token() -> str:
    # Formato de token pessoal do GitHub, com valor aleatório que não existe.
    alphabet = string.ascii_letters + string.digits
    prefix = "gh" + "p_"
    return prefix + "".join(secrets.choice(alphabet) for _ in range(36))


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        folder = pathlib.Path(tmp)
        (folder / "config.py").write_text(f'TOKEN = "{fake_token()}"\n', encoding="utf-8")
        leaked = scan(folder)

    with tempfile.TemporaryDirectory() as tmp:
        folder = pathlib.Path(tmp)
        (folder / "config.py").write_text('TOKEN = os.environ["TOKEN"]\n', encoding="utf-8")
        clean = scan(folder)

    print(f"pasta com token falso: código {leaked} (esperado 1)")
    print(f"pasta limpa: código {clean} (esperado 0)")
    return 0 if (leaked, clean) == (1, 0) else 1


if __name__ == "__main__":
    sys.exit(main())
