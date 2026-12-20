# Kivi, paperi, sakset

Projektissa on komentoriviversio ja selaimessa pelattava käyttöliittymä. Web-versio käyttää samaa peliluokkien ja tuomarin logiikkaa kuin komentoriviversio.

## Web-käyttöliittymä

Käynnistä palvelin projektin juurihakemistosta:

```sh
uv run python src/web_app.py
```

Avaa selaimessa [http://127.0.0.1:8000](http://127.0.0.1:8000). Palvelin kuuntelee vain paikallisella koneella eikä käytä porttia 5000. Pysäytä se painamalla `Ctrl+C`.

Web-käyttöliittymässä voi pelata kaksinpeliä samalla laitteella tai valita helpon tai muistavan tekoälyn. Aiemmat kierrokset ja niiden tulokset näkyvät pelinäkymän alareunassa. Peli päättyy, kun pelaajalla on vähintään kolme voittoa ja vähintään kahden voiton johto. Pelitila säilyy palvelimen muistissa palvelimen käynnissäolon ajan.

## Komentoriviversio

```sh
uv run python src/index.py
```

## Robot Framework -testit

Robot-testit käynnistävät web-palvelimen automaattisesti ja testaavat käyttöliittymän tarjoilun sekä pelin HTTP-rajapinnan eri pelimuodoissa:

```sh
uv run robotcode analyze code src/tests/
uv run robot src
```

Virtuaaliympäristön aktivoimisen jälkeen testit voi ajaa myös suoraan komennolla `robot src`. Testipalvelin käyttää porttia 8000, jonka tulee olla vapaana testien ajon aikana.
