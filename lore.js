// Zu jeder Karte: eine kurze Geschichte aus der Welt von Runenfurt (STORY) und eine genaue Erklärung, was sie
// im Kampf tut (explain). Die Erklärung wird aus den Kartenwerten erzeugt und stimmt deshalb immer mit dem Spiel überein.
//
// Die Welt in Kürze, damit neue Texte dazu passen: Ein Strom teilt das Land, die Furt ist der einzige Übergang. Die Riesen haben einst
// Runensteine an ihre Ufer geschleppt; aus ihnen kommt die Kraft. Seit der Runenkönig tot und sein Thron leer ist, haben zwei Heere
// drei Kriege um die Furt geführt, und keiner hat etwas entschieden. Im ersten fielen so viele, dass man die Gebeinhallen baute; im
// zweiten begrub ein Bergsturz in der Eisenklamm ein ganzes Heer; der dritte endete auf dem Aschenfeld. Wer an der Furt stirbt, bleibt
// nicht immer liegen. Ton: nüchtern wie eine Chronik, trocken, kein Kalauer.
import { CARDS, UNITS, RUNES, RUNE_LEVEL, TOWER_SPELL_FACTOR, UNIT_NAMES } from './cards.js';
import { cardMult, towerMult, towerDmg } from './sim.js';

// Die Befehle der Feldherren, wie man sie von der anderen Seite erlebt (Regeln und eigene Fassung: taktik.js FELDHERREN)
export const FEIND_BEFEHL = {
  konrad: 'Fünf Sekunden lang laufen und schlagen alle Truppen des Gegners deutlich schneller.',
  borin: 'Acht Sekunden lang nehmen Türme und Gebäude des Gegners nur halben Schaden und werden ausgebessert.',
  ysolde: 'Wo zuletzt Truppen fielen, stehen bis zu sechs Skelette für den Gegner auf.',
  grimma: 'Sechs Sekunden lang schlagen die Truppen des Gegners 30 % härter, Verwundete heilen dabei.',
  malachar: 'Deine Truppen in der feindlichen Hälfte stehen zwei Sekunden still und verbrennen.',
  fuchs: 'Die nächste Karte des Gegners kostet zwei Kraft weniger und kämpft sofort.',
};
export const STORY = {
  waldlaeufer: 'Jäger aus dem Moosgrund, denen der Krieg das Wild vertrieben hat. Man bezahlt sie für jeden Pfeil, den sie aus einem Toten ziehen können.',
  steinhueter: 'Riesen haben die Runensteine an die Furt geschleppt, in Ketten und unter der Peitsche. Die Ketten tragen sie noch. An die Türme, von denen aus man ihnen zusah, erinnern sie sich gut.',
  wurzelwichte: 'Sie hausen in Löchern unter den alten Grenzsteinen. Was nach einer Schlacht liegen bleibt, wird geplündert – gleich, für welche Seite es gekämpft hat.',
  sturmkraehen: 'Dreihundert Jahre hockten sie als Wasserspeier auf den Dächern der Hohen Feste. Am Morgen nach dem Tod des Runenkönigs waren die Dächer leer.',
  nebelrochen: 'Als Ei aus dem Nebelhain geraubt und an der Kette großgezogen. Er kennt den Hunger und den Mann mit dem Fleischhaken.',
  funkenweberin: 'Die Narben hat er von seinem ersten Versuch. Der zweite, sagt man, war das Fischerdorf an der Graufurt.',
  torknacker: 'Der Eber wurde an Palisaden abgerichtet, mit dem Kopf voran, bis er nichts anderes mehr kannte. Der Ork lenkt ihn kaum. Er schlägt nur zu, wenn das Tor schon splittert.',
  eisenwaechter: 'Das Lehen ist verbrannt, der Eid gilt noch. Er steht in der ersten Reihe, weil dort schon sein Vater stand und dessen Vater.',
  hammerschmied: 'Er richtete in der Eisenklamm, bis es dort niemanden mehr zu richten gab. Dem Heer folgt er auf eigene Rechnung. Bezahlt wird nach Köpfen.',
  glutling: 'Am Glutkessel verbrannte man die Verräter des zweiten Krieges. Manche Schädel brennen bis heute und suchen jemanden, der das Feuer mit ihnen teilt.',
  klingentaenzerin: 'Sie kam mit vier Brüdern von den Frostzinnen und trägt zwei ihrer Äxte. Die anderen beiden liegen mit ihren Besitzern im Strom.',
  bolzenschuetzin: 'Söldnerin, Vertrag auf Monate, Sold im Voraus. Sie zielt sorgfältig, denn verschossene Bolzen gehen auf ihre Rechnung.',
  donnerkaefer: 'Genäht aus den Häuten, die ein Feldzug übrig lässt. Am Brenner steht ein Skelett, denn von den Lebenden wollte keiner einsteigen.',
  frostschamane: 'Sieben Winter lang hielt er allein Wache an einem vereisten Pass der Frostzinnen. Als er herabstieg, kam das Eis mit.',
  kieselbande: 'In den Gebeinhallen liegen die Toten des ersten Krieges, nach Fähnlein geschichtet. Wer das richtige Zeichen in die Wand ritzt, bekommt ein ganzes davon.',
  erzritter: 'Zuletzt öffnete er das Visier am Runenthron, vor dem König, den er schützen sollte. Seither ist der Helm geschlossen, und niemand hat ihn essen sehen.',
  wurzelmutter: 'Nach jeder Schlacht geht sie über das Feld und schließt den Gefallenen die Augen. Sie merkt sich, wo sie liegen.',
  hornbulle: 'Der Rest des Reiterbanners der Hohen Feste. Das Pferd trägt mehr Eisen als er, und beide wissen, dass man im Galopp nicht mehr umkehrt.',
  sternschlag: 'Drei Silben, die von den Magiern der Alten Sternwarte nur im Freien gesprochen werden. Die Regel ist jünger als der Krater im Hof.',
  hagelschauer: 'Zweihundert Bogen hinter dem Hügel, ein Handzeichen, dann wird es dunkel. Gezielt wird nicht.',
  wurzelgriff: 'Unter dem Moosgrund liegt ein Wald begraben, der älter ist als die Furt. Seine Wurzeln greifen nach allem, was warm ist.',
  heilquell: 'Ein Kreis aus Kreide, Salz und dem Staub eines Runensteins. Er schließt Wunden. Was man gesehen hat, nimmt er nicht weg.',
  funkenschlag: 'Darüber singt niemand Lieder. Er hält einen Mann gerade so lange auf, wie ein anderer braucht, um zuzustechen.',
  sumpfdunst: 'Im Schattenmoor füllt man den Dunst über den Leichengruben in Tonkrüge. Getragen werden sie mit ausgestrecktem Arm.',
  kriegstrommel: 'Schlag auf Schlag, bis keiner mehr seinen Namen weiß. Müde werden sie erst danach, falls es ein Danach gibt.',
  steinschleuder: 'Gegossen aus den Glocken des Fischerdorfs an der Graufurt. Man hört es noch, wenn sie feuert.',
  erdloch: 'Äste, Häute und Schädel, in einer Nacht zusammengebunden. Wer die Schädel zählen kann, steht zu nah.',
  dornwerfer: 'Ihre Speere schnitzen sie aus den Zaunpfählen verlassener Höfe. An Holz fehlt es an der Furt nicht mehr.',
  nachtfalter: 'Zu Tausenden hängen sie im Nebelhain an den toten Stämmen. Nach den großen Schlachten sind sie die Ersten, die kommen.',
  kraehenschwarm: 'Einzeln holen sie Schafe. Im Schwarm holen sie die Wachen von den Zinnen und lassen die Rüstungen über dem Hof fallen.',
  schildknappen: 'Sie fielen am Tor der Gebeinhallen und haben ihren Posten nie verlassen. Mit einer Ablösung rechnet keiner mehr.',
  brockenwerfer: 'Im dritten Krieg brachte man das größte Rohr nicht den Berg zur Hohen Feste hinauf. Also kettete man es einem Riesen auf die Schulter. Abgenommen hat es ihm niemand.',
  gewitterkarren: 'In der Donnerschlucht fangen die Zwerge den Blitz in Kupfer. Der Lenker wechselt oft.',
  kegler: 'Er rollt Felsen den Hang hinab, seit es den Hang gibt. Irgendwann hat jemand eine Straße darunter gebaut.',
  sternschuetzin: 'Ihr Volk ging fort, als man die ersten Grenzsteine setzte. Sie blieb, um zu sehen, wem das Land am Ende gehört. Bisher niemandem.',
  wuehler: 'Er hat die Stollen der Eisenklamm gegraben und weiß, unter welchem Turm sie enden. Bezahlt wurde er nie. Nun kommt er selbst.',
  blitzfaenger: 'Auf dem Dach der Alten Sternwarte hielt er seinen Stab in jedes Gewitter, bis eines antwortete. Auf dem linken Ohr hört er seither nur noch Donner.',
  trommelschlaeger: 'Das Fell seiner Trommel stammt vom letzten Trommler. So wird es seit fünf Geschlechtern gehalten.',
  eisbrocken: 'Ein Stück Gletscher, in das die Frostmagier das Wort für Gehen gemeißelt haben. Das Wort für Halten haben sie weggelassen.',
  panzerbaer: 'Man hielt ihn in den Gewölben unter dem Runenthron und warf ihm Verurteilte vor. Als niemand mehr kam, ging er nachsehen.',
  basaltriese: 'Fünf zerbrochene Runensteine, aufeinandergesetzt und mit einem Wort geweckt. Den Namen des Meisters hat man aus den Büchern gekratzt.',
  weitschuetzin: 'Auf vierhundert Schritt hört man nicht, was der Getroffene ruft. Sie sagt, das sei der ganze Vorteil.',
  blasrohrwicht: 'Er schläft auf dem Baum und jagt vom Baum. Wer sich an den Hals greift, hat ihn nicht gesehen und wird es auch nicht mehr.',
  panzerhornisse: 'Er saß über dem Tor der Hohen Feste und sah jeden, der hindurchging. Die Rüstung hat er dem letzten Burgvogt abgenommen.',
  laternenfisch: 'Zwei Kriege lang lag er am Glutkessel an der Kette und hielt den Schmieden die Essen heiß. Im dritten riss die Kette.',
  nebelschleicher: 'Die Alten sagen, er mähe nur, was ohnehin fallen wird. Sehen kann man ihn erst, wenn man gemeint ist.',
  zuendler: 'Ein Sappeur, an der eigenen Lunte gestorben. Der Tod hat ihm die Vorsicht genommen, nicht das Handwerk.',
  sprengkaefer: 'Man bindet ihnen das Fass vor die Rippen, zündet die Lunte an und zeigt auf das Tor. Skelette fragen nicht, wie sie zurückkommen.',
  feldheilerin: 'Ihr Orden pflegte die Kranken an der Graufurt, bis das Dorf brannte. Sie pflegt noch immer. Der Streitkolben ist für die anderen.',
  fasstraeger: 'Unter der Eisenklamm fand man das Grab eines Riesen. Man legte ihm eine Bombe in die Hand, und die Hand schloss sich.',
  schattenjaegerin: 'Drei Heerführer haben ein Kopfgeld auf sie ausgesetzt. Keiner von ihnen musste es je bezahlen.',
  wurzelkoenig: 'Er verlor den ersten Krieg und jeden Mann, der ihm folgte. Sie folgen ihm noch immer.',
  windlaeufer: 'Er lehrte die Söhne beider Heere das Fechten, bevor sie gegeneinander zogen. Nun bringt er zu Ende, was er angefangen hat.',
  frostnacht: 'In der längsten Nacht auf den Frostzinnen erfror ein ganzes Lager im Stehen. Die Magier haben sich gemerkt, wie das ging.',
  donnerkeil: 'Der Himmel über der Donnerschlucht schlägt in das ein, was am höchsten steht. Man muss ihm nur sagen, wohin er sehen soll.',
  felssturz: 'Im zweiten Krieg lösten Bergleute in der Eisenklamm eine ganze Wand und begruben ein Heer. Welches, darüber streitet man bis heute.',
  wichtwurf: 'Drei passen hinein, wenn man den Deckel zunagelt. Öffnen muss man es nicht.',
  rollstein: 'Gebaut, um Straßen zu ebnen. Die Stacheln kamen mit dem Krieg dazu.',
  wirbelwind: 'Die Kiefern der Sturmhöhe neigen sich alle zu einem Punkt. Dort hat einmal jemand den Wind gerufen.',
  sonnenspiegel: 'Das Drachenmaul ist echt. Der Turm wurde darum herum gemauert.',
  kesselturm: 'Das Pech im Kessel ist seit dem zweiten Krieg nicht kalt geworden. Der Knecht, der nachlegt, ist seit dem zweiten Krieg tot.',
  fernschleuder: 'Zuerst warf man Steine, dann Bienenkörbe, dann die Boten des Gegners. Am Ende kam man auf Steine zurück.',
  glutofen: 'In diesem Ofen brannte die Eisenklamm ihr Erz. Als die Arbeiter flohen, stand er auf und ging ihnen nach.',
  kraftquell: 'Wo ein Runenstein in die Erde gesunken ist, steigt die Kraft auf wie Wasser. Man schöpft sie. Getrunken hat sie noch jeder nur einmal.',
  kieseltrio: 'Drei Tote, ein Grab, kein Name. Im Krieg wurde an Steinen gespart.',
  flussraeuber: 'Sie kamen den Strom herauf, um zu plündern, und fanden zwei Heere, die sie dafür auch noch bezahlten. Seither kommen sie jedes Frühjahr.',
  sturmbrueder: 'Im Norden gilt ein Mann als tot, sobald er das Schiff betritt. Was er danach tut, kostet ihn nichts mehr.',
  flugsamen: 'Gezimmert für einen, belegt mit sieben. Die Seelen, die ihn tragen, haben kein eigenes Grab bekommen.',
  wurzelrotte: 'Die einen stechen, die anderen werfen, und hinterher streiten sie um die Stiefel. Für einen Überfall reicht die Ordnung.',
  frostling: 'Ein Kundschafter, im Herbst auf den Frostzinnen verloren und im Frühjahr gefunden. Nur der Kopf war noch zu gebrauchen.',
  funkling: 'In der Donnerschlucht schmieden sie Schädel aus Eisen und hängen sie an Ketten in die Wolken. Was sie herunterholen, ist nicht mehr leer.',
  tauling: 'Manche Toten haben niemandem mehr etwas vorzuwerfen. Sie bleiben als Licht und geben her, was ihnen an Leben geblieben ist.',
  grenzwache: 'Den alten Grenzwall gibt es nicht mehr, den Befehl schon: Linie halten. Die Linie sind jetzt sie.',
  muehlenbande: 'Nach dem Brand an der Graufurt blieben ihnen nur ihre Messer. Der Große hält fest, die beiden anderen sind schnell.',
  knallfrosch: 'Das Rohr stahl er den Zwergen, das Pulver den Belagerern. Wie beides zusammengehört, hat ihm niemand erklärt.',
  rochenbrut: 'Auf dem Aschenfeld liegen die Drachen des letzten Krieges, wo sie fielen. Zwei davon hat jemand mit Draht wieder zusammengebunden.',
  wueterich: 'Vor dem Kampf trinkt er Bilsensud aus dem Schattenmoor und weiß danach von nichts. Abends zeigt man ihm, was er getan hat.',
  pulverwicht: 'Er hat den Zwergen beim Sprengen zugesehen und das meiste behalten. Das Wichtigste nicht.',
  stammlaeufer: 'Der Stamm ist die Friedenseiche aus dem Moosgrund, mit Eisen beschlagen. Seit sie gefällt wurde, hat sie vierzehn Tore geöffnet.',
  schuetzenbund: 'Drei Schützinnen aus einer Stadt, die es nicht mehr gibt. Man wirbt sie nur gemeinsam an, und über den Preis reden sie nicht.',
  segelwicht: 'Stangen, Sehnen und die Haut eines Ochsen. Der erste Flug endete im Strom, der vierte über dem Lager des Gegners.',
  keilerrotte: 'Die Äcker sind verwildert, und die Rotten haben gelernt, was auf Schlachtfeldern zu finden ist. Sie weichen keinem Menschen mehr aus.',
  zitterlinge: 'Kobolde nisten in Schächten, in die der Blitz gefahren ist. Das Kupfer auf ihrem Rücken haben sie den Zwergen aus den Kesseln geschnitten.',
  kraftkloss: 'Was das Schattenmoor verschluckt, verdaut es langsam: Pferde, Rüstungen, ein halbes Fähnlein. Ab und zu steht es auf und geht weiter.',
  distelritter: 'Er fiel am Tag seines Sieges, und keiner hat es ihm gesagt. Das Pferd weiß es.',
  sichelwerfer: 'Die Runen auf dem Blatt ritzte ein Fremder ein, als Lohn für ein Nachtlager. Seitdem kommt die Axt zurück, auch nachts, auch ungerufen.',
  armbrustwagen: 'Von hundert Wagen, die zur Furt aufbrachen, kam keiner mit heiler Achse an. Geschossen haben sie trotzdem.',
  gewitterrochen: 'Er schläft in den Wolken über der Donnerschlucht. An seinem Atem hören die Zwerge, wann sie die Stollen räumen müssen.',
  splitterjaeger: 'Er jagt seit vierzig Jahren und hat das Wild überlebt. Nun lädt er Nägel und Schrot und wartet am Wechsel auf Soldaten.',
  astriese: 'Ein Oger trägt, was man ihm auflädt, solange man ihn füttert. Die beiden im Korb füttern ihn mit dem, was sie treffen.',
  dornenkoloss: 'Die Schmiede haben ihm die Stacheln nicht angezogen, sondern eingeschlagen. Er soll dabei nicht geschrien haben, nur mitgezählt.',
  aschenschwinge: 'Als über dem Aschenfeld der Berg aufbrach, fiel das Gestein nicht herab. Es flog davon. In seinem Leib glimmt schon die nächste Brut.',
  wegelagerin: 'Er kennt den Preis jedes Hauptmanns an der Furt. Für einfache Soldaten nimmt er nichts. Sie stehen nur im Weg.',
  falterhueterin: 'Ihr Gut liegt am Rand des Schattenmoors, und die Pächter zahlen pünktlich. In drei Kriegen ist sie keinen Tag gealtert.',
  rankenreiterin: 'Goblins zähmen keine Wölfe. Man einigt sich nur darauf, wer zuerst frisst. Das Netz ist für alles, was noch weglaufen könnte.',
  seilwerfer: 'Der Kerker der Hohen Feste steht leer, seit die Mauer brach. Er holt die Gefangenen zurück, einen nach dem anderen.',
  fluchweberin: 'Im Schattenmoor krönte man einst jedes Jahr eine junge Frau und gab sie dem Wasser. Diese kam zurück. Die Krone trägt sie noch.',
  glutfalke: 'Siebenmal hat man ihn begraben. Beim achten Mal warf man die Asche in den Strom, und auch das hat nur gedampft.',
  stelzenkessel: 'Zwerge haben sie gebaut, Goblins haben sie erbeutet. Wozu der dritte Hebel da ist, wussten nur die Zwerge.',
  runenhuene: 'Die Zeichen sind in die Haut gestochen, eins für jeden zerbrochenen Runenstein. Wer daneben kämpft, trägt sie bald auf der Klinge.',
  wanderbusch: 'Gestern stand er noch am anderen Ufer. Die Wache hat es gemeldet, und niemand hat ihr geglaubt.',
  stollenmeister: 'Er höhlte die Eisenklamm aus, bis der Berg nachgab. Der Harnisch hielt, die Mannschaft nicht. Seither gräbt er allein.',
  flussmoench: 'Dreißig Jahre lang schlug er zum Gebet auf denselben Grenzstein. Als der Stein brach, nahm er das als Antwort.',
  jungfuerst: 'Er war ein Kind, als man ihn krönte, und ein alter Mann, als er die Krone zum ersten Mal selbst verteidigen musste. Dazwischen hat er schießen gelernt.',
  hohlstamm: 'Das Bier war am dritten Tag alle. Für das Fass fand sich eine Verwendung.',
  trugbild: 'Ein Runenstein merkt sich, wer vor ihm gestanden hat. Zerschlägt man ihn, lässt er alle zugleich wieder los.',
  bodengrollen: 'Unter der Furt liegt etwas, das schon vor den Steinen da war. Manchmal dreht es sich um.',
  eiswurf: 'Gletschereis von den Frostzinnen, so alt, dass Schwerter darin stecken, die niemand mehr zu schmieden versteht.',
  wurzelfluch: 'Die Goblins waren nicht immer Goblins. Der Fluch, der sie dazu gemacht hat, ist nur halb vergessen.',
  geroellfeld: 'Nach dem ersten Krieg hob man die Gräber flach aus, es waren zu viele. Darum dauert es nicht lange, bis sie oben sind.',
  widerhall: 'In den Gebeinhallen kommt jeder Ruf zurück, und zwar lauter. Die Totengräber haben dort nie gesprochen.',
  wachkiste: 'Nachschub für eingeschlossene Posten, von der Hohen Feste aus geworfen. Verpflegung liegt keine darin.',
  sternenschlund: 'In der Alten Sternwarte zeigt ein Fernrohr auf eine Stelle ohne Sterne. Die Stelle wird größer.',
  raeuberlager: 'Fell, Feuer, Palisade. Es sollte nur für eine Nacht stehen. Dann legte man die ersten Toten daneben.',
  kieselhaufen: 'Zweimal hat man das Tor zugemauert. Am Morgen lagen die Steine jedes Mal draußen.',
  wolfszwinger: 'Bei Tag sitzt ein Mann darin und bittet, dass man nicht aufschließt.',
  maulwurfshuegel: 'Der Stollen stammt aus dem zweiten Krieg, als man die Türme noch von unten angriff. Die Goblins haben ihn nur verlängert.',
  funkenpfahl: 'Die Zwerge treiben ihn in den Boden und merken sich die Stelle. Alle anderen erfahren sie beim Darübergehen.',
  kurbelbogen: 'Vier Mann an der Winde, einer am Abzug. Im dritten Krieg schoss sie quer über den Strom und nagelte einen Grafen an sein eigenes Tor.',
  wachturm: 'Seit es die Furt gibt, stehen an jedem Ufer zwei davon. Zerstört wurden sie oft, aufgegeben nie.',
  geschuetzturm: 'Die Bronze kam aus der Eisenklamm, der Kanonier aus dem Schuldturm. Abgetragen wird die Schuld nach Schüssen.',
  klingenturm: 'Die Werferin hinter den Scharten zeigt niemandem ihr Gesicht. Nach dem Angriff geht sie hinaus und holt ihre Klingen zurück.',
  segensturm: 'Eine Kapelle mit Schießscharten. Die Glocke läutet für die eigenen Toten, manchmal schon vorher.',
};

const n = v => String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
const d = v => String(Math.round(v * 100) / 100).replace('.', ',');
const gross = s => s[0].toUpperCase() + s.slice(1);

// ---- Grammatik: Geschlecht und Zahl der Karten und Einheiten ----
// Geschlecht je Karte; was fehlt, ist männlich. Bei Trupps zählt es nur für „Jeder/Jede/Jedes“, alles Übrige steht dort in der Mehrzahl.
const GENUS = Object.fromEntries(Object.entries({
  f: 'klingentaenzerin bolzenschuetzin wurzelmutter gewitterkarren sternschuetzin weitschuetzin feldheilerin schattenjaegerin falterhueterin fluchweberin stelzenkessel steinschleuder kieselhaufen kurbelbogen nachtfalter schildknappen grenzwache schuetzenbund runenhuene',
  n: 'zuendler erdloch tauling fernschleuder raeuberlager kieselbande kieseltrio sprengkaefer keilerrotte rochenbrut',
}).flatMap(([g, ids]) => ids.split(' ').map(id => [id, g])));
const WORT = {
  m: { er: 'er', ihn: 'ihn', ihm: 'ihm', sein: 'sein', jeder: 'Jeder' },
  f: { er: 'sie', ihn: 'sie', ihm: 'ihr', sein: 'ihr', jeder: 'Jede' },
  n: { er: 'es', ihn: 'es', ihm: 'ihm', sein: 'sein', jeder: 'Jedes' },
  p: { er: 'sie', ihn: 'sie', ihm: 'ihnen', sein: 'ihr' },
};
const ART = { m: { der: 'der', einer: 'einer', ein: 'ein' }, f: { der: 'die', einer: 'eine', ein: 'eine' }, n: { der: 'das', einer: 'eines', ein: 'ein' } };
// Zeitwörter: wie sich eine Figur fortbewegt (sonst: läuft, Flieger: fliegt) und wie sie aus der Ferne angreift (sonst: schießt)
const GANG = Object.fromEntries(Object.entries({ 'reitet reiten': 'hornbulle distelritter torknacker rankenreiterin', 'rollt rollen': 'gewitterkarren armbrustwagen', 'schwebt schweben': 'flugsamen donnerkaefer nebelschleicher' })
  .flatMap(([w, ids]) => ids.split(' ').map(id => [id, w.split(' ')])));
const WURF = Object.fromEntries(Object.entries({ 'wirft| Speere': 'dornwerfer segelwicht', 'wirft| Bomben': 'zuendler pulverwicht', 'wirft| Pech': 'kesselturm', 'speit| Feuer': 'sturmkraehen kraehenschwarm nebelrochen rochenbrut aschenschwinge', 'schleudert| Feuer': 'funkenweberin wurzelmutter', 'schleudert| Glut': 'glutofen', 'schleudert| Eis': 'frostschamane', 'schleudert| Blitze': 'blitzfaenger zitterlinge', 'bläst| Pfeile': 'blasrohrwicht' })
  .flatMap(([w, ids]) => ids.split(' ').map(id => [id, w.split('|')])));
const NAME = UNIT_NAMES;
const art = unit => ART[NAME[unit][2]];
const some = (unit, k) => `${k === 1 ? art(unit).ein : k} ${NAME[unit][k > 1 ? 1 : 0]}`; // „ein Skelett“, „2 Flussräuber“, „eine Grenzwache“
const F = v => (v === 1 ? '1 Feld' : `${d(v)} Feldern`); // „im Umkreis von 1 Feld“
const FA = v => (v === 1 ? '1 Feld' : `${d(v)} Felder`); // „1 Feld zurück“
const TEIL = f => (Math.abs(f - 0.2) < 0.005 ? 'ein Fünftel' : Math.abs(f - 0.25) < 0.005 ? 'ein Viertel' : Math.abs(f - 0.5) < 0.005 ? 'die Hälfte' : `${Math.round(f * 100)} %`);
const ALLE = v => (v === 1 ? 'jede Sekunde' : `alle ${d(v)} s`);
const FACH = { 2: 'doppelt', 3: 'dreifach' };
const TEMPO = v => (v <= 1.0 ? 'langsam' : v <= 1.4 ? 'mittelschnell' : v <= 2.0 ? 'schnell' : 'sehr schnell'); // 0,9 · 1,2 · 1,8 · 2,4 Felder je Sekunde

// Was die Karte auf Stufe lvl genau tut – als Liste kurzer Sätze.
export function explain(id, lvl = 11) {   // ohne Angabe die Turnierstufe (sim.STD_LEVEL)
  const c = CARDS[id], out = [];
  if (c.type === 'tower') {
    const u = UNITS[c.unit], m = towerMult(lvl), md = towerDmg(lvl);
    out.push('Die Turmkarte bestimmt die Art deiner beiden Außentürme. Ihre Stufe gilt für beide; der Bergfried in der Mitte steigt stattdessen mit deinen Karten – sobald genug von ihnen eine Stufe erreicht haben.');
    out.push(`Jeder Außenturm hat ${n(u.hp * m)} Leben und schießt ${ALLE(u.atk)} für ${n(u.dmg * md)} Schaden auf das nächste Ziel im Umkreis von ${d(u.range)} Feldern – am Boden und in der Luft.`);
    out.push('Er reicht bis auf die Brücke: Wer ein Stück über ihre Mitte hinaus ist, steht unter Beschuss.');
    if (u.ammo) out.push(`Er hält ${u.ammo.max} Klingen vorrätig und wirft sie in diesem Takt. Ohne Ziel kommt ${ALLE(u.ammo.reload)} eine Klinge nach; ist der Vorrat im Gefecht leer, wirft er nur noch ${ALLE(u.ammo.reload + u.atk)}.`);
    if (u.bless) out.push(`Segen: Etwa alle ${u.bless.every} Sekunden (im Gefecht und nach dem Verlust eines Turms langsamer, bis zu 38 s) steigt deine zäheste Truppe auf dem Feld um eine Stufe – 10 % mehr Leben und Schaden. Jede Truppe nur einmal; wer weniger als ein Drittel Leben hat, wird übergangen. Sind beide Außentürme gefallen, endet der Segen.`);
    if (id === 'geschuetzturm') out.push('Ein einzelner Schuss tötet schwache Schützen sofort, aber zwischen zwei Schüssen kommen Schwärme weit voran.');
    out.push('Mit jeder Stufe wachsen Leben und Schaden um 8 bis 10 %.');
    return out;
  }
  const m = cardMult(lvl);
  if (c.type === 'spell') {
    const tf = c.towerF ?? TOWER_SPELL_FACTOR;
    if (c.mirror) {
      out.push('Zauber ohne eigene Wirkung: Er spielt die Karte, die du zuletzt gespielt hast, noch einmal – für eine Kraft mehr, als sie kostet.');
      out.push(`Die wiederholte Karte erscheint auf Stufe ${lvl + 1}: immer eine Stufe über dem Widerhall selbst – gleich, welche Stufe sie in deinem Deck hat. Wer den Widerhall aufwertet, macht also jede wiederholte Karte stärker.`);
      out.push('Aufgestellt wird nach den Regeln der wiederholten Karte: Truppen auf deiner Seite, Zauber überall.');
      out.push('Solange du in diesem Kampf noch nichts gespielt hast, lässt er sich nicht ausspielen. Helden wiederholt er nicht – dann gilt die Karte davor.');
      return out;
    }
    out.push(`Zauber für ${c.cost} Kraft. Er lässt sich ${c.ownSide ? 'nur auf deiner eigenen Seite' : 'überall auf dem Feld'} einsetzen und ${c.fly ? `fliegt von deinem Bergfried zum Ziel, ${d(c.fly)} Felder je Sekunde` : `wirkt ${d(c.delay)} s nach dem Ausspielen`}.`);
    if (c.roll) out.push(`${c.rollSpawn ? 'Das Fass' : 'Die Walze'} rollt vom gewählten Punkt ${d(c.roll.len)} Felder geradeaus in Richtung Gegner. Auf der ${d(c.roll.w)} Felder breiten Bahn trifft ${c.rollSpawn ? 'es' : 'sie'} jede Bodentruppe und jedes Gebäude einmal für ${n(c.dmg * m)} Schaden (Türme: ${n(c.dmg * m * tf)}). Flieger bleiben unberührt.`);
    else if (c.strikes) out.push(`${c.strikes} Blitze treffen im Umkreis von ${d(c.radius)} Feldern die ${c.strikes} Gegner mit dem meisten Leben, je ${n(c.dmg * m)} Schaden (Türme: ${n(c.dmg * m * tf)}). Kleinere Gegner daneben bleiben verschont.`);
    else if (c.waves) out.push(`${c.waves.n} Salven im Abstand von ${d(c.waves.every)} s, jede mit ${n(c.dmg * m)} Schaden an allem im Umkreis von ${d(c.radius)} Feldern – Boden und Luft, zusammen ${n(c.dmg * m * c.waves.n)}. Türme nehmen je Salve nur ${n(c.dmg * m * tf)}.`);
    else if (c.dmg) out.push(`${n(c.dmg * m)} Schaden an allem im Umkreis von ${d(c.radius)} Feldern – Boden und Luft. Türme nehmen nur einen Teil (${n(c.dmg * m * tf)}).`);
    if (c.vines) out.push(`Die Wurzeln packen im Umkreis von ${d(c.radius)} Feldern die ${c.vines.n} Gegner mit dem meisten Leben – Truppen, Gebäude, auch Türme. ${d(c.vines.dur)} s lang können sie weder laufen noch angreifen; Flieger werden für diese Zeit auf den Boden gezogen, wo auch deine Nahkämpfer sie erreichen. Dabei treffen ${c.vines.hits} Schübe mit je ${n(c.vines.dmg * m)} Schaden (Türme: ${n(c.vines.dmg * m * tf)}). Alles andere im Kreis bleibt verschont.`);
    if (c.rollSpawn) out.push(`Am Ende der Bahn bricht ${some(c.rollSpawn.unit, c.rollSpawn.count)} heraus (${n(UNITS[c.rollSpawn.unit].hp * m)} Leben, ${n(UNITS[c.rollSpawn.unit].dmg * m)} Schaden) und kämpft für dich weiter.`);
    if (c.slow && c.dmg) out.push(`Getroffene Truppen laufen und schlagen danach ${d(c.slow)} s lang 30 % langsamer.`);
    if (c.clone) out.push(`Jede deiner Truppen im Umkreis von ${d(c.radius)} Feldern bekommt ein Abbild: gleicher Schaden, gleiche Fähigkeiten, aber nur ein einziger Lebenspunkt und kein Schild – der erste Treffer löscht es aus. Helden und Gebäude werden nicht verdoppelt.`);
    if (c.amp) out.push(`${c.dur} s lang nehmen gegnerische Truppen und Gebäude im Umkreis von ${d(c.radius)} Feldern ${Math.round((c.amp - 1) * 100)} % mehr Schaden – aus jeder Quelle.`);
    if (c.curse) out.push(`Fällt eine gegnerische Truppe, während sie im Kreis steht, erhebt sich an ihrer Stelle ${some(c.curse, 1)} (${n(UNITS[c.curse].hp * m)} Leben, ${n(UNITS[c.curse].dmg * m)} Schaden), ${art(c.curse).der} für dich kämpft.`);
    if (c.summonOver) { const so = c.summonOver, su = UNITS[so.unit]; out.push(`Im Umkreis von ${d(c.radius)} Feldern graben sich nacheinander ${so.count} ${NAME[so.unit][1]} aus dem Boden (je ${n(su.hp * m)} Leben, ${n(su.dmg * m)} Schaden): ${art(so.unit).der} erste nach ${d(so.first)} s, danach ${ALLE(so.every)} ${art(so.unit).einer}. Der Kreis darf überall liegen – auch rund um einen gegnerischen Turm.`); }
    if (c.pulses) { const q = c.pulses; out.push(`${q.n} Stöße im Abstand von ${d(q.every)} s treffen alles im Umkreis von ${d(c.radius)} Feldern, am Boden und in der Luft. Steht nur ein Gegner im Kreis, trifft jeder Stoß mit ${n(q.dmg[0] * m)} Schaden; bei zwei bis vier Gegnern mit ${n(q.dmg[1] * m)}, ab fünf nur noch mit ${n(q.dmg[2] * m)}. Türme nehmen davon nur ${TEIL(tf)}.`); }
    if (c.knock) out.push(c.knockAll ? `Alle getroffenen Truppen werden ${FA(c.knock)} zurückgestoßen – auch die schwersten; ihr Anlauf oder Angriff beginnt neu.` : `Leichte Truppen werden ${FA(c.knock)} ${c.knockOut ? 'von der Mitte weg' : 'zurück'}gestoßen; ihr Anlauf oder Angriff beginnt neu. Schwere bleiben stehen.`);
    if (c.stun) out.push(`Getroffene Truppen und Gebäude sind ${d(c.stun)} s betäubt: Angriffe brechen ab, Anläufe und Ladungen beginnen von vorn. Türme lassen sich so nicht betäuben.`);
    if (c.freeze) out.push(`Alles im Kreis – Truppen, Gebäude und auch Türme – ist ${d(c.freeze)} s lang eingefroren und tut nichts. Der Frost erreicht auch, was vergraben liegt.`);
    if (c.root) out.push(`Bodentruppen im Kreis sind ${d(c.root)} s festgehalten: Sie kommen nicht vom Fleck, schlagen aber weiter zu, wenn etwas in Reichweite ist. Flieger entkommen.`);
    if (c.heal) out.push(`${d(c.dur)} s lang heilt der Kreis ${ALLE(c.tick)} jede deiner Truppen im Umkreis von ${d(c.radius)} Feldern um ${n(c.heal * m)} – zusammen bis zu ${n(c.heal * m * c.dur / c.tick)}. Gebäude und Türme heilt er nicht.`);
    if (c.dot && c.ground) out.push(`${c.dur} s lang bebt der Boden im Umkreis von ${d(c.radius)} Feldern: jede Sekunde ${n(c.dot * m)} Schaden an Bodentruppen, ${n(c.dot * m * c.buildF)} an Gebäuden und ${n(c.dot * m * c.towerF)} an Türmen. Bodentruppen im Kreis laufen dabei ${Math.round((1 - (c.snare || 1)) * 100)} % langsamer; Flieger bleiben unberührt. Das Beben erreicht auch, was vergraben liegt.`);
    else if (c.dot) out.push(`${d(c.dur)} s lang ${ALLE(c.tick)} ${n(c.dot * m)} Schaden an allem im Umkreis von ${d(c.radius)} Feldern, zusammen bis zu ${n(c.dot * m * Math.floor(c.dur / c.tick + 1e-6))}; Türme nehmen davon nur ${TEIL(tf)}. Wer den Kreis verlässt, nimmt keinen weiteren Schaden.${c.snare ? ` Truppen im Kreis laufen ${Math.round((1 - c.snare) * 100)} % langsamer.` : ''}`);
    if (c.pull) out.push('Solange der Sturm tobt, zieht er alle gegnerischen Truppen im Kreis zur Mitte – leichte schnell, schwere langsam. So holst du Angreifer vom Turm weg oder schiebst sie für einen Flächentreffer zusammen.');
    if (c.haste) out.push(`Der Kreis bleibt ${d(c.haste)} s liegen. Alles Eigene darin ist 30 % schneller: Truppen laufen und schlagen schneller, Gebäude und Türme schießen und rufen schneller. Wer hinausläuft, behält den Antrieb noch ${d(c.linger ?? c.haste)} s.`);
    if (c.summon && c.ownSide) out.push(`Danach steigt am Zielpunkt ${some(c.summon.unit, c.summon.count)} heraus (${n(UNITS[c.summon.unit].hp * m)} Leben${UNITS[c.summon.unit].shield ? `, Schild ${n(UNITS[c.summon.unit].shield * m)}` : ''}, ${n(UNITS[c.summon.unit].dmg * m)} Schaden) und kämpft für dich weiter.`);
    else if (c.summon) out.push(`Am Zielpunkt landen ${c.summon.count} ${NAME[c.summon.unit][1]} (je ${n(UNITS[c.summon.unit].hp * m)} Leben, ${n(UNITS[c.summon.unit].dmg * m)} Schaden) – auch auf der gegnerischen Seite, direkt am Turm.${c.summon.wait ? ` Nach der Landung brauchen sie ${d(c.summon.wait)} s, bis sie losschlagen.` : ''}`);
    out.push('Mit jeder Kartenstufe wächst die Wirkung um 10 %.');
    return out;
  }
  // Truppen und Gebäude. w sind die Fürwörter der Karte, v(einer, viele) wählt die Form des Zeitworts: „er läuft“, „sie laufen“
  const u = UNITS[c.unit], many = c.mix ? c.mix[0][1] > 1 : c.count > 1, build = c.type === 'building', gen = GENUS[id] || 'm';
  const { er, ihn, ihm, sein } = WORT[many ? 'p' : gen], Er = gross(er), jeder = WORT[gen].jeder, v = (einer, viele) => (many ? viele : einer), je = many ? 'je ' : '';
  // Aufstellen
  const bounty = x => (x.bounty || 0) + (x.deathSpawn && UNITS[x.deathSpawn.unit].bounty ? x.deathSpawn.count * bounty(UNITS[x.deathSpawn.unit]) : 0);
  if (build) out.push(`Gebäude für ${c.cost} Kraft, ${c.anywhere ? 'aufstellbar an jeder Stelle des Felds, auch direkt neben einem gegnerischen Turm' : 'aufstellbar auf deiner Seite'}. ${u.life ? `${Er} verliert von selbst Leben und fällt nach ${u.life} s zusammen. ` : ''}Gegner, die nur Gebäude angreifen, laufen zuerst zu ${ihm}.`);
  else if (c.mix) out.push(`Gemischter Trupp für ${c.cost} Kraft: ${some(c.mix[0][0], c.mix[0][1])} vorn, dahinter ${some(c.mix[1][0], c.mix[1][1])}. Aufstellbar auf deiner Seite (und hinter einem gefallenen Außenturm des Gegners); nach einer Sekunde kämpfen sie.`);
  else out.push(`${many ? `${c.count} Einheiten` : 'Eine Einheit'} für ${c.cost} Kraft, ${c.anywhere ? 'aufstellbar an jeder Stelle des Felds – auch direkt am gegnerischen Turm' : 'aufstellbar auf deiner Seite (und hinter einem gefallenen Außenturm des Gegners)'}.${u.tunnel ? '' : ` Nach dem Aufstellen dauert es ${u.deploy && u.deploy !== 1 ? `${d(u.deploy)} s` : 'eine Sekunde'}, bis ${er} ${v('kämpft', 'kämpfen')}.`}`);
  if (u.tunnel) out.push(`${Er} ${v('gräbt', 'graben')} sich von deinem Bergfried aus heran: Je weiter weg das Ziel liegt, desto länger dauert es.`);
  if (c.spread) out.push(`Sie stellen sich in einer Reihe über ${c.spread} Felder Breite auf – so stehen an beiden Brücken zugleich Wachen.`);
  if (c.mix) { // die Schützen der zweiten Reihe gleich hier, alles Weitere gilt für die Vorderen
    const [bu, bk] = c.mix[1], b = UNITS[bu];
    out.push(`Hinten: ${bk} ${NAME[bu][1]} mit je ${n(b.hp * m)} Leben, die ${ALLE(b.atk)} aus ${d(b.range)} Feldern für ${n(b.dmg * m)} Schaden werfen${b.hitsAir ? ' – auf Boden und Luft' : ''}.`);
    out.push(`Vorn: ${some(c.mix[0][0], c.mix[0][1])} mit ${je}${n(u.hp * m)} Leben, ${TEMPO(u.speed)} – für ${ihn} gilt alles Weitere.`);
  } else out.push(`${many ? jeder : Er} hat ${n(u.hp * m)} Leben${u.speed ? ` und ist ${TEMPO(u.speed)}` : ''}.${u.air ? ` ${Er} ${v('fliegt', 'fliegen')}, ${v('überquert', 'überqueren')} den Fluss an jeder Stelle und ${v('ist', 'sind')} für Nahkämpfer am Boden unerreichbar.` : ''}`);
  if (u.ford) out.push(`${Er} ${v('setzt', 'setzen')} über den Fluss, wo ${er} gerade ${v('steht', 'stehen')}, und ${v('braucht', 'brauchen')} keine Brücke.`);
  if (u.burrow) out.push(`Vergraben: Solange kein Gegner in Reichweite ist, liegt ${er} unter der Erde. Dann kann ${ihn} niemand angreifen, und nur Frostnacht und Erdbeben erreichen ${ihn}. Kommt ein Ziel in Reichweite, fährt ${er} in gut einer halben Sekunde aus und bleibt verwundbar, bis eine Sekunde lang kein Ziel mehr da war.`);
  if (u.shield) out.push(`${many ? 'Je ein' : 'Ein'} Schild mit ${n(u.shield * m)} Punkten: Solange er hält, kommt kein Schaden durch. Auch der Treffer, der ihn bricht, verpufft ganz – ein Feuerball zerstört also nur den Schild.`);
  // Ziele und Angriff
  if (!u.dmg) out.push(`${Er} ${v('greift', 'greifen')} nicht selbst an.`);
  else {
    const geht = v(...(GANG[id] || (u.air ? ['fliegt', 'fliegen'] : ['läuft', 'laufen'])));
    const where = u.targets === 'buildings' ? `${Er} ${geht} geradewegs zum nächsten Gebäude oder Turm. Truppen ${v('beachtet', 'beachten')} ${er} nicht${u.air ? '.' : `: Aufhalten ${v('lässt', 'lassen')} ${er} sich, ablenken nicht.`}`
      : `${Er} ${v('greift', 'greifen')} das nächste Ziel im Umkreis von ${d(build ? u.range : u.sight || 5.5)} Feldern an${build ? '' : `; ist keins da, ${geht} ${er} zum nächsten Gebäude oder Turm`}.`;
    out.push(`${where} ${u.hitsAir ? `${Er} ${v('trifft', 'treffen')} Boden und Luft.` : u.targets === 'buildings' ? '' : `An Flieger ${v('kommt', 'kommen')} ${er} nicht heran.`}`.trim());
    if (u.ramp && u.rampMelee) out.push(`Je länger ${er} dasselbe Ziel bearbeitet, desto härter: ${ALLE(u.atk)} ${n(u.dmg * m)} Schaden, nach ${u.ramp[0][0]} s am selben Ziel ${n(u.dmg * m * u.ramp[0][1])} und nach ${u.ramp[1][0]} s ${n(u.dmg * m * u.ramp[1][1])}. Wechselt das Ziel oder wird ${er} betäubt, beginnt ${er} wieder von vorn.`);
    else if (u.ramp) out.push(`Feuerstrahl aus ${d(u.range)} Feldern: ${ALLE(u.atk)} ${n(u.dmg * m)} Schaden, nach ${u.ramp[0][0]} s am selben Ziel ${n(u.dmg * m * u.ramp[0][1])} und nach ${u.ramp[1][0]} s ${n(u.dmg * m * u.ramp[1][1])}. Wechselt das Ziel oder wird ${er} betäubt, beginnt der Strahl wieder von vorn.`);
    else if (u.kamikaze && u.chain) out.push(`Am Ziel ${v('zerbirst', 'zerbersten')} ${er} in einem Blitz: ${n(u.dmg * m)} Schaden am ersten Gegner, dann fährt der Blitz auf den jeweils nächsten im Umkreis von ${d(u.chain.r)} Feldern weiter – bis zu ${u.chain.n} Ziele, am Boden und in der Luft. Danach ${v('ist', 'sind')} ${er} weg.`);
    else if (u.kamikaze === 'drop') out.push(`Am Ziel ${v('zerbirst', 'zerbersten')} ${er} und ${v('lässt', 'lassen')} ${sein}e Fracht fallen – mit derselben Wirkung wie nach einem Abschuss.`);
    else if (u.kamikaze && !u.splash) out.push(`Am Ziel ${v('trifft', 'treffen')} ${er} ein einziges Mal für ${n(u.dmg * m)} Schaden – danach ${v('ist', 'sind')} ${er} weg.`);
    else if (u.kamikaze) out.push(`Am Ziel ${v('zerplatzt', 'zerplatzen')} ${er}: ${je}${n(u.dmg * m)} Schaden an allem im Umkreis von ${d(u.splash)} Feldern${u.hitsAir ? ', auch an Fliegern' : ''}. Danach ${v('ist', 'sind')} ${er} weg.`);
    else if (u.chain) out.push(`${gross(ALLE(u.atk))} ein Blitz aus ${d(u.range)} Feldern: ${n(u.dmg * m)} Schaden am Ziel, dann springt er auf bis zu ${u.chain.n - 1} weitere Gegner im Umkreis von ${d(u.chain.r)} Feldern über – jeder nimmt den vollen Schaden.`);
    else if (u.scatter) out.push(`${gross(ALLE(u.atk))} ${v('feuert', 'feuern')} ${er} ${u.scatter.n} Kugeln im Fächer, jede mit ${n(u.dmg * m)} Schaden. Jede Kugel trifft den vordersten Gegner in ihrer Bahn: Aus nächster Nähe treffen alle ${u.scatter.n} dasselbe Ziel (${n(u.dmg * m * u.scatter.n)}), auf volle Reichweite von ${d(u.range)} Feldern meist nur zwei.`);
    else if (u.burst) out.push(`${gross(ALLE(u.atk))} ${v('feuert', 'feuern')} ${er} aus ${d(u.range)} Feldern eine Rakete. Am Ziel zerspringt sie in ${u.burst.n} Splitter, die als Fächer ${d(u.burst.len)} Felder in Schussrichtung weiterfliegen und durch alles hindurchgehen. Jeder Splitter trifft für sich mit ${n(u.dmg * m)} Schaden: Was direkt am Einschlag steht, bekommt alle ${u.burst.n} ab (${n(u.dmg * m * u.burst.n)}), was weiter hinten steht, nur einzelne.`);
    else if (u.line) out.push(`${gross(ALLE(u.atk))} ein Geschoss auf Ziele in bis zu ${d(u.range)} Feldern Entfernung: Es legt ${d(u.line.len)} Felder geradeaus zurück und trifft auf seiner ${d(u.line.w)} Felder breiten Bahn jeden Gegner einmal für ${n(u.dmg * m)} Schaden${u.hitsAir ? '' : ' (keine Flieger)'}.`);
    else if (u.spin) out.push(`${gross(ALLE(u.atk))} ein Rundumschlag: ${n(u.dmg * m)} Schaden an allem am Boden im Umkreis von ${d(u.spin + u.r)} Feldern.`);
    else out.push(`${many ? jeder : Er} ${u.range >= 2 ? `${(WURF[id] || ['schießt'])[0]} ${ALLE(u.atk)} aus ${d(u.range)} Feldern${(WURF[id] || [])[1] || ''}` : id === 'donnerkaefer' ? `wirft ${ALLE(u.atk)} eine Bombe` : `schlägt ${ALLE(u.atk)} zu`} – ${n(u.dmg * m)} Schaden${u.splash ? ` an allem im Umkreis von ${F(u.splash)} um das Ziel` : ''}${u.multi ? `, auf ${u.multi} verschiedene Ziele zugleich` : ''}.`);
    if (u.line && u.line.back) out.push('Am Ende der Bahn kehrt das Geschoss um und trifft auf dem Rückweg alle noch einmal – in Summe also doppelter Schaden.');
    if (u.recoil) out.push(`Jeder Schuss wirft ${ihn} ${FA(u.recoil)} nach hinten – weg von dem, was auf ${ihn} zuläuft.`);
    if (u.stunArea) out.push(`Alles im Umkreis erstarrt ${d(u.stunArea)} s lang zu Eis – Truppen, Gebäude und auch Türme.`);
    if (u.healBurst) out.push(`Dabei ${v('heilt', 'heilen')} ${er} alle deine Truppen im Umkreis von ${d(u.healBurst.r)} Feldern um ${n(u.healBurst.amt * m)} – in ${u.healBurst.pulses} raschen Schüben.`);
    if (u.melee) out.push(`Kommt ${ihm} ein Bodenziel näher als ${d(u.melee.range)} Felder, ${v('sticht', 'stechen')} ${er} zu, statt zu schießen: ${n(u.melee.dmg * m)} Schaden je Stich.`);
    if (u.snipe) out.push(`Runenform: Die ersten ${u.snipe.n} Schüsse sind Scharfschüsse mit ${n(u.snipe.dmg * m)} Schaden. Sie treffen das nächste Ziel in der ${d(u.snipe.w)} Felder breiten Bahn davor oder dahinter – gleich wie weit entfernt.`);
    if (u.combo) out.push(`Jeder ${u.combo.every}. Schlag trifft ${FACH[u.combo.f] || `${d(u.combo.f)}-fach`} (${n(u.dmg * m * u.combo.f)}) und stößt ${u.combo.all ? 'jede Truppe, auch die schwerste,' : 'leichte Truppen'} ${FA(u.combo.knock)} zurück.`);
    if (u.frenzy && u.frenzy.stages) out.push(`Solange ${er} steht und schießt, wird ${er} schneller: Nach je ${u.frenzy.per} Schüssen sinkt der Abstand von ${d(u.frenzy.stages[0])} s auf ${u.frenzy.stages.slice(1).map(d).join(' s, dann auf ')} s. Läuft ${er} länger als ${d(u.frenzy.keep)} s, verliert ${er} das Ziel, wird betäubt oder weggestoßen, beginnt ${er} wieder langsam.`);
    else if (u.frenzy && u.frenzy.reset) out.push(`Solange ${er} steht und schießt, wird ${er} mit jedem Schuss schneller: Der Abstand sinkt von ${d(u.atk * u.frenzy.f)} s Schritt für Schritt auf ${d(u.atk * Math.pow(u.frenzy.f, u.frenzy.max))} s nach ${u.frenzy.max} Schüssen. Muss ${er} laufen oder verliert ${er} das Ziel, beginnt ${er} wieder langsam.`);
    if (u.curse) out.push(`Fluch: Wen ${sein} Geschoss trifft, der ist ${d(u.curse.dur)} s lang verflucht. Stirbt er in dieser Zeit, gleich wodurch, erhebt sich an seiner Stelle ${some(u.curse.unit, 1)} (${n(UNITS[u.curse.unit].hp * m)} Leben, ${n(UNITS[u.curse.unit].dmg * m)} Schaden), ${art(u.curse.unit).der} für dich auf Gebäude losgeht.`);
    if (u.hook) out.push(`Haken: Steht ${sein} Ziel ${d(u.hook.min)} bis ${d(u.hook.max)} Felder entfernt am Boden, ${v('holt', 'holen')} ${er} ${d(u.hook.wind)} s aus und ${v('wirft', 'werfen')}. Truppen zieht der Haken heran und betäubt sie kurz; an Gebäude und Türme ${v('zieht', 'ziehen')} ${er} sich selbst – auch quer über den Fluss.`);
    if (u.minRange) out.push(`Was näher als ${d(u.minRange)} Felder steht, ${v('trifft', 'treffen')} ${er} nicht. Am Flussufer aufgestellt reicht ${er} bis zum gegnerischen Außenturm.`);
    if (build && u.range >= 9 && !u.minRange) out.push(`Am Flussufer aufgestellt reicht ${er} bis zum gegnerischen Außenturm – und der Turm kann nicht zurückschießen.`);
    if (u.load) out.push(`Vor dem ersten Schuss lädt ${er} ${d(u.load)} s.${u.resetOnStun ? ` Jede Betäubung setzt die Ladung zurück – ein Blitzschlag im richtigen Moment kostet ${ihn} den ganzen Schuss.` : ''}`);
    if (u.towerDmg) out.push(`An Türmen ${v('richtet', 'richten')} ${er} nur ${TEIL(u.towerDmg)} an (${n(u.dmg * m * u.towerDmg)} je Schlag).`);
    if (u.knock) out.push(`Leichte Truppen werden ${FA(u.knock)} zurückgestoßen; ihr Anlauf oder Angriff beginnt neu.`);
    if (u.slow) out.push(`Getroffene laufen und schlagen ${d(u.slow)} s lang 30 % langsamer.`);
    if (u.stunHit) out.push(`Jeder Treffer betäubt ${d(u.stunHit)} s: Angriffe brechen ab, Anläufe und Ladungen beginnen von vorn (Türme ausgenommen).`);
    if (u.charge) out.push(`Ansturm: Nach ${F(u.charge.after)} Anlauf ohne Unterbrechung ${v('verdoppelt', 'verdoppeln')} ${er} ${sein} Tempo, und der erste Stoß trifft mit ${n(u.dmg * m * u.charge.dmg)} Schaden. Betäuben oder Festhalten bricht den Anlauf ab.`);
    if (u.leap) out.push(`Sprung: Steht ein Bodenziel ${d(u.leap.min)} bis ${d(u.leap.max)} Felder entfernt, ${v('springt', 'springen')} ${er} es an und ${v('trifft', 'treffen')} mit doppelter Wucht (${n(u.dmg * m * u.leap.dmg)}).${u.dashGuard ? ` Im Sprung ${v('ist', 'sind')} ${er} unverwundbar und ${v('lässt', 'lassen')} sich nicht betäuben.` : ''}`);
    if (u.healHit) out.push(`Bei jedem Schlag ${v('heilt', 'heilen')} ${er} alle deine Truppen im Umkreis von ${d(u.healHit.r)} Feldern um ${n(u.healHit.amt * m)}, verteilt auf ${u.healHit.pulses} rasche Schübe – nur sich selbst und andere Kriegspriesterinnen nicht.${u.deployHeal ? ` Schon bei der Ankunft ${v('heilt', 'heilen')} ${er} alles Eigene im Umkreis von ${d(u.deployHeal.r)} Feldern um ${n(u.deployHeal.amt * m)}.` : ''}`);
    if (u.stealth) out.push(`Unsichtbar: ${v('Hat', 'Haben')} ${er} ${d(u.stealth)} s lang nicht zugeschlagen, bemerken Truppen, Gebäude und Türme ${ihn} nicht. Zauber treffen ${ihn} trotzdem.`);
  }
  if (u.second) { const q = u.second; out.push(`Unabhängig davon ${v('greift', 'greifen')} ${q.count > 1 ? `${sein}e Besatzung` : er} ${ALLE(q.atk)} Ziele im Umkreis von ${d(q.range)} Feldern an${q.minRange ? ` (aber nichts, was näher als ${d(q.minRange)} Felder steht)` : ''}: ${q.count > 1 ? `${q.count} Geschosse mit je ` : ''}${n(q.dmg * m)} Schaden${q.splash ? ` an allem im Umkreis von ${d(q.splash)} Feldern um das Ziel` : ''}${q.hitsAir ? ', auch auf Flieger' : ''}.${q.root ? ` Getroffene Truppen sind ${d(q.root)} s festgehalten.` : ''}${q.snare ? ` Getroffene Truppen laufen ${d(q.snare.dur)} s lang ${Math.round((1 - q.snare.f) * 100)} % langsamer.` : ''}${q.units ? ' Gebäude und Türme lässt dieser Angriff aus.' : ''}`); }
  if (u.reflect) out.push(`Rückschlag: Jeder Angreifer, der ${ihn} aus höchstens ${d(u.reflect.r)} Feldern Abstand trifft, bekommt ${n(u.reflect.dmg * m)} Schaden zurück (Türme ${n(u.reflect.dmg * m * u.reflect.towerF)}) und ist ${d(u.reflect.stun)} s betäubt. Schützen mit größerem Abstand bleiben verschont – Zauber ebenso.`);
  if (u.enchant) out.push(`Runenzeichen: ${Er} ${v('zeichnet', 'zeichnen')} die ${u.enchant.count} nächsten deiner Truppen im Umkreis von ${d(u.enchant.r)} Feldern. Jeder ${u.enchant.every}. Treffer einer gezeichneten Truppe richtet ${n(u.enchant.bonus * m)} Zusatzschaden an. ${v('Fällt', 'Fallen')} ${er}, erlöschen die Zeichen ${d(u.enchant.linger || 0)} s später. Selbstzünder ${v('zeichnet', 'zeichnen')} ${er} nicht.`);
  if (u.morph) { const t = UNITS[u.morph.unit]; out.push(t.building
    ? `Bei halbem Leben bricht die Achse: ${Er} bleibt als Gebäude stehen, schießt weiter wie zuvor, zieht Gebäude-Angreifer auf sich und zerfällt nach ${t.life} s. Auf einer Brücke bleibt ${er} nie stehen.`
    : `Bei halbem Leben zündet ${er} die Lunte: ${Er} wird sehr schnell, läuft nur noch zu Gebäuden und geht dort mit ${n(t.dmg * m)} Schaden im Umkreis von ${d(t.splash)} Feldern hoch – spätestens nach ${t.life} s, und auch dann, wenn ${er} vorher fällt.`); }
  if (u.deployDmg) { const q = u.deployDmg; out.push(`${build ? 'Beim Ausbrechen' : 'Landung: Beim Aufsetzen'} ${n(q.dmg * m)} Schaden an allem ${q.air ? '' : 'am Boden '}im Umkreis von ${F(q.r)}${q.tower ? ` (Türme: ${n(q.dmg * m * q.tower)})` : ''}${q.stun ? `, dazu ${d(q.stun)} s Betäubung (nicht für Türme)` : ''}${q.slow ? `, dazu ${d(q.slow)} s lang 30 % langsamer` : ''}${q.knock ? `; leichte Truppen werden ${FA(q.knock)} weggestoßen` : ''}.`); }
  if (u.spawn) out.push(`${gross(ALLE(u.spawn.every))} ${u.spawn.count > 1 ? `kommen ${u.spawn.count} ${NAME[u.spawn.unit][1]}` : `kommt ${some(u.spawn.unit, 1)}`} hervor (${u.spawn.count > 1 ? 'je ' : ''}${n(UNITS[u.spawn.unit].hp * m)} Leben, ${n(UNITS[u.spawn.unit].dmg * m)} Schaden) – zum ersten Mal ${d(u.spawn.first)} s nach dem Aufstellen.${u.spawn.near ? ` Ist kein Gegner im Umkreis von ${d(u.spawn.near)} Feldern, kommt niemand.` : ''}`);
  if (u.kraft) out.push(`${gross(ALLE(u.kraft.every))} liefert ${er} eine Kraft – über ${sein}e ganze Lebensdauer ${Math.floor(u.life / u.kraft.every)}${u.kraft.death ? `, dazu ${u.kraft.death === 1 ? 'eine' : u.kraft.death} beim Zusammenbruch` : ''}. Das lohnt sich erst, wenn ${er} lange genug steht.`);
  if (u.deathDmg) out.push(`Beim Tod: ${n(u.deathDmg.dmg * m)} Schaden im Umkreis von ${d(u.deathDmg.r)} Feldern${u.deathDmg.delay ? ` – nach ${u.deathDmg.delay} s Lunte, in denen Gegner noch weglaufen können; trifft auch Flieger` : ' am Boden und in der Luft'}${u.deathDmg.knock ? `, leichte Truppen fliegen ${FA(u.deathDmg.knock)} weit weg` : ''}${u.deathDmg.slow ? `, dazu ${d(u.deathDmg.slow)} s lang 30 % langsamer` : ''}.`);
  if (u.deathSpawn) { const k = u.deathSpawn, t = UNITS[k.unit];
    if (t.hatch) out.push(`Beim Tod bleibt ein Ei mit ${n(t.hp * m)} Leben zurück. Bleibt es ${d(t.hatch.after)} s heil, schlüpft daraus wieder ${some(t.hatch.unit, 1)} mit vollem Leben${t.hatch.once ? ' – ein einziges Mal: Danach verbrennt beim Tod nichts mehr, und es bleibt kein Ei' : ' – so oft, bis ein Ei zerstört wird'}.`);
    else if (t.targets === 'buildings') out.push(`Beim Tod ${v('zerbricht', 'zerbrechen')} ${er} in ${k.count} ${NAME[k.unit][1]} (je ${n(t.hp * m)} Leben), die weiter zu den Gebäuden laufen.`);
    else out.push(`${u.kamikaze ? `Am Ziel – und auch, wenn ${er} vorher ${v('fällt', 'fallen')} –` : build ? (u.life ? `Wird ${er} zerstört oder läuft ${sein}e Zeit ab,` : `Wird ${er} zerstört,`) : 'Beim Tod'} ${k.count > 1 ? `erscheinen ${k.count} ${NAME[k.unit][1]}` : `erscheint ${some(k.unit, 1)}`} (${k.count > 1 ? 'je ' : ''}${n(t.hp * m)} Leben, ${n(t.dmg * m)} Schaden).`); }
  if (u.bounty) out.push(`Der Preis: Jedes Stück, das fällt, gibt dem Gegner Kraft – insgesamt ${d(bounty(u))}, wenn alle Teile zerschlagen werden. Fehlt dem Gegner der Schaden dafür, gewinnst du daran; hat er ihn, gewinnt er.`);
  if (u.deathZone) { const z = CARDS[u.deathZone]; out.push(`Beim Tod bleibt ein ${z.name} zurück: Deine Truppen im Umkreis von ${d(z.radius)} Feldern laufen und schlagen ${d(z.haste)} s lang 30 % schneller.`); }
  if (c.hero) out.push(`${gen === 'f' ? 'Heldin' : 'Held'}: ${Er} steht nur einmal auf dem Feld; ${sein}e Karte kehrt erst in den Stapel zurück, wenn ${er} gefallen ist. Fähigkeit „${c.ability.name}“ (Knopf im Kampf, ${c.ability.cost} Kraft${c.ability.once ? '' : `, alle ${c.ability.cd} s`}): ${c.ability.desc}`);
  if (RUNES[id]) out.push(`Runenform (mit sechs Runenscherben erweckt), jede ${RUNES[id].cycles + 1}. Ausspielung: ${RUNES[id].desc}`);
  out.push('Mit jeder Kartenstufe wachsen Leben und Schaden um 10 %.');
  return out;
}
