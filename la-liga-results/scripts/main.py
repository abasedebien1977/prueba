#!/usr/bin/env python3
import argparse
import http.server
import json
import os
import socketserver
import sys
import urllib.request
from pathlib import Path


API_BASE = "https://api.football-data.org/v4"
COMPETITION_ID = 2014  # La Liga
SCRIPT_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = SCRIPT_DIR.parent / "index.html"
SERVE_PORT = 8080


def fetch_standings(api_key: str) -> dict:
    req = urllib.request.Request(
        f"{API_BASE}/competitions/{COMPETITION_ID}/standings",
        headers={"X-Auth-Token": api_key}
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def fetch_matches(api_key: str) -> dict:
    req = urllib.request.Request(
        f"{API_BASE}/competitions/{COMPETITION_ID}/matches?status=FINISHED&limit=20",
        headers={"X-Auth-Token": api_key}
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def generate_html(standings: list, matches: list) -> str:
    rows = ""
    for team in standings:
        rows += f"""<tr>
            <td>{team['position']}</td>
            <td><img src="{team['team']['crest']}" width="20" height="20" style="vertical-align:middle;margin-right:8px">{team['team']['name']}</td>
            <td>{team['playedGames']}</td>
            <td>{team['won']}</td>
            <td>{team['draw']}</td>
            <td>{team['lost']}</td>
            <td>{team['goalsFor']}:{team['goalsAgainst']}</td>
            <td>{team['goalDifference']}</td>
            <td><strong>{team['points']}</strong></td>
        </tr>"""

    match_rows = ""
    for m in matches:
        home = m['homeTeam']['name']
        away = m['awayTeam']['name']
        score = f"{m['score']['fullTime']['home']} - {m['score']['fullTime']['away']}"
        match_rows += f"""<tr>
            <td>{home}</td>
            <td><strong>{score}</strong></td>
            <td>{away}</td>
        </tr>"""

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>La Liga - Clasificación y Resultados</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0a0a23; color: #fff; padding: 20px; }}
        .container {{ max-width: 1000px; margin: 0 auto; }}
        h1 {{ text-align: center; font-size: 2.5em; margin: 20px 0; color: #ffd700; text-transform: uppercase; letter-spacing: 2px; }}
        h2 {{ color: #ffd700; margin: 30px 0 15px; border-bottom: 2px solid #ffd700; padding-bottom: 8px; }}
        table {{ width: 100%; border-collapse: collapse; margin-bottom: 40px; background: #1a1a40; border-radius: 10px; overflow: hidden; }}
        th {{ background: #ffd700; color: #0a0a23; padding: 12px 10px; text-align: left; font-weight: 700; text-transform: uppercase; font-size: 0.85em; }}
        td {{ padding: 10px; border-bottom: 1px solid #2a2a5a; }}
        tr:hover {{ background: #2a2a5a; }}
        .header {{ display: flex; align-items: center; justify-content: center; gap: 15px; margin-bottom: 10px; }}
        .header img {{ width: 60px; height: 60px; }}
        .footer {{ text-align: center; margin-top: 40px; color: #666; font-size: 0.85em; }}
        @media (max-width: 600px) {{ h1 {{ font-size: 1.5em; }} td, th {{ font-size: 0.85em; padding: 8px 5px; }} }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <img src="https://upload.wikimedia.org/wikipedia/en/thumb/6/63/LaLiga_2023_Logo.svg/1200px-LaLiga_2023_Logo.svg.png" alt="La Liga">
            <h1>La Liga</h1>
        </div>
        <p style="text-align:center;color:#aaa;margin-bottom:20px;">Clasificación y últimos resultados</p>

        <h2>📊 Clasificación</h2>
        <table>
            <thead>
                <tr>
                    <th>#</th>
                    <th>Equipo</th>
                    <th>PJ</th>
                    <th>G</th>
                    <th>E</th>
                    <th>P</th>
                    <th>GF:GC</th>
                    <th>DG</th>
                    <th>Pts</th>
                </tr>
            </thead>
            <tbody>{rows}</tbody>
        </table>

        <h2>⚽ Últimos Resultados</h2>
        <table>
            <thead>
                <tr><th>Local</th><th>Resultado</th><th>Visitante</th></tr>
            </thead>
            <tbody>{match_rows}</tbody>
        </table>

        <div class="footer">
            <p>Datos proporcionados por football-data.org</p>
        </div>
    </div>
</body>
</html>"""


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def serve(directory: Path, port: int = SERVE_PORT):
    os.chdir(directory)
    handler = QuietHandler
    with socketserver.TCPServer(("", port), handler) as httpd:
        print(f"Servidor iniciado en http://localhost:{port}")
        print("Presiona Ctrl+C para detenerlo")
        httpd.serve_forever()


def main():
    parser = argparse.ArgumentParser(description="La Liga Results - Genera HTML con clasificación y resultados")
    parser.add_argument("--api-key", "-k", default="", help="API key de football-data.org")
    parser.add_argument("--port", "-p", type=int, default=SERVE_PORT, help="Puerto para el servidor HTTP")
    parser.add_argument("--serve-only", "-s", action="store_true", help="Solo servir el HTML existente")
    parser.add_argument("--output", "-o", type=str, default=str(OUTPUT_FILE), help="Ruta del HTML de salida")

    args = parser.parse_args()
    port = args.port
    output_path = Path(args.output)

    if args.serve_only:
        if not output_path.exists():
            print(f"Error: {output_path} no existe. Genera el HTML primero.")
            return 1
        print(f"Sirviendo {output_path}...")
        serve(output_path.parent, port)
        return 0

    if not args.api_key or args.api_key == "test":
        print("Usando modo demo (sin API real)")
        standings = [
            {"position": 1, "team": {"name": "FC Barcelona", "crest": "https://crests.football-data.org/81.png"}, "playedGames": 38, "won": 28, "draw": 6, "lost": 4, "goalsFor": 87, "goalsAgainst": 31, "goalDifference": 56, "points": 90},
            {"position": 2, "team": {"name": "Real Madrid CF", "crest": "https://crests.football-data.org/86.png"}, "playedGames": 38, "won": 27, "draw": 7, "lost": 4, "goalsFor": 83, "goalsAgainst": 29, "goalDifference": 54, "points": 88},
            {"position": 3, "team": {"name": "Atlético Madrid", "crest": "https://crests.football-data.org/78.png"}, "playedGames": 38, "won": 22, "draw": 9, "lost": 7, "goalsFor": 65, "goalsAgainst": 33, "goalDifference": 32, "points": 75},
            {"position": 4, "team": {"name": "Athletic Club", "crest": "https://crests.football-data.org/77.png"}, "playedGames": 38, "won": 20, "draw": 10, "lost": 8, "goalsFor": 58, "goalsAgainst": 35, "goalDifference": 23, "points": 70},
            {"position": 5, "team": {"name": "Real Betis", "crest": "https://crests.football-data.org/90.png"}, "playedGames": 38, "won": 18, "draw": 9, "lost": 11, "goalsFor": 52, "goalsAgainst": 42, "goalDifference": 10, "points": 63},
        ]
        matches = [
            {"homeTeam": {"name": "FC Barcelona"}, "awayTeam": {"name": "Real Madrid CF"}, "score": {"fullTime": {"home": 2, "away": 1}}},
            {"homeTeam": {"name": "Atlético Madrid"}, "awayTeam": {"name": "Athletic Club"}, "score": {"fullTime": {"home": 1, "away": 1}}},
            {"homeTeam": {"name": "Real Betis"}, "awayTeam": {"name": "Sevilla FC"}, "score": {"fullTime": {"home": 2, "away": 0}}},
            {"homeTeam": {"name": "Real Sociedad"}, "awayTeam": {"name": "FC Barcelona"}, "score": {"fullTime": {"home": 1, "away": 0}}},
            {"homeTeam": {"name": "Real Madrid CF"}, "awayTeam": {"name": "Atlético Madrid"}, "score": {"fullTime": {"home": 3, "away": 2}}},
        ]
    else:
        print("Obteniendo datos de La Liga...")
        try:
            data = fetch_standings(args.api_key)
            table = data['standings'][0]['table']
            standings = [{k: v for k, v in t.items() if k != 'team'} | {'team': {'name': t['team']['name'], 'crest': t['team']['crest']}} for t in table]

            match_data = fetch_matches(args.api_key)
            matches = [{'homeTeam': {'name': m['homeTeam']['name']}, 'awayTeam': {'name': m['awayTeam']['name']}, 'score': m['score']} for m in match_data['matches']]
        except Exception as e:
            print(f"Error al obtener datos: {e}")
            return 1

    html = generate_html(standings, matches)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    print(f"HTML generado en {output_path}")

    print(f"Iniciando servidor en http://localhost:{port} ...")
    serve(output_path.parent, port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
