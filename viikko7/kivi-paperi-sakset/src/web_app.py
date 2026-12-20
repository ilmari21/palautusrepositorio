import json
import re
import secrets
import threading
import time
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from kps import KiviPaperiSakset, luo_peli


WEB_DIRECTORY = Path(__file__).parent / "web"
GAME_MODES = frozenset({"a", "b", "c"})
SESSION_TIMEOUT_SECONDS = 30 * 60
SESSION_CLEANUP_INTERVAL_SECONDS = 5 * 60
sessions = {}
sessions_lock = threading.Lock()


@dataclass
class PeliIstunto:
    peli: KiviPaperiSakset
    tyyppi: str
    odottava_siirto: str | None = None
    kierrokset: list[dict] = field(default_factory=list)
    viimeksi_kaytetty: float = field(default_factory=time.monotonic)


class KPSRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        polku = urlsplit(self.path).path
        tiedostot = {
            "/": ("index.html", "text/html; charset=utf-8"),
            "/app.js": ("app.js", "text/javascript; charset=utf-8"),
            "/styles.css": ("styles.css", "text/css; charset=utf-8"),
        }

        if polku not in tiedostot:
            self.send_error(404)
            return

        nimi, sisaltotyyppi = tiedostot[polku]
        sisalto = (WEB_DIRECTORY / nimi).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", sisaltotyyppi)
        self.send_header("Content-Length", str(len(sisalto)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(sisalto)

    def do_POST(self):
        data = self._lue_json()
        if data is None:
            return

        polku = urlsplit(self.path).path
        if polku == "/api/games":
            self._aloita_peli(data)
            return

        osuma = re.fullmatch(r"/api/games/([A-Za-z0-9_-]+)/move", polku)
        if osuma:
            self._pelaa_siirto(osuma.group(1), data)
            return

        self._laheta_json(404, {"error": "Rajapintaa ei löydy."})

    def do_DELETE(self):
        osuma = re.fullmatch(r"/api/games/([A-Za-z0-9_-]+)", urlsplit(self.path).path)
        if not osuma:
            self._laheta_json(404, {"error": "Rajapintaa ei löydy."})
            return

        with sessions_lock:
            sessions.pop(osuma.group(1), None)

        self._laheta_json(200, {"status": "deleted"})

    def _lue_json(self):
        try:
            pituus = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._laheta_json(400, {"error": "Virheellinen pyyntö."})
            return None

        if pituus <= 0 or pituus > 4096:
            self._laheta_json(400, {"error": "Virheellinen pyynnön koko."})
            return None

        try:
            data = json.loads(self.rfile.read(pituus))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._laheta_json(400, {"error": "Pyyntö ei sisältänyt kelvollista JSON-dataa."})
            return None

        if not isinstance(data, dict):
            self._laheta_json(400, {"error": "Pyyntömuoto ei kelpaa."})
            return None

        return data

    def _aloita_peli(self, data):
        tyyppi = data.get("mode")
        if not isinstance(tyyppi, str) or tyyppi not in GAME_MODES:
            self._laheta_json(400, {"error": "Valitse tarjolla oleva pelimuoto."})
            return

        peli = luo_peli(tyyppi)
        if peli is None:
            self._laheta_json(400, {"error": "Pelimuotoa ei löydy."})
            return

        pelitunnus = secrets.token_urlsafe(24)
        with sessions_lock:
            sessions[pelitunnus] = PeliIstunto(peli, tyyppi)

        self._laheta_json(201, {"gameId": pelitunnus, "mode": tyyppi})

    def _pelaa_siirto(self, pelitunnus, data):
        siirto = data.get("move")
        if not isinstance(siirto, str):
            self._laheta_json(400, {"error": "Siirto puuttuu."})
            return

        with sessions_lock:
            istunto = sessions.get(pelitunnus)
            if istunto is None:
                self._laheta_json(404, {"error": "Peliä ei löydy. Aloita uusi peli."})
                return

            istunto.viimeksi_kaytetty = time.monotonic()

            if istunto.peli.peli_loppunut:
                self._laheta_json(409, {"error": "Peli on jo päättynyt."})
                return

            if not istunto.peli.onko_kelvollinen_siirto(siirto):
                self._laheta_json(400, {"error": "Valitse kivi, paperi tai sakset."})
                return

            if istunto.tyyppi == "a":
                if istunto.odottava_siirto is None:
                    istunto.odottava_siirto = siirto
                    self._laheta_json(200, {"status": "waiting-for-second-player"})
                    return

                kierros = istunto.peli.pelaa_kierros(istunto.odottava_siirto, siirto)
                istunto.odottava_siirto = None
            else:
                kierros = istunto.peli.pelaa_kierros(siirto)

            if kierros is None:
                self._laheta_json(400, {"error": "Siirtoa ei voitu pelata."})
                return

            kierroksen_tiedot = {
                "roundNumber": len(istunto.kierrokset) + 1,
                "firstMove": kierros["first_move"],
                "secondMove": kierros["second_move"],
                "winner": kierros["winner"],
                "matchWinner": kierros["match_winner"],
                "gameOver": kierros["game_over"],
                "score": kierros["score"],
            }
            istunto.kierrokset.append(kierroksen_tiedot)
            historia = list(istunto.kierrokset)

        self._laheta_json(
            200,
            {
                "status": "round-complete",
                "firstMove": kierros["first_move"],
                "secondMove": kierros["second_move"],
                "winner": kierros["winner"],
                "gameOver": kierros["game_over"],
                "matchWinner": kierros["match_winner"],
                "score": kierros["score"],
                "history": historia,
            },
        )

    def _laheta_json(self, tila, data):
        sisalto = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(tila)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(sisalto)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(sisalto)


def siivoa_vanhentuneet_pelit():
    while True:
        time.sleep(SESSION_CLEANUP_INTERVAL_SECONDS)
        aikaraja = time.monotonic() - SESSION_TIMEOUT_SECONDS
        with sessions_lock:
            vanhentuneet = [
                tunnus
                for tunnus, istunto in sessions.items()
                if istunto.viimeksi_kaytetty < aikaraja
            ]
            for tunnus in vanhentuneet:
                del sessions[tunnus]


def main():
    osoite = ("127.0.0.1", 8000)
    siivooja = threading.Thread(target=siivoa_vanhentuneet_pelit, daemon=True)
    siivooja.start()

    with ThreadingHTTPServer(osoite, KPSRequestHandler) as palvelin:
        print(f"Kivi-paperi-sakset on osoitteessa http://{osoite[0]}:{osoite[1]}")
        try:
            palvelin.serve_forever()
        except KeyboardInterrupt:
            print("\nPalvelin pysäytetty.")


if __name__ == "__main__":
    main()
