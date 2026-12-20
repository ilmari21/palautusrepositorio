# Katselmointiraportti

## Yhteenveto

Projektin lähdekoodi, web-käyttöliittymä ja testit on katselmoitu kokonaisuutena. Robot Framework -testit ja RobotCode-analyysi suoritettiin. Kaikki 11 testiä läpäisivät, ja staattisessa analyysissa ei löytynyt virheitä, varoituksia eikä muita huomioita.

## Löydökset

### 1. Pelitilat säilyvät muistissa loputtomiin

**Vakavuus:** Keskitaso

Jokainen uusi peli lisätään globaaliin `sessions`-sanakirjaan [src/web_app.py](../../../src/web_app.py#L15) ja poistetaan vain eksplisiittisellä DELETE-pyynnöllä [src/web_app.py](../../../src/web_app.py#L63-L72). Jos käyttäjä sulkee sivun tai sulkee palvelimen uudelleen käynnistämättä, poistoa ei tapahdu. Pitkäaikainen käyttö voi lisätä muistijalanjälkeä ja mahdollistaa palvelun resursseilla pelaamisen.

**Korjausehdotus:** Lisää istunnolle aikaraja tai poistoväli, joka poistaa pitkään käyttämättömät pelit. Lisäksi `PeliIstunto` voisi sisältää viimeisimmän käytön ajan.

### 2. Keskusheriäisyys on puutteellinen toisistaan riippumattomille istunnoille

**Vakavuus:** Kevyt havainnointi

Istuntojen käsittely käyttää samaa globaalia lukkoa kierroksen koko ajan [src/web_app.py](../../../src/web_app.py#L123). Lukko tekee istunnoista turvallisia rinnakkaiskäytössä, mutta turhasti sarjallistaa kaikki pelit, vaikka ne ovat toisistaan riippumattomia.

**Korjausehdotus:** Lukon alle voidaan ottaa vain sanakirjan istunnon haku ja pelitilan muutokset on mahdollista yhdistää istuntokohtaiseen lukkoon. Nykyisessä yksinkertaisessa palvelimessa riski on pieni.

## Suunnitteluperiaatteet

- Ydinlogiikka on kohtuullisesti eroteltu: `KiviPaperiSakset`, `Tuomari` ja tekoälyt toimivat omissa luokissaan.
- Aliluokkien template-metodit ovat johdonmukaisia [src/kps.py](../../../src/kps.py#L52) ja [src/kps_tekoaly.py](../../../src/kps_tekoaly.py).
- Web-rajapinta säilyttää istuntotilan erillään pelilogiikasta [src/web_app.py](../../../src/web_app.py#L24-L28).
- Pelimuotojen luonti yhdelle paikalle `luo_peli`-funktiossa [src/kps.py](../../../src/kps.py#L104) vähentää ehdollisia riippuvuuksia.
- Sivun JavaScriptissä on jonkin verran toisteista voittajan nimi- ja tulostekstiin liittyvää logiikkaa, mutta se ei aiheuta nykyistä toiminnallista virhettä.

## Testien kattavuus ja laatu

Kaikki 11 Robot Framework -testiä läpäisivät. RobotCode-analyysi ei löytänyt syntaksi-, avainsana- tai argumenttiongelmia.

**Puuttuva kattavuus:**

- Testit kattavat API:n, mutta eivät oikeaa selainkäyttäytymistä tai JavaScript-koodia.
- Ei testata virheellistä JSON-dataa, liian suurta pyyntöä, DELETE-poistoa eikä samanaikaisten istuntojen käyttäytymistä.
- Kaksinpelissä ei testata ensimmäisen pelaajan voittavaa kahden pisteen johtoa [src/tests/web_game.robot](../../../src/tests/web_game.robot).
- Pelitilan poistuminen ei ole testattu suoraan.

**Korjausehdotus:** Erottele testit pelisääntöjen yksikkötesteihin ja HTTP/istuntotesteihin, ja lisää vähintään yksi selainpohjainen testaus tärkeimmille siirtymille.

## Tietoturva

- Sovellus ei käynnisty `debug=True`-tilassa [src/web_app.py](../../../src/web_app.py#L190).
- Koodissa ei löytynyt kovakoodattuja salaisuuksia.
- Pelimuoto ja siirto validoidaan ennen pelitilan muutosta [src/web_app.py](../../../src/web_app.py#L103-L134).
- JSON-pituus rajoitetaan 4096 tavuun [src/web_app.py](../../../src/web_app.py#L77-L92).
- Istuntotunnukset generoidaan salainen-tunnuksen kirjastolla [src/web_app.py](../../../src/web_app.py#L111).
- JavaScript käyttää `textContent`- ja `replaceChildren`-menetelmiä, joten käyttäjän siirto ei lisätä palvelimelta tulevaa HTML:ää suoraan DOM:iin [src/web/app.js](../../../src/web/app.js#L146-L151).

Tietoturvan kannalta sovellus on riittävän kunnolla validoitu arvioitujen tilanteiden osalta. Palvelin sitoo lisäksi vain localhost-osoitteen [src/web_app.py](../../../src/web_app.py#L189-L190).

## Läpikäydyt tiedostot

- [src/kps.py](../../../src/kps.py)
- [src/kps_pelaaja_vs_pelaaja.py](../../../src/kps_pelaaja_vs_pelaaja.py)
- [src/kps_tekoaly.py](../../../src/kps_tekoaly.py)
- [src/kps_parempi_tekoaly.py](../../../src/kps_parempi_tekoaly.py)
- [src/tuomari.py](../../../src/tuomari.py)
- [src/tekoaly.py](../../../src/tekoaly.py)
- [src/tekoaly_parannettu.py](../../../src/tekoaly_parannettu.py)
- [src/index.py](../../../src/index.py)
- [src/web_app.py](../../../src/web_app.py)
- [src/web/app.js](../../../src/web/app.js)
- [src/web/index.html](../../../src/web/index.html)
- [src/web/styles.css](../../../src/web/styles.css)
- [src/tests/web_game.robot](../../../src/tests/web_game.robot)
- [src/tests/libraries/game_api.py](../../../src/tests/libraries/game_api.py)
- [README.md](../../../README.md)
- [pyproject.toml](../../../pyproject.toml)
