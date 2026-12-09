#!/usr/bin/env python3
"""Genera cities/roma/delivery/CONSEGNA_YOUTUBE.md (6 lingue) e cities/roma/METADATA.md.
Orari: montaggio/eventi_roma.json (identico a quello rigenerato da years_roma.json = render vero, 15.840 fotogrammi = 660 s).
Regola (come Pittsburgh/Lione): capitolo = t_in capitolo (carta - 2,8 s); carta/sosta = t_in; arrotondato per difetto; voci a distanza >= 10 s
(se due sono piu' vicine si toglie la carta). Nessun cold open (R14). Uso: python3 cities/roma/delivery/gen_consegna.py"""
import json, os, math
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
E = json.load(open(os.path.join(ROOT, 'montaggio/eventi_roma.json')))
Y = json.load(open(os.path.join(ROOT, 'montaggio/years_roma.json')))
assert len(Y) == 15840 and abs(E['sources_card']['t_in'] - 652.0) < 0.01
L = ['en', 'fr', 'it', 'es', 'de', 'pt']
BC = dict(en='{} BC', fr='{} av. J.-C.', it='{} a.C.', es='{} a. C.', de='{} v. Chr.', pt='{} a.C.')
AD = dict(en='AD {}', fr='{}', it='{} d.C.', es='{} d. C.', de='{} n. Chr.', pt='{} d.C.')


def yr(lg, y):  # y: -753 = 753 BC; 64 = AD 64; >= 1000 = numero semplice
    if y < 0: return BC[lg].format(-y)
    return AD[lg].format(y) if y < 1000 else str(y)


# (tipo, chiave, anno, [en, fr, it, es, de, pt]); tipo: today | ch | card | sosta | src
T = [
 ('today', None, None, ['Rome today', "Rome aujourd'hui", 'Roma oggi', 'Roma hoy', 'Rom heute', 'Roma hoje']),
 ('ch', 'I', -753, ['I · Kings and Republic: Rome begins on the Palatine', 'I · Rois et République : Rome naît sur le Palatin', 'I · Re e Repubblica: Roma nasce sul Palatino', 'I · Reyes y República: Roma nace en el Palatino', 'I · Könige und Republik: Rom entsteht auf dem Palatin', 'I · Reis e República: Roma nasce no Palatino']),
 ('card', 'No more kings', -509, ['No more kings', 'Fin des rois', 'Fine dei re', 'Fin de los reyes', 'Das Ende der Könige', 'O fim dos reis']),
 ('card', 'The Gauls sack Rome', -390, ['The Gauls sack Rome', 'Les Gaulois pillent Rome', 'I Galli saccheggiano Roma', 'Los galos saquean Roma', 'Die Gallier plündern Rom', 'Os gauleses saqueiam Roma']),
 ('card', 'Disaster at Cannae', -216, ['Disaster at Cannae', 'Le désastre de Cannes', 'Il disastro di Canne', 'El desastre de Cannas', 'Die Katastrophe von Cannae', 'O desastre de Canas']),
 ('ch', 'II', -27, ['II · Imperial Rome: Augustus, first emperor', 'II · Rome impériale : Auguste, premier empereur', 'II · Roma imperiale: Augusto, primo imperatore', 'II · Roma imperial: Augusto, primer emperador', 'II · Kaiserliches Rom: Augustus, der erste Kaiser', 'II · Roma imperial: Augusto, o primeiro imperador']),
 ('card', 'The Great Fire', 64, ['The Great Fire of Rome', "Le grand incendie de Rome", "Il grande incendio di Roma", "El gran incendio de Roma", "Der Große Brand Roms", "O grande incêndio de Roma"]),
 ('card', 'The Colosseum opens', 80, ['The Colosseum opens', 'Le Colisée ouvre', 'Apre il Colosseo', 'Se inaugura el Coliseo', 'Das Kolosseum wird eröffnet', 'O Coliseu é inaugurado']),
 ('card', 'The Pantheon', 126, ['The Pantheon', 'Le Panthéon', 'Il Pantheon', 'El Panteón', 'Das Pantheon', 'O Panteão']),
 ('card', 'A wall for the whole city', 275, ['A wall for the whole city', 'Un rempart pour toute la ville', 'Le mura per tutta la città', 'Una muralla para toda la ciudad', 'Eine Mauer für die ganze Stadt', 'Uma muralha para toda a cidade']),
 ('card', "Old St. Peter's", 320, ["Old St. Peter's", "L'ancienne basilique Saint-Pierre", "L'antica basilica di San Pietro", 'La antigua basílica de San Pedro', 'Alt-St.-Peter', 'A antiga Basílica de São Pedro']),
 ('ch', 'III', 410, ['III · Fall and Faith: Alaric sacks Rome', 'III · Chute et foi : Alaric saccage Rome', 'III · Caduta e fede: Alarico saccheggia Roma', 'III · Caída y fe: Alarico saquea Roma', 'III · Untergang und Glaube: Alarich plündert Rom', 'III · Queda e fé: Alarico saqueia Roma']),
 ('card', 'The Western Empire ends', 476, ['The Western Empire ends', "L'Empire d'Occident prend fin", "Finisce l'Impero d'Occidente", 'Termina el Imperio de Occidente', 'Das Weströmische Reich endet', 'O Império do Ocidente chega ao fim']),
 ('card', 'The Pantheon becomes a church', 609, ['The Pantheon becomes a church', 'Le Panthéon devient une église', 'Il Pantheon diventa una chiesa', 'El Panteón se convierte en iglesia', 'Das Pantheon wird zur Kirche', 'O Panteão vira igreja']),
 ('card', 'Charlemagne', 800, ['Charlemagne is crowned', 'Charlemagne est couronné', 'Carlo Magno viene incoronato', 'Carlomagno es coronado', 'Karl der Große wird gekrönt', 'Carlos Magno é coroado']),
 ('card', 'The Normans', 1084, ['The Normans sack Rome', 'Les Normands saccagent Rome', 'I Normanni saccheggiano Roma', 'Los normandos saquean Roma', 'Die Normannen plündern Rom', 'Os normandos saqueiam Roma']),
 ('card', 'The Roman Senate returns', 1143, ['The Roman Senate returns', 'Le Sénat romain revient', 'Torna il Senato romano', 'Regresa el Senado romano', 'Der römische Senat kehrt zurück', 'O Senado romano volta']),
 ('ch', 'IV', 1309, ['IV · Medieval Rome: The popes leave', 'IV · Rome médiévale : les papes partent', 'IV · Roma medievale: i papi se ne vanno', 'IV · Roma medieval: los papas se van', 'IV · Das mittelalterliche Rom: Die Päpste ziehen fort', 'IV · Roma medieval: os papas partem']),
 ('ch', 'V', 1506, ['V · Renaissance and Baroque: A new St. Peter\'s', 'V · Renaissance et baroque : un nouveau Saint-Pierre', 'V · Rinascimento e Barocco: un nuovo San Pietro', 'V · Renacimiento y Barroco: un nuevo San Pedro', 'V · Renaissance und Barock: Ein neuer Petersdom', 'V · Renascimento e Barroco: uma nova Basílica de São Pedro']),
 ('card', "Bernini's square", 1676, ["Bernini's square", 'La place du Bernin', 'La piazza del Bernini', 'La plaza de Bernini', 'Berninis Platz', 'A praça de Bernini']),
 ('ch', 'VI', 1798, ['VI · Revolution and Unification: A Roman Republic', 'VI · Révolution et unification : une République romaine', 'VI · Rivoluzione e unificazione: una Repubblica romana', 'VI · Revolución y unificación: una República Romana', 'VI · Revolution und Einigung: Eine Römische Republik', 'VI · Revolução e unificação: uma República Romana']),
 ('card', 'Another Roman Republic', 1849, ['Another Roman Republic', 'Une autre République romaine', "Un'altra Repubblica romana", 'Otra República Romana', 'Noch eine Römische Republik', 'Outra República Romana']),
 ('ch', 'VII', 1871, ['VII · Capital of Italy: Rome becomes the capital', "VII · Capitale de l'Italie : Rome devient la capitale", "VII · Capitale d'Italia: Roma diventa capitale", 'VII · Capital de Italia: Roma se convierte en capital', 'VII · Hauptstadt Italiens: Rom wird Hauptstadt', 'VII · Capital da Itália: Roma se torna capital']),
 ('card', 'Half a million', 1900, ['Half a million people', "Un demi-million d'habitants", 'Mezzo milione di abitanti', 'Medio millón de habitantes', 'Eine halbe Million Einwohner', 'Meio milhão de habitantes']),
 ('card', 'March on Rome', 1922, ['March on Rome', 'Marche sur Rome', 'Marcia su Roma', 'Marcha sobre Roma', 'Marsch auf Rom', 'Marcha sobre Roma']),
 ('ch', 'VIII', 1944, ['VIII · Modern Rome: Liberation', 'VIII · Rome moderne : la Libération', 'VIII · Roma moderna: la Liberazione', 'VIII · Roma moderna: la Liberación', 'VIII · Das moderne Rom: Die Befreiung', 'VIII · Roma moderna: a Libertação']),
 ('card', 'Treaty of Rome', 1957, ['Treaty of Rome', 'Traité de Rome', 'Trattato di Roma', 'Tratado de Roma', 'Römische Verträge', 'Tratado de Roma']),
 ('card', 'The first metro line', 1980, ['The first metro line', 'La première ligne de métro', 'La prima linea della metropolitana', 'La primera línea de metro', 'Die erste U-Bahn-Linie', 'A primeira linha de metrô']),
 ('card', 'The Great Jubilee', 2000, ['The Great Jubilee', 'Le Grand Jubilé', 'Il Grande Giubileo', 'El Gran Jubileo', 'Das Große Jubiläum', 'O Grande Jubileu']),
 ('sosta', "The 2025 Jubilee opens at St. Peter's", 2025, ["The 2025 Jubilee opens at St. Peter's", "Le Jubilé 2025 s'ouvre à Saint-Pierre", 'Il Giubileo 2025 si apre a San Pietro', 'El Jubileo de 2025 se abre en San Pedro', 'Das Heilige Jahr 2025 beginnt am Petersdom', 'O Jubileu de 2025 abre em São Pedro']),
 ('src', None, None, ['Sources', 'Sources', 'Fonti', 'Fuentes', 'Quellen', 'Fontes']),
]


def t_of(kind, key):
    if kind == 'today': return 0.0
    if kind == 'ch': return next(c['t_in'] for c in E['chapters'] if c['num'] == key)
    if kind == 'card': return next(c['t_in'] for c in E['cards'] if c['title'] == key)
    if kind == 'sosta': return next(c['t_in'] for c in E['soste'] if c['title'] == key)
    return E['sources_card']['t_in']


_all = [(int(math.floor(t_of(k, key))), y, lab, k) for k, key, y, lab in T]
rows_k = []
for r in _all:   # voci a distanza >= 10 s: se due sono piu' vicine si toglie la carta (capitoli e soste restano)
    if rows_k and r[0] - rows_k[-1][0] < 10:
        if r[3] == 'card': continue
        if rows_k[-1][3] == 'card': rows_k.pop()
    rows_k.append(r)
rows = [(t, y, lab) for t, y, lab, k in rows_k]
for (a, _, _), (b, _, _) in zip(rows, rows[1:]): assert b - a >= 10, (a, b)
assert rows[0][0] == 0 and rows[-1][0] == 652
dropped = [r[2][0] for r in _all if r not in rows_k]
print('capitoli', len(rows), 'su', len(_all), 'voci; tolte per distanza < 10 s:', dropped)
fmt = lambda s: f'{s // 60}:{s % 60:02d}'


def chapters(lg, head):
    i = L.index(lg); out = [head]
    for s, y, lab in rows:
        out.append(f'{fmt(s)} {lab[i]}' + (f' ({yr(lg, y)})' if y is not None else ''))
    return '\n'.join(out)


TITLE = dict(
 en='EVOLUTION OF ROME | 3D City Timelapse (753 BC–NOW) | No AI',
 fr="ÉVOLUTION DE ROME | Timelapse 3D de la ville (753 av. J.-C.–AUJOURD'HUI) | Sans IA",
 it='EVOLUZIONE DI ROMA | Timelapse 3D della città (753 a.C.–OGGI) | Senza IA',
 es='EVOLUCIÓN DE ROMA | Timelapse 3D de la ciudad (753 a. C.–HOY) | Sin IA',
 de='ENTWICKLUNG VON ROM | 3D-Zeitraffer der Stadt (753 v. Chr.–HEUTE) | Ohne KI',
 pt='EVOLUÇÃO DE ROMA | Timelapse 3D da cidade (753 a.C.–HOJE) | Sem IA')
for lg in L: assert len(TITLE[lg]) <= 100, (lg, len(TITLE[lg]))

D = dict(
en="""Find your neighborhood: when does it fill in? Tradition says Rome began on the Palatine Hill in 753 BC, and it has been the capital of a kingdom, a republic, an empire, the popes and, since 1871, of Italy. Watch 2,778 years of Rome grow, from the first settlements to the Colosseum, the Aurelian Walls, the sacks, St. Peter's and the city of today.

NO AI imagery. Every frame is rendered from open data. Today's buildings, streets, rivers and parks come from OpenStreetMap. Building ages are statistical, not building by building: the 2011 ISTAT census says how many buildings of each census section were built in each period, and each building draws a year within those proportions, so a single building can be wrong and only the neighborhood is meaningful. Before 1919 the city is an approximate reconstruction, marked on screen; the ancient districts, the walls (the Servian and Leonine outlines are sketches, not surveyed lines) and every monument that no longer stands are estimated, and many monuments are simplified shapes. The terrain (Copernicus 30 m) is vertically exaggerated. Dates in the captions come from the sources listed below, mostly Wikipedia and Wikidata, not from primary sources.

Which city should grow next? Tell me in the comments. If a monument, a street or a date is wrong in your neighborhood, tell me that too: I would rather fix it.""",
fr="""Trouvez votre quartier : à quelle époque se remplit-il ? Selon la tradition, Rome est née sur le Palatin en 753 av. J.-C. ; elle a été la capitale d'un royaume, d'une république, d'un empire, des papes et, depuis 1871, de l'Italie. Voyez 2 778 ans de Rome, des premiers habitats au Colisée, aux murs d'Aurélien, aux sacs, à Saint-Pierre et à la ville d'aujourd'hui.

SANS IA. Chaque image est calculée à partir de données ouvertes. Les bâtiments, rues, fleuves et parcs actuels viennent d'OpenStreetMap. Les âges des bâtiments sont statistiques, pas bâtiment par bâtiment : le recensement ISTAT de 2011 indique combien de bâtiments de chaque section de recensement datent de chaque période, et chaque bâtiment tire une année selon ces proportions ; un bâtiment peut donc être faux, seul le quartier compte. Avant 1919, la ville est une reconstitution approximative, signalée à l'écran ; les quartiers antiques, les murailles (les tracés servien et léonin sont des esquisses, pas des relevés) et tous les monuments disparus sont estimés, et beaucoup de monuments sont des formes simplifiées. Le relief (Copernicus 30 m) est exagéré à la verticale. Les dates des légendes viennent des sources ci-dessous, surtout Wikipédia et Wikidata, pas de sources primaires.

Quelle ville devrait grandir la prochaine ? Dites-le-moi en commentaire. Si un monument, une rue ou une date est faux dans votre quartier, dites-le aussi : je préfère le corriger.""",
it="""Trova il tuo quartiere: quando si riempie? Secondo la tradizione Roma nacque sul Palatino nel 753 a.C. ed è stata capitale di un regno, di una repubblica, di un impero, dei papi e, dal 1871, d'Italia. Guarda 2.778 anni di Roma, dai primi insediamenti al Colosseo, alle Mura Aureliane, ai saccheggi, a San Pietro e alla città di oggi.

SENZA IA. Ogni fotogramma è calcolato da dati aperti. Edifici, strade, fiumi e parchi di oggi vengono da OpenStreetMap. Le età degli edifici sono statistiche, non edificio per edificio: il censimento ISTAT 2011 dice quanti edifici di ogni sezione di censimento sono stati costruiti in ogni periodo, e ogni edificio estrae un anno secondo quelle proporzioni; quindi un singolo edificio può essere sbagliato e conta solo il quartiere. Prima del 1919 la città è una ricostruzione approssimata, segnalata a schermo; i quartieri antichi, le mura (i tracciati serviano e leonino sono schizzi, non rilievi) e ogni monumento scomparso sono stimati, e molti monumenti sono forme semplificate. Il rilievo (Copernicus 30 m) è esagerato in altezza. Le date nelle didascalie vengono dalle fonti qui sotto, soprattutto Wikipedia e Wikidata, non da fonti primarie.

Quale città dovrebbe crescere dopo? Dimmelo nei commenti. Se un monumento, una strada o una data è sbagliata nel tuo quartiere, dimmelo: preferisco correggere.""",
es="""Encuentra tu barrio: ¿cuándo se llena? Según la tradición, Roma nació en el Palatino en el 753 a. C. y ha sido capital de un reino, una república, un imperio, de los papas y, desde 1871, de Italia. Mira 2778 años de Roma, desde los primeros asentamientos hasta el Coliseo, las murallas aurelianas, los saqueos, San Pedro y la ciudad de hoy.

SIN IA. Cada fotograma se calcula a partir de datos abiertos. Los edificios, calles, ríos y parques actuales vienen de OpenStreetMap. Las edades de los edificios son estadísticas, no edificio por edificio: el censo ISTAT de 2011 dice cuántos edificios de cada sección censal se construyeron en cada período, y cada edificio saca un año según esas proporciones; por eso un edificio puede estar mal y solo el barrio tiene sentido. Antes de 1919 la ciudad es una reconstrucción aproximada, marcada en pantalla; los barrios antiguos, las murallas (los trazados serviano y leonino son bocetos, no levantamientos) y todo monumento desaparecido son estimados, y muchos monumentos son formas simplificadas. El relieve (Copernicus 30 m) está exagerado en vertical. Las fechas de los rótulos vienen de las fuentes de abajo, sobre todo Wikipedia y Wikidata, no de fuentes primarias.

¿Qué ciudad debería crecer después? Dímelo en los comentarios. Si un monumento, una calle o una fecha está mal en tu barrio, dímelo también: prefiero corregirlo.""",
de="""Finde dein Viertel: Wann füllt es sich? Der Überlieferung nach entstand Rom 753 v. Chr. auf dem Palatin; es war Hauptstadt eines Königreichs, einer Republik, eines Kaiserreichs, der Päpste und ist seit 1871 die Hauptstadt Italiens. Sieh 2.778 Jahre Rom, von den ersten Siedlungen zum Kolosseum, zur Aurelianischen Mauer, zu den Plünderungen, zum Petersdom und zur Stadt von heute.

OHNE KI. Jedes Bild wird aus offenen Daten berechnet. Heutige Gebäude, Straßen, Flüsse und Parks stammen von OpenStreetMap. Das Alter der Gebäude ist statistisch, nicht gebäudegenau: Die ISTAT-Volkszählung 2011 sagt, wie viele Gebäude jeder Zählbezirk in jeder Periode gebaut wurden, und jedes Gebäude zieht ein Jahr nach diesen Anteilen; ein einzelnes Gebäude kann also falsch sein, nur das Viertel zählt. Vor 1919 ist die Stadt eine ungefähre Rekonstruktion, auf dem Bildschirm markiert; die antiken Viertel, die Mauern (die servianische und die leoninische Mauer sind Skizzen, keine vermessenen Linien) und jedes nicht mehr stehende Monument sind geschätzt, und viele Monumente sind vereinfachte Formen. Das Gelände (Copernicus 30 m) ist in der Höhe überhöht. Die Daten in den Einblendungen stammen aus den unten genannten Quellen, vor allem Wikipedia und Wikidata, nicht aus Primärquellen.

Welche Stadt soll als Nächstes wachsen? Sag es mir in den Kommentaren. Wenn in deinem Viertel ein Monument, eine Straße oder ein Datum falsch ist, sag es mir auch: Ich korrigiere lieber.""",
pt="""Encontre o seu bairro: quando ele se enche? Segundo a tradição, Roma nasceu no Palatino em 753 a.C. e foi capital de um reino, de uma república, de um império, dos papas e, desde 1871, da Itália. Veja 2.778 anos de Roma, dos primeiros assentamentos ao Coliseu, às Muralhas Aurelianas, aos saques, a São Pedro e à cidade de hoje.

SEM IA. Cada quadro é calculado a partir de dados abertos. Os edifícios, ruas, rios e parques atuais vêm do OpenStreetMap. As idades dos edifícios são estatísticas, não edifício por edifício: o censo ISTAT de 2011 diz quantos edifícios de cada setor censitário foram construídos em cada período, e cada edifício sorteia um ano conforme essas proporções; por isso um edifício pode estar errado e só o bairro tem significado. Antes de 1919 a cidade é uma reconstrução aproximada, marcada na tela; os bairros antigos, as muralhas (os traçados serviano e leonino são esboços, não levantamentos) e todo monumento que não existe mais são estimados, e muitos monumentos são formas simplificadas. O relevo (Copernicus 30 m) é exagerado na vertical. As datas das legendas vêm das fontes abaixo, sobretudo Wikipédia e Wikidata, não de fontes primárias.

Qual cidade deve crescer a seguir? Diga nos comentários. Se um monumento, uma rua ou uma data estiver errado no seu bairro, diga também: prefiro corrigir.""")

HEAD = dict(en='CHAPTERS', fr='CHAPITRES', it='CAPITOLI', es='CAPÍTULOS', de='KAPITEL', pt='CAPÍTULOS')
NAME = dict(en='ENGLISH (main)', fr='FRANÇAIS', it='ITALIANO', es='ESPAÑOL', de='DEUTSCH', pt='PORTUGUÊS (BR)')

SRC = """SOURCES AND LICENSES
- Buildings, streets, rivers, parks: © OpenStreetMap contributors (ODbL), Geofabrik extract of central Italy.
- Building ages: ISTAT 2011 census sections (number of buildings per period of construction), used statistically; before 1919 the years are estimated from historical zones.
- Terrain: Copernicus GLO-30 DEM (ESA / European Commission), vertically exaggerated.
- History: Wikipedia EN/IT and Wikidata (Roman Kingdom, Roman Republic, Colosseum, Pantheon, Aurelian Walls, Servian Wall, Leonine City, Sack of Rome (410), Sack of Rome (1527), Capture of Rome, Liberation of Rome, Treaty of Rome, Holy Year, Jubilee 2025, History of Rome and the other articles on the sources card). Population: census figures from Wikidata, estimates from Wikipedia IT and EN, shown with their type.
- Music: "Waking to Reality" by Unicorn Heads and "Monument" by TrackTribe, both from the YouTube Audio Library.

Rendered with an open-source 3D pipeline. Corrections are welcome in the comments."""

TAGS = ("rome, evolution of rome, rome history, history of rome, rome 3d, 3d timelapse, city timelapse, city evolution, how rome grew, ancient rome, "
        "roman empire, roman forum, colosseum, pantheon, aurelian walls, st peter's basilica, vatican, sack of rome, rome timelapse, no ai, "
        "storia di roma, evoluzione di roma, roma antica, roma 3d, histoire de rome, 3d map, urban history, timelapse cities")
assert len(TAGS) <= 500, len(TAGS)

PIN_EN = """Find your neighborhood: when does it fill in? Tell me in the comments (and the century you think it should be).

Which city should grow next? Vote with a comment.

Limits, so you can check: building ages are statistical, not per building. The 2011 ISTAT census gives, for each census section, how many buildings date from each period, and each building draws a year within those proportions, so only the neighborhood is meaningful. Before 1919 the city is a reconstruction; ancient districts and walls are approximate (the Servian and Leonine outlines are sketches) and many monuments are simplified shapes. Dates come from Wikipedia and Wikidata, not primary sources. If a date, a street or a monument is wrong, write it here and I will fix it."""
PIN_IT = """Trova il tuo quartiere: quando si riempie? Scrivilo nei commenti (e il secolo in cui pensi che dovrebbe comparire).

Quale città dovrebbe crescere dopo? Vota con un commento.

I limiti, così puoi controllare: le età degli edifici sono statistiche, non edificio per edificio. Il censimento ISTAT 2011 dice, per ogni sezione di censimento, quanti edifici risalgono a ogni periodo, e ogni edificio estrae un anno secondo quelle proporzioni: conta solo il quartiere. Prima del 1919 la città è una ricostruzione; i quartieri antichi e le mura sono approssimati (i tracciati serviano e leonino sono schizzi) e molti monumenti sono forme semplificate. Le date vengono da Wikipedia e Wikidata, non da fonti primarie. Se una data, una strada o un monumento è sbagliato, scrivilo qui e correggo."""

SLIM = [(t, y, lab) for t, y, lab in rows]
o = ['# Roma: consegna completa YouTube (canale Timelapse Cities)\n',
     f"Orari FINALI dal years.json vero del pod (`montaggio/years_roma.json`: 15.840 fotogrammi = 660,0 s = 11:00; eventi `montaggio/eventi_roma.json` identici a quelli rigenerati da quegli anni). Regola: capitolo = t_in capitolo (carta - 2,8 s o fine della carta precedente); carta/sosta = t_in; arrotondato per difetto; tutte le voci distano >= 10 s (verificato dallo script `gen_consegna.py`; carte tolte per distanza: {', '.join(dropped) or 'nessuna'}). **Nessun cold open (R14)**: un solo elenco di capitoli, valido per il montaggio normale (video del pod + overlay + audio, stessa durata 660 s). Sources = 10:52 (carta fonti 652-660 s). Capitolo I a 0:12, titolo a schermo a 9,5 s.\n",
     "Cosa NON e' in questo file: la miniatura finale (serve il video: `COPERTINA.md`), il link del video nei testi Reddit (`{{URL_VIDEO}}`), le regole dei subreddit (non verificate).\n"]
for lg in L:
    o += [f'\n---\n\n## {NAME[lg]}\n', '### Titolo', '```', TITLE[lg], '```', f'(lunghezza {len(TITLE[lg])})\n', '### Descrizione', '```',
          D[lg] + '\n\n' + chapters(lg, HEAD[lg]) + '\n\n' + SRC, '```']
    assert len(D[lg]) + len(SRC) + 1500 < 5000, (lg, len(D[lg]))
o += ['\n---\n', f'## TAG (un solo campo YouTube, tutte le lingue insieme; {len(TAGS)} caratteri su 500)', '```', TAGS, '```\n',
      '## Commento fissato (EN + IT)', '```', PIN_EN, '```', '```', PIN_IT, '```\n',
      '## Impostazioni', 'Non per bambini. Aggiungere le 5 traduzioni (fr, it, es, de, pt-BR) di titolo e descrizione nella scheda video. Miniatura: `COPERTINA.md`. Montaggio, copertine, LIGHT: `MONTAGGIO.md`. Reddit, distribuzione, nota stampa: `REDDIT_DISTRIBUZIONE.md`. Note e livelli di certezza: `cities/roma/METADATA.md`.\n',
      '## Cosa manca / dipende',
      '- Miniatura finale: dipende dai fotogrammi del video del pod (comando in `COPERTINA.md`); la bozza ha la meta\' sinistra quasi vuota (753 a.C.).',
      '- Link del video nei testi Reddit/stampa (`{{URL_VIDEO}}`): dopo la pubblicazione.',
      '- Licenza ISTAT 2011 e Geofabrik/OSM: credito scritto come sulla carta fonti del video; i termini ISTAT non verificati [Guessing: CC BY].',
      '- Nessuna percentuale di edifici "veri" in descrizione: non misurata per Roma.',
      '- Descrizione 6 lingue: traduzioni mie, nessun revisore madrelingua (it e\' la lingua locale, controllarla).']
open(os.path.join(ROOT, 'cities/roma/delivery/CONSEGNA_YOUTUBE.md'), 'w').write('\n'.join(o) + '\n')

# ---- METADATA.md (formato Lione: titolo, descrizione EN con capitoli, tag, titoli tradotti, note) ----
m = ['# Roma: METADATA (YouTube)\n',
     "Orari dei capitoli dal render vero (`montaggio/years_roma.json`, 15.840 fotogrammi = 660 s), non a mano. Primo capitolo 0:00, voci a >= 10 s, nessun cold open (R14). Tutte le lingue e i blocchi pronti da incollare: `delivery/CONSEGNA_YOUTUBE.md` (generato da `delivery/gen_consegna.py`).\n",
     '## Title (<= 100 characters)', TITLE['en'], '',
     '## Description (EN)', D['en'] + '\n\n' + chapters('en', 'CHAPTERS') + '\n\n' + SRC, '',
     f'## Tags (EN + IT/FR, <= 500; {len(TAGS)} used)', TAGS, '', '## Titles (translations)']
m += [f'- {lg}: {TITLE[lg]}' for lg in L[1:]]
m += ['', '## Pinned comment (EN)', PIN_EN, '', '## Commento fissato (IT)', PIN_IT, '',
      '## Note for the owner (IT, not for YouTube)', '',
      'Livelli: [Certain] verificato su file/codice, [Likely] probabile, [Guessing] ipotesi.', '',
      '### Verificato',
      '- [Certain] Orari: `eventi_roma.json` committato = rigenerato da `years_roma.json` (confronto identico); 8 capitoli, 82 carte, 22 soste, Sources 652,0 s.',
      '- [Certain] Anni degli edifici = statistica per sezione ISTAT 2011 (`prep_roma.py`: anno estratto a caso con le proporzioni della sezione; "prima del 1919" distribuito per zona storica). Per questo l\'invito e\' "trova il tuo QUARTIERE", non "il tuo edificio" (Lione/Valencia erano per edificio/gruppo).',
      '- [Certain] La carta fonti a schermo gia\' dichiara: OSM (ODbL), ISTAT 2011 statistico e "before 1919 estimated", Copernicus GLO-30, Wikipedia EN, Wikidata, musica.',
      '- [Certain] Rilievo con esagerazione verticale 1,6 (`prep_roma.py`, default `dem_exag`): detta in descrizione.',
      '- [Certain] Mura Serviana e Leonina = schizzi (MISSING.md): detto in descrizione. Tutte le fonti storiche sono secondarie (Wikipedia/Wikidata): detto.',
      '### Non verificato / rischi',
      '- [Likely] 753 a.C. e\' tradizione: la prima scheda dice "Tradition dates", la descrizione dice "Tradition says". Il titolo/miniatura "753 BC" e\' la data tradizionale (nessuna fonte primaria letta).',
      '- [Guessing] Il modello non spopola la citta\' (MISSING.md): i quartieri imperiali possono restare visibili nel medioevo finche\' l\'edificio attuale non li sostituisce; nel gate c\'e\' un\'ipotesi di incendi `destroy` 455-547. Non scritto in descrizione: controllare nel video finale (5:00-6:00) prima di dire altro.',
      '- [Guessing] I conteggi "2,778 anni" seguono la carta a schermo (753 a.C. -> 2026, senza anno zero).',
      '- [Certain] Carte `conf: low` NON usate nei capitoli ne\' in descrizione: Curia Hostilia (-650), Circo Massimo (-329), "un milione o piu\'" (150), "30.000" (552). Altre `conf: medium`: tradizione 753, Cloaca Maxima, Pantheon 126 (usato nei capitoli: data "probabilmente").',
      '- [Likely] Termini ISTAT (licenza) non letti; credito come sulla carta fonti.',
      '- Capitoli: carte tolte per distanza < 10 s: ' + (', '.join(dropped) or 'nessuna') + ' (restano nel video, non nell\'elenco). Non in elenco per scelta: Sacco di Roma 1527 (7:53, a 9 s dal capitolo V delle 7:44; per averlo togli il capitolo V dalla riga o sposta l\'altra voce), Ides of March (2:00, a 4 s dal capitolo II).']
open(os.path.join(ROOT, 'cities/roma/METADATA.md'), 'w').write('\n'.join(m) + '\n')
print('ok', len(rows), 'voci; ultima', fmt(rows[-1][0]), '; tag', len(TAGS), '; desc max', max(len(D[l]) + len(SRC) + 1500 for l in L))
for t, y, lab in rows: print(fmt(t), lab[0])
