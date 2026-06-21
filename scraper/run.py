#!/usr/bin/env python3
"""
eSoccer Scraper — Orquestador principal.

Uso:
    python scraper/run.py                          # Scrapea fuentes reales + dashboard
    python scraper/run.py --demo                   # Datos demo (funciona siempre)
    python scraper/run.py --demo --no-dashboard    # Solo JSON demo
    python scraper/run.py --sources esoccerbet     # Solo una fuente real
    python scraper/run.py --demo --push "update"   # Demo + push a GitHub
"""

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.resolve()))

from scraper import esoccerbet, h2hggl, analytics, dashboard
from scraper import demo as demo_scraper


def save_json(data: dict, path: str) -> None:
    """Save data as JSON."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"  📄 JSON: {path}")


def run_all(
    sources: list[str] | None = None,
    gen_dashboard: bool = True,
    use_demo: bool = False,
) -> dict:
    """Run scrapers, analytics, and dashboard generation."""
    print("\n" + "=" * 50)
    print("  🚀 eSoccer Scraper — Starting")
    print(f"  🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)

    # Scrape
    all_matches = []

    if use_demo:
        all_matches = demo_scraper.scrape()
    else:
        source_map = {"esoccerbet": esoccerbet, "h2hggl": h2hggl}
        for name, module in source_map.items():
            if sources and name not in sources:
                continue
            matches = module.scrape()
            all_matches.extend(matches)

        if not all_matches:
            print("\n  ⚠️  No se encontraron partidos en fuentes reales.")
            print("  ℹ️  Usa --demo para ver la app con datos de ejemplo.\n")
            return {
                "total_matches": 0,
                "live_matches": 0,
                "upcoming_matches": 0,
                "team_stats": [],
                "head_to_head": [],
                "predictions": [],
                "generated_at": datetime.now().isoformat(),
            }

    # Analytics
    result = analytics.run(all_matches)

    # Save JSON
    save_json(result, "output/analytics.json")
    save_json(all_matches, "output/matches.json")

    # Dashboard
    if gen_dashboard:
        dashboard.generate(result)

    print("\n" + "=" * 50)
    print("  ✅ Done!")
    print("=" * 50)

    return result


def git_push(message: str) -> None:
    """Commit and push to GitHub."""
    print("\n  📤 Pusheando a GitHub...")
    root = Path(__file__).parent.parent
    subprocess.run(["git", "add", "-A"], cwd=root)
    subprocess.run(["git", "commit", "-m", message], cwd=root)
    subprocess.run(["git", "push"], cwd=root)
    print("  ✅ Push completado")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="eSoccer Scraper — Scraping + Analytics + Dashboard",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python scraper/run.py --demo              # App completa con datos demo
  python scraper/run.py                     # Scraping de fuentes reales
  python scraper/run.py --demo --push "v1"  # Demo + push a GitHub
  python scraper/run.py --sources esoccerbet# Solo una fuente
        """,
    )
    parser.add_argument("--sources", nargs="+", choices=["esoccerbet", "h2hggl"],
                        help="Fuentes a scrapear (por defecto todas)")
    parser.add_argument("--no-dashboard", action="store_true",
                        help="No generar dashboard HTML")
    parser.add_argument("--demo", action="store_true",
                        help="Usar datos demo (no requiere scraping real)")
    parser.add_argument("--push", "-m", metavar="MESSAGE",
                        help="Scrapear y luego hacer git push")
    args = parser.parse_args()

    run_all(
        sources=args.sources,
        gen_dashboard=not args.no_dashboard,
        use_demo=args.demo,
    )

    if args.push:
        git_push(args.push)


if __name__ == "__main__":
    main()
