Agentin ensimmäinen suunnitelma näytti jo toteutettavalta, joten pyysin agenttia lisäämään not-operaation kyselykieleen. Suunnitelmassa otettiin ensin ongelma ja lähestymistapa, suunniteltiin pienet, erikseen testattavat askeleet, tehtiin rajaukset ja päätökset ja muodostettiin todo-lista.

Suunnitelmasta poikettiin vähän, mm. alun perin tarkoitus oli nostaa 'ValueError'-poikkeus parse()-vaiheessa tuntemattoman syntaksin sisältävässä kyselyssä, mutta se tapahtuukin myöhemmin, matcher-oliota testatessa, jolloin 'AttributeError' on mahdollinen. Tästä mainittiin dokumentaatiossa.

Koodi on pääosin ymmärrettävää, mutta esim '_parse_unary' ei itselle nimen perusteella ollut ilmiselvä, joten sitä piti hiukan selventää.

En ole itseasiassa käyttänyt plan-moodia aikaisemmin, ja näkisin, että sillä voidaan välttää ylimääräisiä virheitä ja väärinkäsityksiä itse koodin generoinnissa, kun raamit ovat asetettu ennen kuin aletaan toteuttaa.
