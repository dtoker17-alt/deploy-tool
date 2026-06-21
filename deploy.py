#!/usr/bin/env python3
"""
deploy-tool — Auto commit, push, scraper y deploy a Netlify.

Uso:
    python deploy.py status                 # Ver estado de git + Netlify
    python deploy.py push -m "msg"          # Commit + push a GitHub
    python deploy.py netlify                # Deploy a Netlify (draft)
    python deploy.py netlify --prod         # Deploy a producción
    python deploy.py scrape                 # Scrape esoccer + generar dashboard
    python deploy.py scrape --demo          # Scrape con datos demo
    python deploy.py scrape --demo --push   # Scrape + push a GitHub
    python deploy.py go -m "msg"            # push + netlify
    python deploy.py go -m "msg" --prod     # push + deploy a prod
"""

import argparse
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path


PROJECT_DIR = Path(__file__).parent.resolve()


def run(cmd: list[str], capture: bool = False) -> subprocess.CompletedProcess:
    """Run a shell command and return the result."""
    kwargs = {"cwd": PROJECT_DIR, "text": True}
    if capture:
        kwargs["capture_output"] = True
    result = subprocess.run(cmd, **kwargs)
    return result


def print_step(label: str, status: str, color: str = "") -> None:
    """Pretty-print a status line."""
    symbols = {"ok": "✅", "fail": "❌", "info": "ℹ️ ", "skip": "⏭️ "}
    icon = symbols.get(status, "•")
    print(f"  {icon} {label}")


def cmd_status() -> None:
    """Check git and Netlify status."""
    print("\n📊 deploy-tool — Status\n")

    # Git status
    git_remote = run(["git", "remote", "-v"], capture=True)
    if git_remote.returncode == 0 and git_remote.stdout.strip():
        print_step("Git repo configurado", "ok")
        for line in git_remote.stdout.strip().split("\n"):
            print(f"       {line}")
    else:
        print_step("No hay remote configurado", "fail")
        print("       → Usa: git remote add origin <url>")

    git_status = run(["git", "status", "--short"], capture=True)
    if git_status.stdout.strip():
        print_step("Cambios sin commit", "info")
        for line in git_status.stdout.strip().split("\n"):
            print(f"       {line}")
    else:
        print_step("Working tree limpio", "ok")

    git_branch = run(["git", "branch", "--show-current"], capture=True)
    branch = git_branch.stdout.strip() or "(detached)"
    print(f"       Branch: {branch}")

    # Netlify status
    netlify = run(["netlify", "status"], capture=True)
    if netlify.returncode == 0:
        print_step("Netlify conectado", "ok")
    else:
        print_step("Netlify no vinculado", "skip")
        print("       → Usa: netlify init")

    print()


def cmd_push(message: str) -> bool:
    """Commit all changes and push to remote."""
    print("\n📤 Push a GitHub\n")

    # Stage all
    run(["git", "add", "-A"])
    print_step("Archivos staged", "ok")

    # Commit
    result = run(["git", "commit", "-m", message], capture=True)
    if result.returncode == 0:
        print_step(f"Commit creado: {message}", "ok")
    else:
        stderr = result.stderr.lower()
        if "nothing to commit" in stderr or "no changes" in stderr:
            print_step("Sin cambios para commitear", "skip")
        else:
            print_step(f"Error en commit", "fail")
            print(f"       {result.stderr.strip()}")
            return False

    # Push
    result = run(["git", "push"], capture=True)
    if result.returncode == 0:
        print_step("Push exitoso a GitHub", "ok")
        return True
    else:
        print_step("Error en push", "fail")
        print(f"       {result.stderr.strip()}")
        return False


def cmd_netlify(prod: bool = False) -> bool:
    """Deploy to Netlify."""
    print("\n🌐 Deploy a Netlify\n")

    cmd = ["netlify", "deploy", "--dir=."]
    if prod:
        cmd.append("--prod")
        print_step("Modo: PRODUCCIÓN", "info")
    else:
        print_step("Modo: draft (preview)", "info")

    result = run(cmd)
    if result.returncode == 0:
        print_step("Deploy completado", "ok")
        return True
    else:
        print_step("Error en deploy", "fail")
        return False


def cmd_scrape(demo: bool = False, do_push: bool = False) -> None:
    """Run the esoccer scraper."""
    print("\n⚽ deploy-tool — eSoccer Scraper\n")

    cmd = [sys.executable, "scraper/run.py"]
    if demo:
        cmd.append("--demo")
    if do_push:
        cmd.extend(["--push", f"auto: esoccer update {datetime.now().strftime('%Y-%m-%d %H:%M')}"])

    result = subprocess.run(cmd, cwd=PROJECT_DIR)
    if result.returncode != 0:
        print_step("Error en scraper", "fail")


def cmd_go(message: str, prod: bool = False) -> None:
    """Push + Netlify deploy."""
    print(f"\n🚀 deploy-tool — Full pipeline\n")
    print(f"   Mensaje: {message}")
    print(f"   Target:  {'PRODUCCIÓN' if prod else 'draft'}")

    ok = cmd_push(message)
    if not ok:
        print("\n⚠️  Push falló, abortando deploy")
        return

    cmd_netlify(prod)

    print("\n✨ Pipeline completo!\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="deploy-tool — Auto commit, push y deploy a Netlify",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python deploy.py status
  python deploy.py push -m "fix: corregir bug"
  python deploy.py netlify --prod
  python deploy.py go -m "release v1.0" --prod
        """,
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # status
    subparsers.add_parser("status", help="Ver estado de git + Netlify")

    # push
    push_parser = subparsers.add_parser("push", help="Commit + push a GitHub")
    push_parser.add_argument("-m", "--message", required=True, help="Mensaje del commit")

    # netlify
    netlify_parser = subparsers.add_parser("netlify", help="Deploy a Netlify")
    netlify_parser.add_argument("--prod", action="store_true", help="Deploy a producción")

    # scrape
    scrape_parser = subparsers.add_parser("scrape", help="Ejecutar scraper de eSoccer")
    scrape_parser.add_argument("--demo", action="store_true", help="Usar datos demo")
    scrape_parser.add_argument("--push", action="store_true", help="Push a GitHub después del scrape")

    # go
    go_parser = subparsers.add_parser("go", help="Push + Netlify (full pipeline)")
    go_parser.add_argument("-m", "--message", required=True, help="Mensaje del commit")
    go_parser.add_argument("--prod", action="store_true", help="Deploy a producción")

    args = parser.parse_args()

    if args.command == "status":
        cmd_status()
    elif args.command == "push":
        cmd_push(args.message)
    elif args.command == "netlify":
        cmd_netlify(args.prod)
    elif args.command == "scrape":
        cmd_scrape(demo=args.demo, do_push=args.push)
    elif args.command == "go":
        cmd_go(args.message, args.prod)


if __name__ == "__main__":
    main()
