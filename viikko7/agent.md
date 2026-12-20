Agentti päätyi mielestäni hyvinkin toimivaan ratkaisuun, jonka totesin testaamalla sovellusta selaimessa.
En käyttänyt web-käyttöliittymän tekemiseen plan-modea, enkä joutunut ohjaamaan sitä matkan varrella.
Testit olivat hyvät, mutta ne menivät alunperin väärään kansioon, josta pyysin ne siirtämään.
Agentin tekemä koodi on riittävän ymmärrettävää. Agentti muutti kps.py ja kps_tekoaly.py tiedostojen rakennetta jonkin verran käyttöliittymän toteutuksessa, mm. tekemällä näille konstruktorit ja siirtämällä metodeja piiloon.
Itse tehtävän muutoksen toteutus oli kohtalaisen helppoa.
Agentti noudatti prompt-tiedoston ohjeita mielestäni hyvin. Varmistin sen lukemalla raportin läpi (ja vielä varmistamalla agentilta). En tosin ollut laittanut tiedostoon raportin tallennusmuotoa tai -sijaintia, joten se tuli kertoa vielä agentille.
Katselmointi löysi ihan järkeviä asioita, suurimpana korjausehdotuksena jokaisen pelin kattavan `sessions`-sanakirjan mahdollisen resurssirohmuamisen (joka ei tosin muodostu ongelmaksi kun peliä ei pelata tunteja). Tämä korjattiin lisäämällä istunnolle aikaraja.
Opin, että prompteja voi kirjoittaa .md tiedostoina ja käyttää sitten Local-harnessissa.
