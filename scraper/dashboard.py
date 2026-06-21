"""Generate the HTML dashboard from analytics data."""

import json
from datetime import datetime
from pathlib import Path


def _team_row(t, rank: int) -> str:
    return f"""<tr>
        <td>{rank}</td>
        <td class="team-name">{t['name']}</td>
        <td>{t['played']}</td>
        <td>{t['wins']}</td>
        <td>{t['draws']}</td>
        <td>{t['losses']}</td>
        <td>{t['goals_for']}:{t['goals_against']}</td>
        <td class="{"pos" if t['gd']>=0 else "neg"}">{t['gd']:+d}</td>
        <td class="bold">{t['pts']}</td>
    </tr>"""


def _prediction_card(p) -> str:
    return f"""<div class="pred-card">
        <div class="pred-team">{p['team']}</div>
        <div class="pred-trend">{p['trend']}</div>
        <div class="pred-stats">
            ⚽ {p['avg_goals_scored']} GF | {p['avg_goals_conceded']} GC
        </div>
        <div class="pred-rating">{p['form_rating']}</div>
    </div>"""


def _h2h_row(h) -> str:
    return f"""<tr>
        <td>{h['team_a']} vs {h['team_b']}</td>
        <td>{h['played']}</td>
        <td>{h['a_wins']} ({h['a_win_pct']}%)</td>
        <td>{h['b_wins']} ({h['b_win_pct']}%)</td>
        <td>{h['draws']} ({h['draw_pct']}%)</td>
        <td>{h['avg_goals']}</td>
    </tr>"""


def generate(analytics: dict, output_dir: str = "output") -> str:
    """Generate the dashboard HTML."""
    team_rows = "\n".join(
        _team_row(t, i + 1)
        for i, t in enumerate(analytics["team_stats"])
    )

    prediction_cards = "\n".join(
        _prediction_card(p) for p in analytics["predictions"]
    )

    h2h_rows = "\n".join(
        _h2h_row(h) for h in analytics["head_to_head"][:20]
    )

    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>eSoccer Analytics — deploy-tool</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0f172a; color: #e2e8f0; }}
        .container {{ max-width: 1100px; margin: 0 auto; padding: 24px; }}
        header {{ text-align: center; padding: 32px 0; }}
        header h1 {{ font-size: 2rem; background: linear-gradient(135deg, #22d3ee, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
        header p {{ color: #94a3b8; margin-top: 8px; }}
        .stats-bar {{ display: flex; gap: 16px; justify-content: center; margin: 24px 0; flex-wrap: wrap; }}
        .stat-box {{ background: #1e293b; border-radius: 12px; padding: 16px 24px; text-align: center; min-width: 120px; border: 1px solid #334155; }}
        .stat-box .num {{ font-size: 1.8rem; font-weight: 700; color: #22d3ee; }}
        .stat-box .label {{ font-size: 0.8rem; color: #64748b; margin-top: 4px; }}
        section {{ margin: 32px 0; }}
        section h2 {{ font-size: 1.3rem; margin-bottom: 16px; color: #818cf8; }}
        table {{ width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 12px; overflow: hidden; }}
        th, td {{ padding: 10px 14px; text-align: left; border-bottom: 1px solid #334155; font-size: 0.9rem; }}
        th {{ background: #334155; color: #94a3b8; font-weight: 600; text-transform: uppercase; font-size: 0.75rem; letter-spacing: 0.05em; }}
        tr:hover {{ background: #263548; }}
        .team-name {{ font-weight: 600; }}
        .pos {{ color: #22c55e; }}
        .neg {{ color: #ef4444; }}
        .bold {{ font-weight: 700; }}
        .pred-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 12px; }}
        .pred-card {{ background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 16px; text-align: center; }}
        .pred-team {{ font-weight: 700; font-size: 1rem; }}
        .pred-trend {{ font-size: 0.85rem; margin: 6px 0; }}
        .pred-stats {{ color: #94a3b8; font-size: 0.8rem; }}
        .pred-rating {{ font-size: 1.4rem; font-weight: 700; color: #22d3ee; margin-top: 8px; }}
        footer {{ text-align: center; padding: 32px 0; color: #475569; font-size: 0.8rem; }}
        .badge {{ display: inline-block; background: #1e293b; border: 1px solid #334155; padding: 4px 12px; border-radius: 20px; font-size: 0.75rem; color: #94a3b8; }}
    </style>
</head>
<body>
<div class="container">
    <header>
        <h1>⚽ eSoccer Analytics</h1>
        <p>Scraping + análisis automático de eSoccer</p>
        <span class="badge">Actualizado: {now}</span>
    </header>

    <div class="stats-bar">
        <div class="stat-box"><div class="num">{analytics['total_matches']}</div><div class="label">Total Partidos</div></div>
        <div class="stat-box"><div class="num">{analytics['live_matches']}</div><div class="label">En Vivo</div></div>
        <div class="stat-box"><div class="num">{analytics['upcoming_matches']}</div><div class="label">Próximos</div></div>
        <div class="stat-box"><div class="num">{len(analytics['team_stats'])}</div><div class="label">Equipos</div></div>
    </div>

    <section>
        <h2>🏆 Tabla de Posiciones</h2>
        <table>
            <thead><tr>
                <th>#</th><th>Equipo</th><th>PJ</th><th>G</th><th>E</th><th>P</th>
                <th>GF:GC</th><th>DG</th><th>Pts</th>
            </tr></thead>
            <tbody>{team_rows}</tbody>
        </table>
    </section>

    <section>
        <h2>🔮 Predicciones</h2>
        <div class="pred-grid">{prediction_cards}</div>
    </section>

    <section>
        <h2>📊 Head-to-Head (Top 20)</h2>
        <table>
            <thead><tr>
                <th>Enfrentamiento</th><th>PJ</th><th>Victorias A</th><th>Victorias B</th><th>Empates</th><th>Prom. Goles</th>
            </tr></thead>
            <tbody>{h2h_rows}</tbody>
        </table>
    </section>

    <footer>
        <p>deploy-tool · Datos scrapeados de esoccerbet.org y h2hggl.com</p>
        <p style="margin-top:4px;">Ejecuta <code>python scraper/run.py</code> para actualizar</p>
    </footer>
</div>
</body>
</html>"""

    # Write to file
    out_path = Path(output_dir) / "index.html"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    print(f"  🖥️  Dashboard: {out_path}")
    return str(out_path)
