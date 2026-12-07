# Kyselykieli

`query-language`-ohjelmassa pelaajahakuja voi muodostaa Pythonin `QueryBuilder`-rajapinnan lisäksi kyselymerkkijonona. `parse()` muuntaa merkkijonon matcher-olioksi, jonka voi antaa `Statistics.matches`-metodille.

## Syntaksi

Kysely koostuu yhdestä tai useammasta ehdosta:

| Ehto | Merkitys | Esimerkki |
| --- | --- | --- |
| `team = XXX` | Pelaajan joukkue on `XXX`. | `team = NYR` |
| `<attribuutti> >= <luku>` | Attribuutin arvo on vähintään luku. | `goals >= 10` |
| `<attribuutti> < <luku>` | Attribuutin arvo on lukua pienempi. | `goals < 20` |

Lukuehdoissa käytettäviä pelaajan numeerisia attribuutteja ovat `goals`, `assists` ja `points`. Joukkue ja attribuuttien nimet kirjoitetaan tunnisteina; joukkueen vertailuoperaattori on `=`.

Ehtoja voi yhdistää pienillä kirjaimilla kirjoitetuilla operaattoreilla `and` ja `or`. `not` kirjoitetaan yhden ehdon eteen. Operaattorien etusijajärjestys on:

1. `not`
2. `and`
3. `or`

Sulkeilla ryhmittelyä ei tueta. Esimerkiksi:

```text
kysely      ::= disjunktio
disjunktio  ::= konjunktio ("or" konjunktio)*
konjunktio  ::= unary ("and" unary)*
unary       ::= ["not"] ehto
ehto        ::= "team" "=" tunniste
             | tunniste (">=" | "<") luku
tunniste    ::= kirjain_tai_alaviiva (kirjain_tai_numero_tai_alaviiva)*
luku        ::= numero+
kirjain_tai_alaviiva ::= [A-Za-z_]
kirjain_tai_numero_tai_alaviiva ::= [A-Za-z0-9_]
numero      ::= [0-9]
```

Tunnisteet koostuvat ASCII-kirjaimista, numeroista ja alaviivoista, ja niiden ensimmäinen merkki on kirjain tai alaviiva. Luku on vähintään nolla. Avainsanat ja `team`-ehto ovat kirjainkokoriippuvaisia, ja joukkuevertailu on täsmällinen.

Esimerkiksi:

```text
team = PHI and assists >= 10 and goals < 10 or team = EDM and points >= 50
```

Tämä tarkoittaa `(team = PHI and assists >= 10 and goals < 10) or (team = EDM and points >= 50)`. `not team = NYR and goals >= 10` tarkoittaa `(not team = NYR) and goals >= 10`; `not` ei negaa koko `and`-ryhmää.

```mermaid
flowchart TD
    query["Kysely"] --> orLevel["or-taso"]
    orLevel --> andGroup1["and-ryhmä"]
    orLevel --> andGroup2["and-ryhmä"]
    andGroup1 --> condition1["Ehto"]
    andGroup1 --> notCondition["not + yksi ehto"]
    andGroup2 --> condition2["Ehto"]
    andGroup2 --> condition3["Ehto"]
```

## Käyttö

```python
from query_parser import parse

matcher = parse("team = NYR and goals >= 10 and goals < 20")

for player in stats.matches(matcher):
    print(player)
```

Esimerkkikyselyn tulos:

```text
Alexis Lafrenière    NYR          17 + 28 = 45
Jonny Brodzinski     NYR          12 + 7  = 19
Adam Fox             NYR          10 + 51 = 61
```

`or`-operaattoria voi käyttää useiden vaihtoehtoisten ehtoryhmien yhdistämiseen:

```python
matcher = parse(
    "team = PHI and assists >= 10 and goals < 10 "
    "or team = EDM and points >= 50"
)
```

Yksittäisen ehdon voi myös negaa:

```python
matcher = parse("not goals >= 10")
```

Tyhjä, keskeneräinen tai tuettoman syntaksin sisältävä kysely nostaa `ValueError`-poikkeuksen. Attribuutin kelvollisuus tarkistuu matcher-oliota testattaessa; tuntematon pelaajan attribuutti voi tällöin aiheuttaa `AttributeError`-poikkeuksen.

## Toteutuksen rakenne

[`src/query_parser.py`](./src/query_parser.py) tokenisoi kyselymerkkijonon ja jäsentää sen rekursiivisesti operaattorien etusijan mukaisesti. `_parse_or()` kokoaa `or`-ryhmät, `_parse_and()` niiden sisäiset `and`-ehdot ja `_parse_unary()` yksittäisen `not`-ehdon. `_parse_condition()` muuntaa atomisen ehdon builder-kutsuksi. Parseri muodostaa ehdot ja ryhmät `QueryBuilder`-luokan avulla; se ei sisällä pelaajakohtaista vertailulogiikkaa.

[`src/query_builder.py`](./src/query_builder.py) kokoaa olemassa olevista matchereista `And`-, `Or`- ja `Not`-rakenteet. Ehtojen suorituksesta vastaavat [`src/matchers.py`](./src/matchers.py)-tiedoston matcher-luokat. [`Statistics.matches`](./src/statistics.py) käy pelaajat läpi ja palauttaa ne, joille muodostetun matcherin `test(player)` palauttaa toden. [`src/index.py`](./src/index.py) näyttää käytännön esimerkin `parse()`-funktion käytöstä.

```mermaid
sequenceDiagram
    actor Kutsuja
    participant Parser as query_parser.parse
    participant Builder as QueryBuilder
    participant Matchers as matcher-luokat
    participant Stats as Statistics.matches

    Kutsuja->>Parser: parse(kyselymerkkijono)
    Parser->>Builder: muodosta ehtojen ja operaattorien rakenne
    Builder->>Matchers: rakenna And / Or / Not ja ehtomatcherit
    Parser-->>Kutsuja: matcher
    Kutsuja->>Stats: matches(matcher)
    Stats->>Matchers: test(player)
    Matchers-->>Stats: True / False
    Stats-->>Kutsuja: täsmäävät pelaajat
```
