from tuomari import Tuomari


class KiviPaperiSakset:
    def pelaa(self):
        tuomari = Tuomari()

        while True:
            ekan_siirto = self._ensimmaisen_siirto()
            tokan_siirto = self._toisen_siirto()
            self._nayta_tokan_siirto(tokan_siirto)

            if not self._onko_ok_siirto(ekan_siirto) or not self._onko_ok_siirto(tokan_siirto):
                break

            tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)
            print(tuomari)
            self._peli_kierroksen_jalkeen(ekan_siirto)

        print("Kiitos!")
        print(tuomari)

    def _ensimmaisen_siirto(self):
        return input("Ensimmäisen pelaajan siirto: ")

    def _toisen_siirto(self):
        raise Exception("Tämä metodi pitää korvata aliluokassa")

    def _nayta_tokan_siirto(self, siirto):
        pass

    def _peli_kierroksen_jalkeen(self, ensimmaisen_siirto):
        pass

    def _onko_ok_siirto(self, siirto):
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
