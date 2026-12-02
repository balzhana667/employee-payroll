"""GitHub-қа жүктеуге арналған көмекші скрипт (PyCharm-ның GitHub логинін қолданбайды).

Қолдану: PyCharm-да осы файлды Run етіңіз (немесе терминалда: python publish_to_github.py).
Алдын ала қажет:
  1) Git орнатылған болуы керек: https://git-scm.com/downloads
  2) github.com сайтында бос репозиторий жасалған болуы керек
  3) Personal Access Token (қүпия сөздің орнына): GitHub -> Settings -> Developer settings
     -> Personal access tokens -> Tokens (classic) -> Generate new token -> "repo" белгісін қойыңыз
"""
import subprocess
import sys
from getpass import getpass
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent


def git(*args, check=True, capture=True):
    result = subprocess.run(
        ["git", *args], cwd=PROJECT_DIR, text=True,
        capture_output=capture, encoding="utf-8",
    )
    if check and result.returncode != 0:
        msg = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(f"git {' '.join(args)}\n{msg}")
    return (result.stdout or "").strip()


def ensure_git_installed():
    try:
        print("✔", subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip())
    except FileNotFoundError:
        sys.exit("✖ Git табылмады. https://git-scm.com/downloads сілтемесінен орнатып, "
                 "PyCharm-ды қайта ашыңыз.")


def ensure_identity():
    if not git("config", "user.name", check=False):
        git("config", "user.name", input("Git аты (мысалы, Balzhana): ").strip())
    if not git("config", "user.email", check=False):
        git("config", "user.email", input("Git email (GitHub-тағы email): ").strip())


def main():
    ensure_git_installed()
    url = input("GitHub репозиторий сілтемесі (https://github.com/ЛОГИН/employee-payroll.git): ").strip()
    if not url:
        sys.exit("✖ Сілтеме енгізілмеді.")
    is_github = url.startswith("https://github.com/")
    username = token = ""
    if is_github:
        username = input("GitHub логині: ").strip()
        token = getpass("Personal Access Token (енгізгенде көрінбейді): ").strip()

    if not (PROJECT_DIR / ".git").exists():
        git("init")
        print("✔ git init орындалды")
    git("branch", "-M", "main")
    ensure_identity()

    git("add", ".")
    if git("status", "--porcelain"):
        git("commit", "-m", "Initial commit: жұмыс уақыты және еңбекақы есебі жүйесі")
        print("✔ Commit жасалды")
    else:
        print("ℹ Жаңа өзгеріс жоқ, бар commit жіберіледі")

    # remote-ты токенсіз (таза) сілтемемен сақтаймыз
    if "origin" in git("remote").split():
        git("remote", "set-url", "origin", url)
    else:
        git("remote", "add", "origin", url)

    push_target = url
    if is_github:
        push_target = url.replace("https://", f"https://{username}:{token}@", 1)
    print("… GitHub-қа жіберілуде")
    try:
        git("push", "-u", push_target, "main")
    except RuntimeError as e:
        text = str(e).replace(token, "***") if token else str(e)
        sys.exit(f"✖ Жіберу сәтсіз аяқталды:\n{text}\n\n"
                 "Тексеріңіз: токен дұрыс па ('repo' рұқсаты бар ма), репозиторий бос па, сілтеме дұрыс па.")
    if is_github:
        git("branch", "--set-upstream-to=origin/main", "main", check=False)
    print("✔ Дайын! Репозиторийді браузерде ашыңыз:", url.removesuffix(".git"))


if __name__ == "__main__":
    main()
