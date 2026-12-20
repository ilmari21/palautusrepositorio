from tuomari import Tuomari


VOITTOMINIMI = 3
MINIMIJOHTO = 2


class KiviPaperiSakset:
    def __init__(self):
        self._tuomari = Tuomari()

    def pelaa(self):
        while True:
            ekan_siirto = self._ensimmaisen_siirto()
            kierros = self.pelaa_kierros(ekan_siirto)
            if kierros is None:
                break

            self._nayta_tokan_siirto(kierros["second_move"])
            print(self._tuomari)
            if kierros["game_over"]:
                voittaja = (
                    "Ensimmäinen pelaaja"
                    if kierros["match_winner"] == "first"
                    else "Toinen pelaaja"
                )
                print(f"{voittaja} voitti pelin!")
                break

        print("Kiitos!")
        print(self._tuomari)

    @property
    def peli_loppunut(self):
        return self.pelin_voittaja is not None

    @property
    def pelin_voittaja(self):
        piste_ero = self._tuomari.ekan_pisteet - self._tuomari.tokan_pisteet
        if (
            self._tuomari.ekan_pisteet >= VOITTOMINIMI
            and piste_ero >= MINIMIJOHTO
        ):
            return "first"
        if (
            self._tuomari.tokan_pisteet >= VOITTOMINIMI
            and piste_ero <= -MINIMIJOHTO
        ):
            return "second"
        return None

    def pelaa_kierros(self, ekan_siirto, tokan_siirto=None):
        if self.peli_loppunut or not self.onko_kelvollinen_siirto(ekan_siirto):
            return None

        if tokan_siirto is None:
            tokan_siirto = self._toisen_siirto()

        if not self.onko_kelvollinen_siirto(tokan_siirto):
            return None

        ekan_pisteet = self._tuomari.ekan_pisteet
        tasapelit = self._tuomari.tasapelit

        self._tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)
        self._peli_kierroksen_jalkeen(ekan_siirto)

        if self._tuomari.tasapelit > tasapelit:
            voittaja = "draw"
        elif self._tuomari.ekan_pisteet > ekan_pisteet:
            voittaja = "first"
        else:
            voittaja = "second"

        return {
            "first_move": ekan_siirto,
            "second_move": tokan_siirto,
            "winner": voittaja,
            "game_over": self.peli_loppunut,
            "match_winner": self.pelin_voittaja,
            "score": {
                "first": self._tuomari.ekan_pisteet,
                "second": self._tuomari.tokan_pisteet,
                "draws": self._tuomari.tasapelit,
            },
        }

    def _ensimmaisen_siirto(self):
        return input("Ensimmäisen pelaajan siirto: ")

    def _toisen_siirto(self):
        raise Exception("Tämä metodi pitää korvata aliluokassa")

    def _nayta_tokan_siirto(self, _siirto):
        del _siirto

    def _peli_kierroksen_jalkeen(self, _ensimmaisen_siirto):
        del _ensimmaisen_siirto

    def onko_kelvollinen_siirto(self, siirto):
        return siirto in ("k", "p", "s")


def luo_peli(vastaus):
    from kps_pelaaja_vs_pelaaja import KPSPelaajaVsPelaaja
    from kps_tekoaly import KPSTekoaly
    from kps_parempi_tekoaly import KPSParempiTekoaly

    peliluokat = {
        "a": KPSPelaajaVsPelaaja,
        "b": KPSTekoaly,
        "c": KPSParempiTekoaly,
    }

    for valinta, peliluokka in peliluokat.items():
        if vastaus.endswith(valinta):
            return peliluokka()

    return None
