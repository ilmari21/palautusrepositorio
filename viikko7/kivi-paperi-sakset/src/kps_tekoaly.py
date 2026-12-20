from kps import KiviPaperiSakset
from tekoaly import Tekoaly


class KPSTekoaly(KiviPaperiSakset):
    def __init__(self, tekoaly=None):
        super().__init__()
        self._tekoaly = tekoaly if tekoaly is not None else Tekoaly()

    def _toisen_siirto(self):
        return self._tekoaly.anna_siirto()

    def _nayta_tokan_siirto(self, siirto):
        print(f"Tietokone valitsi: {siirto}")

    def _peli_kierroksen_jalkeen(self, ensimmaisen_siirto):
        self._tekoaly.aseta_siirto(ensimmaisen_siirto)
