# Zonentra

Lokale klimaatregeling voor één gebouw met meerdere ruimtes, als Home Assistant
Custom Integration. Zonentra gebruikt bestaande entiteiten om klimaatvraag te
berekenen en airco's, ventilatoren, lamellen en zonwering te coördineren.
Aanwezigheid, raamcontacten, weersverwachtingen en ruimteagenda's kunnen de
regeling beïnvloeden. Vloerverwarming kan als basisverwarming worden aangestuurd.

## Installatie

Vereist Home Assistant **2026.10.1** of nieuwer; getest met 2026.10.1.
Geen aanvullende runtime-dependencies, YAML of Versatile Thermostat nodig.

1. Open **HACS → Aangepaste repositories** en voeg
   `https://github.com/AAD-Automatisering/Zonentra` toe als **Integration**.
2. Download Zonentra en herstart Home Assistant.
3. Ga naar **Instellingen → Apparaten & diensten → Integratie toevoegen → Zonentra**.
4. Kies eenmalig **Centrale configuratie** en stel het gebouw en de
   buitentemperatuursensor in.
5. Open **Configureren** bij de centrale configuratie en voeg buitenunitgroepen toe.
6. Voeg Zonentra opnieuw toe voor elke **Ruimte** en koppel de temperatuursensor,
   bestaande climate-entiteiten en hun buitenunitgroep.

Handmatig installeren kan ook: kopieer alleen `custom_components/zonentra` naar
`<Home Assistant config>/custom_components/zonentra` en herstart Home Assistant.

## Eerste gebruik

**Actieve standregeling staat per buitenunitgroep standaard aan.** Daarmee kan
Zonentra direct HVAC- en lamelcommando's versturen. Zet deze schakelaar uit
voordat je binnenunits koppelt als je eerst alleen wilt observeren. Uitgeschakeld
blokkeert hij alle HVAC- en lamelcommando's voor de groep; plannen blijven zichtbaar.

**Ruimteregeling**, **Vloerverwarmingregeling** en **Zonweringregeling** staan per ruimte standaard uit.
Controleer eerst de sensoren en schakel daarna de gewenste regeling per ruimte in.
Zonwering heeft een eigen schakelaar en wordt niet door de HVAC-groepsstop geblokkeerd.
Vloerverwarming heeft ook een eigen schakelaar. Koppel een climate-thermostaat
met een gewenste kamertemperatuur. Deze houdt standaard een aparte ondergrens
van **16 °C** aan. In ruimtes met airco regelt de **airco** Comfort, Eco,
Afwezig en agenda-voorbereiding. De airco wacht niet op de vloer. De ondergrens is instelbaar
via centrale **Ruimteregeling**, met een afwijking per ruimte. Bij koeling wacht
de airco op bevestigd uitgeschakelde vloerthermostaten. De vloer blijft uit
zolang een airco in dezelfde ruimte op cool/dry staat. Uitschakelen van de
vloerregeling laat de laatste instelling van de vloerthermostaat staan.
De koelblokkering blijft daarbij actief: ook bij uitgeschakelde vloerregeling
moeten gekoppelde vloerthermostaten betrouwbaar `off` melden voordat de airco
mag koelen of ontvochtigen. Zonentra stuurt de vloer dan geen commando’s.
Een KNX-vloerthermostaat met alleen `hvac_modes: heat` wordt ook ondersteund voor
het instellen van de doeltemperatuur. Zonder `off` kan Zonentra de vloer niet
uitschakelen: dan verschijnt **Uitschakelen niet ondersteund** en blijft aircokoeling
geblokkeerd zolang de vloer niet betrouwbaar uit meldt.

In een ruimte met alleen vloerverwarming kun je via **Configureren →
Vloerverwarming → Volg voorinstellingen** de vloer het actieve verwarmingsdoel
van Comfort, Eco of Afwezig laten volgen. Je kunt tijdelijk afwijken via de
Zonentra-thermostaat. Voor eigen presettemperaturen zet je bij **Algemeen**
**Centrale klimaatgrenzen gebruiken** uit en stel je op het ruimteapparaat
**Comfort verwarmen tot**, **Eco verwarmen tot** en **Afwezig verwarmen tot** in.
Met **Volg voorinstellingen** uit gebruikt de vloer het vaste vloerdoel.
Na een pauze door een open raam of deur wacht de vloer standaard vijf minuten
nadat alle contacten dicht melden. Gaat tijdens het wachten een contact open,
dan begint de wachttijd opnieuw zodra alles dicht is. Stel de wachttijd in via
de centrale **Ruimteregeling**. Met 0 minuten hervat de vloer direct.

**Regenbeveiliging** staat standaard aan zodra een weerbron is gekoppeld. De
actuele toestand van de centrale `weather`-entiteit wordt gebruikt, ook die van
Pirate Weather. Bij regen/onweer/neerslag gaan ingeschakelde screens direct omhoog,
zonder de gewone bewegingswachttijden of handmatige pauze. Na **30 minuten droog**
mag de normale zonregeling weer sluiten, met de gewone sluitvertraging. Een
blokkeer-entiteit blijft alle bewegingen blokkeren. Onbekende of meer dan 60 minuten
niet gerapporteerde weerdata staan geen sluiting toe. Na eerder gemelde regen
blijven de screens dan omhoog. Instelbaar via centrale **Zonwering**; daar kun je
ook een aparte `weather`- of `binary_sensor`-regenbron kiezen. De screensensor
verklaart de regenstatus en droogtijd. Pirate Weather kan een lokale bui missen
of vertraagd melden; een fysieke regensensor reageert op de locatie zelf.

**Windbeveiliging** gebruikt eveneens de centrale weerentiteit. In **Zonwering**
kun je aparte fabrikantgrenzen voor windsnelheid en windstoten instellen in km/u.
Zodra minstens één grens is ingesteld, gebruikt Zonentra de bijbehorende meetwaarden.
Met beide grenzen leeg haalt de actuele melding `windy`/`windy-variant` de screens
omhoog. Na een alarm wacht Zonentra standaard **30 minuten**. Met ingestelde grenzen
moeten de beoordeelde waarden op of onder 80% van hun grens blijven. Met beide grenzen
leeg moet de windmelding de hele periode wegblijven. Regen en wind moeten beide
vrijgeven voordat de zonregeling weer sluit.
Zonentra vergelijkt de gemelde windrichting met de gevel van elk screen. Wind
van voren of opzij (tot en met 90° van de gevelrichting) telt mee. Bij wind van
achter de gevel volgt het screen de normale regeling. Bij ontbrekende of ongeldige
windrichting of een onbekende gevel blijft de windbeveiliging van toepassing.
Onbruikbare of verouderde weerdata geven een actief alarm niet vrij. De screensensor
toont de windstatus voor de gevel, de windrichting, actuele waarden en grenzen.
Pirate Weather kan lokale windstoten missen; deze aanvullende regeling geeft geen
garantie voor de windbelasting van een specifieke screen.

Laat geen andere regeling dezelfde apparaten tegelijk aansturen.

Koppel elke binnenunit aan één ruimte en aan de werkelijke buitenunitgroep.
Controleer minimale aan-/uittijden en omschakelvertragingen voor je apparatuur;
Home Assistant-states bevestigen geen fysieke compressorstand.

## Instellingen en bediening

Via **Configureren** bij de centrale configuratie stel je aanwezigheid,
ruimteregeling, zonwering, weersverwachting, afspraakvoorbereiding en groepen in.
Via **Configureren** bij een ruimte kies je een afzonderlijk onderwerp: Algemeen,
Sensoren en aanwezigheid, Airco’s en lamellen, Regelparameters, Vloerverwarming,
Zonwering of Agenda en afspraakvoorbereiding. **Toepassen en terug**
bewaart een onderwerp in het concept en opent weer het menu; **Opslaan** bewaart
alle wijzigingen in één keer. Sluiten verwerpt het concept.
Ruimtes nemen standaard centrale instellingen over en kunnen daarvan afwijken.
Lokale regelparameters, vloerverwarmingsgrenzen en voorbereidingswaarden worden
alleen getoond als de betreffende centrale instelling uitstaat. Eerdere lokale
waarden blijven bewaard. Na het uitschakelen van overnemen toont **Toepassen en
terug** eerst de lokale velden; pas die toe om terug te keren naar het menu.
De maximale meetleeftijd verschijnt alleen bij `update_based`; bij `state_based`
blijft een eerder ingestelde leeftijd bewaard zonder te worden toegepast.
Na het kiezen van `update_based` verschijnt eerst het veld voor de meetleeftijd.
Het interval voor setpoint- of ventilatorstandwijzigingen geldt per airco voor
beide regelingen. Handmatige bediening van een gekoppelde airco kan de automatische
aansturing tijdelijk pauzeren; dit staat los van tijdelijke temperatuurdoelen op
de Zonentra-thermostaat.
**Geregeld setpoint** toont alleen een berekende aircotemperatuur. Zonder
berekening staat deze temperatuursensor op **Niet beschikbaar**; de diagnostische
sensor **Setpointstatus** legt uit waarom, bijvoorbeeld omdat de airco niet verwarmt
of koelt. Bij meerdere airco’s heeft een beschikbare berekening voorrang op een
airco zonder actief setpoint. Ook bij simulatie blijft de berekening zichtbaar.
Onder **Regelparameters** kun je per ruimte een **Minimaal aircosetpoint bij
opwarmen** instellen. Zonentra gebruikt dit minimum alleen bij warmtevraag in
Comfort zolang de kamer onder haar doel zit. Het setpoint blijft begrensd door
de airco en volgt het gebruikelijke wijzigingsinterval. Wis het veld om het
minimum uit te schakelen.
**Gebruik centrale instellingen voor afspraakvoorbereiding** staat standaard aan,
ook als er al lokale voorbereidingswaarden zijn opgeslagen. Alleen een expliciete
keuze voor uit schakelt over naar die lokale waarden.
Comfortgrenzen stel je in op het centrale apparaat of het ruimteapparaat.
Tijdens een tijdelijke handmatige temperatuurafwijking worden de uitstelmarges
van de weersverwachting niet toegepast. Na afloop gelden die weer; sensorvalidatie,
raamdetectie en schakeltijden blijven steeds gelden. De eigen automatische
ventilator gaat standaard per 0,4 °C afstand tot het doel één stand hoger.
Rond elke snelheidsgrens geldt 0,1 °C hysterese (maximaal een kwart van de stap).
Signaleert **Controle opwarmvoortgang airco** onvoldoende opwarming terwijl de
ruimte warmte vraagt, dan kiest Zonentra de hoogste automatische ventilatorstand.
Een geldige, uitsluitend verwarmende of koelende vraag wordt door de groep gevolgd,
ook bij een kleine of nul-score tijdens het afmaken van de kamerhysterese.
De minimale vraagscore en verschilgrens kiezen alleen tussen tegengestelde vragen.
Wachttijden, apparaatbeschikbaarheid en beveiligingen blijven gelden.

| Functie | Gebruik |
|---|---|
| Thermostaat | Per ruimte temperatuur en modus kiezen; zonder ventilatorsnelheidsbediening |
| Aanwezigheid | Gebouwaanwezigheid en ruimtebeweging kiezen comfort, eco of afwezig |
| Raamcontact | Een open raam stopt ruimteregeling na de ingestelde vertraging |
| Ventilator | Automatisch bij ingeschakelde ruimteregeling; per ruimte uit te zetten |
| Lamellen | Optionele entiteit met standen voor verwarmen en koelen |
| Zonwering | Koppel covers met positie en gevel; stel centraal zonvermogen, zonstand en eventueel een blokkering in |
| Weersverwachting | Koppel centraal een weerentiteit met uurverwachtingen |
| Openingstijden | Selecteer centraal onder **Aanwezigheid** een schedule-helper; gewone ruimtes bereiden zich automatisch voor vóór opening |
| Ruimteagenda | Koppel per ruimte een calendar-entiteit voor adaptieve comfortvoorbereiding |

Standaard is comfort 21–24 °C, eco 19–26 °C en afwezig 16–30 °C.
Kies je **Eco** op de ruimtethermostaat, dan keert de gekozen preset om
middernacht terug naar **Comfort**, volgens de tijdzone van Home Assistant.
**Comfort** volgt de normale regeling voor aanwezigheid, beweging en planning.
Kies je **Uit**, dan hervat de ruimtethermostaat om lokale middernacht de eerdere
bedrijfsmodus, tenzij je intussen zelf een andere bedrijfsmodus kiest.
Handmatige bediening krijgt standaard 30 minuten voorrang. Automatische
ventilatorregeling volgt daarna weer; de schakelaar **Automatische ventilator**
laat de ventilatorkeuze volledig aan de gebruiker wanneer hij uit staat. Bekende
snelheidsnamen en numerieke standen worden van laag naar hoog geordend; onbekende
fabrikantstanden behouden hun volgorde. De thermostaat gebruikt gemelde activiteit
zoals `idle` waar beschikbaar; `activity_source` maakt terugval op de gekozen modus zichtbaar.

### Proef met de eigen aircoregeling in één ruimte

Na installatie van deze versie kies je bij de **Zonentra-ruimte**:
**Configureren → Regelparameters → Proef: airco tijdens comfort zelf laten regelen**.
Kies **Toepassen en terug**, daarna **Opslaan**. Laat de proef bij andere ruimtes
uitstaan en laat **Ruimteregeling** van de proefruimte aanstaan. De proef staat
standaard uit, ook voor bestaande ruimtes, en vereist geen wijziging aan de KNX-configuratie.

Een al draaiende airco blijft tijdens comfort ingeschakeld wanneer de ruimte geen
warmte- of koelvraag meer heeft. De unit kan dan zelf terugregelen of `idle` melden;
een uitgeschakelde unit wordt alleen op basis van echte vraag gestart.
De externe ruimtesensor blijft de vraag bepalen. De setpointcorrectie gebruikt
25% van de ruimteafwijking, begrensd op 1 °C vóór afronding naar de apparaatstap
(of de kleinere centraal ingestelde maximale correctie). Het bestaande minimale
interval tussen wijzigingen en de ventilatorregeling blijven gelden.

Bij verwarmen vervalt het aanhouden boven de verwarmingsgrens plus 1 °C; bij
koelen onder de koelgrens min 1 °C. Bij een hysterese groter dan 0,5 °C wordt die
marge twee keer de hysterese. Daarna volgt de bestaande regeling, inclusief
minimale draaitijden. Eco/afwezig, thermostaat-uit, raamdetectie, handmatige
bediening, onbekende metingen, vloerverwarmingsblokkades en groepswissels behouden
hun bestaande voorrang. De proef is geen instelling van de Mitsubishi-gateway.

Test eerst enkele vergelijkbare werkdagen met dezelfde comfortgrenzen. Controleer
bij de sensor **Klimaatvraag** de attributen `airco_control_strategy: native_trial`
en `native_regulation_active: true` (bij ingeschakelde ruimteregeling en comfort).
Controleer daarnaast het temperatuurverloop, de airco-status en de unitdiagnostiek:
bij bereikte temperatuur hoort het plan `hold` met reden `native_regulation` te
zijn. Een unit die `heat` of `cool` blijft melden kan intern `idle` zijn.
Beoordeel of de temperatuur comfortabel stabiel blijft en of Zonentra minder
aan/uit-commando's stuurt. Voor energieverbruik telt de hele gedeelde buitenunit;
een proefruimte alleen is daardoor geen zuivere meting van energiebesparing.
Terugdraaien kan door dezelfde proefoptie uit te zetten en op te slaan.

Onder **Aanwezigheid** kun je daarnaast een afzonderlijke **Werkdag-sensor voor
vandaag** kiezen (offset 0). Het schema bepaalt de tijden; de sensor bepaalt of
vandaag een werkdag is. Bij `off`, ontbrekende of onbetrouwbare sensorinformatie
vervallen de kantoorvoorbereiding en aankomstmarge. Werkelijke aanwezigheid en
agenda-afspraken blijven werken. Zonder werkdag-sensor verandert er niets.
Een opening op een volgende dag wordt met deze sensor pas vanaf lokale middernacht
beoordeeld: de waarde voor vandaag voorspelt geen feestdagen op andere datums.
De sensor **Klimaatvraag** toont `not_workday`, `workday_unknown` of
`waiting_for_workday` als reden voor het overslaan of uitstellen.

De gedownloade diagnose bevat bij `office_schedule` én `bookings` de
`learned_profiles` per buitentemperatuurgebied, inclusief aantal meetperiodes,
leeftijd, spreiding en betrouwbaarheid. `learning.profile_quality` toont ook bij
een nog leeg profiel waarom de standaard opwarmsnelheid wordt gebruikt.
`preconditioning_settings` toont de effectieve beginsnelheden, marge en maximumtijd.

`learning.reason` verklaart het actuele inleren: bijvoorbeeld
`no_active_heating_or_cooling` bij gemelde stilstand (`idle`),
`waiting_for_fresh_temperature_report` als er nog geen meting sinds de start van
verwarmen/koelen is, of `waiting_for_temperature_report` als de vorige meting al
verwerkt is. `learning.blockers` toont alle actuele blokkades, zoals uitgeschakelde
ruimteregeling, een open raam of handmatige bediening. `activity_source` laat zien
of de activiteit uit `hvac_action` komt of uit de gekozen bedrijfsmodus is afgeleid.
Het resultaat van de laatste beoordeelde meetperiode blijft in `learning.last_sample`
staan, ook als de actuele reden alweer wachten op een nieuwe meting is.
Een lerende ruimte heeft niet meteen een betrouwbaar profiel; een tijdelijk
stilstaande ruimte kan juist al wel een bruikbaar opgeslagen profiel hebben.
Deze uitleg verandert de leer- en regelvoorwaarden niet en exporteert geen ruwe
ruimtetemperaturen of namen van gekoppelde apparaten.

Het centrale openingstijdenschema geldt voor alle ruimtes zonder agenda; er is
geen instelling per ruimte voor het schema. De voorbereiding gebruikt temperatuurverschil,
buitentemperatuur en geleerde opwarm-/afkoeltempo's. Het schema meldt geen aanwezigheid.
Na voorbereiding geldt bij opening maximaal 15 minuten aankomstmarge zolang het
gebouw afwezig is. Met een gekoppelde gebouwaanwezigheid geeft alarm uit alleen
binnen de openingstijden automatisch comfort aan ruimtes zonder bewegingssensor.
Ruimtes die tijdens openingstijden bij aanwezige gebouwstatus op comfort stonden,
blijven na sluiting op comfort tot het alarm weer aangaat (`office_continued_use`).
Deze voortzetting houdt geen airco geforceerd aan: de gewone temperatuurregeling,
minimale draaitijden en beveiligingen blijven werken. Handmatig uitschakelen
beëindigt de voortzetting voor die ruimte.

Een nieuwe aankomst buiten openingstijden of op niet-werkdagen activeert die
voortzetting niet. Zonder eerder waargenomen werkdaggebruik blijven ruimtes op afwezig, behalve
tijdens geplande voorbereiding, een afspraak of de ingestelde ochtenduitzondering.
Alarm aan beëindigt het eerdere ruimtegebruik. Na opnieuw alarm uit buiten
openingstijden geeft beweging geen comfort: ook een nog actieve bewegingssensor,
de nalooptijd of nieuwe beweging kan de ruimte niet automatisch opnieuw laten
verwarmen op comfort. Binnen openingstijden werkt bewegingsdetectie normaal.

Schakelt iemand bij aanwezige gebouwstatus een airco in via Home Assistant en
bevat de melding een gebruikerscontext,
dan blijft die ruimte in gebruik tot handmatig uitschakelen of het alarm
weer aangaat, ook na sluitingstijd en voorbij de gewone overnameduur. Zonentra
blijft daarbij temperatuur, ventilator en opwarmcorrectie automatisch regelen.
Het inschakelen pauzeert de regeling niet. Een expliciete setpointwijziging door
een Home Assistant-gebruiker behoudt de gewone tijdelijke regelpauze. Dit vereist
het openingsschema, gebouwaanwezigheid en ingeschakelde handmatige overname.
Alleen de betreffende ruimte krijgt comfort. Een losse aircomelding zonder
gebruikerscontext werkt de actuele aan/uit-stand, modus, temperatuurinstelling
of ventilatorstand bij. Dat geldt ook voor meldingen tijdens en na een
herstart. De automatische regeling kan de stand na fysieke bediening opnieuw
aanpassen. Gebruik de Zonentra-thermostaat om de kamerinstelling bewust te
wijzigen.
Thermostaat-uit en expliciet Eco/Afwezig beëindigen deze handmatige bediening;
raambeveiliging en groepsbeveiligingen blijven gelden. Configuratieherladen bewaart
de bediening; een volledige Home Assistant-herstart wist haar, zoals andere
handmatige overnames. Zonder openingsschema blijft het bestaande gedrag gelden.

Bij een
onbruikbaar schema wordt geen voorbereiding gevraagd. Eco/Afwezig en uitgeschakelde
regeling blijven leidend. De sensor **Klimaatvraag** toont status en starttijd.

Agenda's gebruiken de comfortband en geleerde opwarm-/afkoeltempo's per ruimte.
Tijdens de voorbereiding en afspraak krijgt de comfortvraag van de agenda voorrang
op een gekozen Eco-preset. Een gekozen Afwezig-preset houdt voorrang.
Zonder actieve afspraak of voorbereiding gebruiken agendaruimtes Eco tijdens
openingstijden en Afwezig daarbuiten, als openingstijden en gebouwaanwezigheid
centraal zijn ingesteld. Dat geldt ook bij een onbruikbare agenda.
Stel marge en maximale voorbereiding centraal in via **Afspraakvoorbereiding**;
ruimtes kunnen eigen waarden gebruiken. Een agenda schakelt een uitgeschakelde
thermostaat, ruimteregeling of groepsstop niet in. Voorbereidende en lopende afspraken
krijgen bij tegengestelde groepsvragen een oplopende prioriteit van maximaal 2×.
Geleerde tempos vereisen minstens vier recente, voldoende consistente meetintervallen;
ouder dan 30 dagen of zonder tijdstempel gebruikt de planning de beginschatting.
Bij afspraakstart wordt gecontroleerd of de comfortband is bereikt. Een geldige
mislukking voegt 5 minuten marge toe, tot 30 minuten extra per buitenklasse en
verwarmings-/koelrichting; succes bouwt deze met 1 minuut af. Onderbroken voorbereiding
en oude metingen passen de marge niet aan. De maximale voorbereiding blijft gelden.

Zonwering bewaart de laatste beweging en eindtijd van handmatige bedieningspauzes
in lokale HA-opslag. Die blijven ook na een volledige HA-herstart gelden. Een nog
niet bevestigde stabiele doelstand begint na een herstart opnieuw te tellen.

## Bijwerken

Werk bij via HACS, herstart Home Assistant en herlaad de browser.

- **HomeKit:** Zonentra-thermostaten bieden geen ventilatorsnelheidsbediening meer
  aan. Na bijwerken en herstart kun je bestaande thermostaten eenmalig met
  `homekit.reset_accessory` resetten om een eerder aangemaakte ventilatorbediening
  te verwijderen. De automatische ventilatorregeling en de schakelaar daarvoor
  blijven beschikbaar in Home Assistant.
- **Vóór 0.7:** houd rekening met de standaard ingeschakelde actieve standregeling;
  zet bestaande automations voor de groepsmodus uit voordat Zonentra die overneemt.
- **Vóór 0.6:** een oud enkel configuratie-item wordt niet meer ondersteund. Noteer
  de instellingen, vervang het door een centrale configuratie met aparte ruimtes en
  pas verwijzingen naar gewijzigde entity-ID's aan.

## Builds en versies

Iedere push en pull request doorloopt **Build and release** in GitHub Actions:
versiecontrole, Ruff, tests en een downloadbaar `zonentra.zip` met buildinformatie.
Alleen een geslaagde build van de actuele `main` publiceert automatisch een nieuwe
patchrelease, bijvoorbeeld `0.13.6 → 0.13.7`. Ook wijzigingen aan alleen documentatie
of tests krijgen daarmee een patchrelease. Oudere builds worden overgeslagen als
`main` inmiddels verder is.

De releasejob verhoogt `manifest.json` en `pyproject.toml` samen, maakt een
releasecommit en een tag met exact hetzelfde nummer, en publiceert daarna een
GitHub-release met gegenereerde release notes, ZIP en commit-/buildinformatie.
HACS gebruikt de code van die releasetag; de ZIP is daarnaast als download beschikbaar.
Mislukte tests publiceren niets. Een opnieuw uitgevoerde job hergebruikt zijn eigen
versie als de releasecommit al was gepusht, zodat een mislukte upload geen extra
versienummer kost. De standaard `GITHUB_TOKEN` voorkomt een buildlus door de
releasecommit.

Voor een bewuste minor- of majorrelease kies je **Actions → Build and release →
Run workflow**, branch `main`, en `minor` of `major`. Een gewone push gebruikt altijd
`patch`. De workflow heeft voor de releasejob schrijfrechten op `main` en tags nodig;
bestaande branchbeveiliging wordt niet omzeild. Haal vóór je volgende push de
releasecommit op (`git pull --ff-only` als je lokaal nog geen nieuwe commits hebt).

Lokaal controleren en bouwen kan met `python scripts/release.py check` en
`python scripts/release.py build`. De artifactnaam bevat het GitHub-buildnummer;
`build-info.json` koppelt het pakket aan versie, commit en workflowrun. Alleen een
gepubliceerde release verandert de officiële HACS-versie.

## Diagnostiek en privacy

De sensoren tonen klimaatvraag, plannen, blokkades en commandobevestigingen.
Download diagnostiek via het integratiemenu; namen, identifiers en bronkoppelingen
worden geredigeerd. Zowel centraal als per ruimte zijn zonweringsbesluiten,
wachttijden en recente commando’s zichtbaar. Voor agendaruimtes worden ook planning,
leerkwaliteit, prioriteit en het laatste voorbereidingsresultaat opgenomen.
Controleer exports en logs altijd voordat je ze openbaar deelt.
Configuratie en geleerde gegevens blijven in je eigen Home Assistant-installatie.

Commit geen Home Assistant-configuratie, agenda-exports, diagnostiek, logs,
inloggegevens of lokale editor-/agentinstellingen. De `.gitignore` sluit gangbare
lokale bestanden uit; gebruik uitsluitend fictieve gegevens in voorbeelden en tests.

## Ontwikkelen

Gebruik Python **3.14.2** of nieuwer:

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements-test.txt
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/pytest -q
```

De repository bevat de integratie, regressietests en CI. Zie
[ALGORITHM.md](ALGORITHM.md) voor beslisregels en
[ARCHITECTURE.md](ARCHITECTURE.md) voor de technische opbouw.
Licentie: [MIT](LICENSE).

### Extra aircocorrectie bij stagnerende opwarming

Bij gewone automatische comfortverwarming beoordeelt Zonentra per airco verse
ruimtemetingen over 45 minuten. Blijft de ruimte gedurende die observatie minstens
0,5 °C onder de actieve verwarmingsgrens en stijgt de temperatuur minder dan
0,2 °C per uur, dan krijgt het aircosetpoint 0,5 °C extra correctie. Iedere volgende
verhoging vereist opnieuw 45 minuten bewijs. De extra correctie is maximaal
1 °C; de bestaande centrale maximale setpointcorrectie geldt voor het totaal,
met de bestaande afronding naar apparaatstappen en het bestaande wijzigingsinterval.

Bij duidelijke opwarming (minstens 0,5 °C/uur over een observatieperiode) neemt de
extra correctie een stap af. Binnen 0,2 °C onder de verwarmingsgrens bouwt zij met
maximaal één stap per 15 minuten af; bij het bereiken van de grens vervalt zij.
Alleen gemelde `heating` telt: idle, opstarten/ontdooien, koelen, ontbrekende
feedback, handmatige overname, een open/onbekend raam of uitgeschakelde regeling
wissen de observatie en correctie. Eco/Afwezig en de optionele proef met de eigen
aircoregeling krijgen deze extra correctie niet. Een gewijzigd doel of gewijzigde
sensor begint opnieuw. Zonder vers temperatuurrapport binnen 20 minuten vervalt
de correctie, ook bij state-based sensoren; timerupdates gelden niet als meetbewijs.

De sensor **Geregeld setpoint** en ruimtediagnostiek tonen `heating_correction`
met status, gevraagde extra correctie (`extra_c`) en laatst beoordeelde opwarmsnelheid
(`warming_c_per_hour`). De gevraagde extra correctie kan door de totale grens of
de apparaatstap kleiner uitpakken. De observatie blijft bij configuratieherladen
behouden voor dezelfde bron en instellingen; een volledige HA-herstart begint
opnieuw. Deze functie verandert geen ventilatorstanden of vloerverwarmingsdoelen.

### Comfort bij alarm uit in de ochtend, per ruimte

Onder **Ruimte → Configureren → Sensoren en aanwezigheid** kun je
**Comfort bij alarm uit in de ochtend** inschakelen. De optie staat standaard uit
en kan voor meerdere ruimtes afzonderlijk worden ingesteld. Een bestaande centrale
ruimtekeuze wordt bij het laden automatisch naar de betreffende ruimte overgezet;
een al expliciet ingestelde ruimtekeuze blijft behouden.

Kies centraal het openingsschema, de alarm-/gebouwaanwezigheidsbron en de
**Werkdag-sensor voor vandaag** (offset 0). Bij aanwezige gebouwstatus krijgt een
ruimte met deze optie automatisch comfort vóór **12:00 lokale tijd**, ook buiten
openingstijden. Om 12:00 vervalt de ochtenduitzondering automatisch. Alarm uit in
de middag of avond activeert deze uitzondering niet. De gewone regeling blijft
van toepassing, waaronder openingstijden, daadwerkelijk ruimtegebruik en afspraken.
Ruimtes met een agenda volgen hun afspraken en gebruiken deze uitzondering niet.

Dit werkt uitsluitend maandag tot en met vrijdag én bij een betrouwbare aan-state
van de werkdagsensor. Op zaterdag, zondag, feestdagen of bij ontbrekende/onbruikbare
werkdaginformatie activeert alarm uit de uitzondering niet. Agenda-afspraken en
herkend inschakelen door een Home Assistant-gebruiker blijven afzonderlijk werken.

De uitzondering vraagt comfort via de gewone ruimteregeling, zodat ook de
setpointcorrectie blijft werken. Ruimteregeling moet ingeschakeld zijn; expliciet
Eco/Afwezig, thermostaat-uit en beveiligingen behouden voorrang. Alarm aan beëindigt
de uitzondering. Herkend uitschakelen door een Home Assistant-gebruiker onderdrukt de
uitzondering tot het gebouw opnieuw afwezig is geweest; configuratieherladen bewaart
die keuze, een volledige HA-herstart niet. De actieve band toont `workday_presence`.

Bij de aircosensor **Regelactie** staan `room_controller_use`,
`manual_override_active`, `override_started_at`, `override_expires_at` en
`last_manual_event`. De laatste detectie bevat tijdstip, overgang en globale
contextbron (`ha_user`).
De detectie blijft bij configuratieherladen bewaard, maar begint na een volledige
HA-herstart opnieuw. **Setpointstatus** verklaart waarom **Geregeld setpoint**
eventueel geen waarde toont. Screenbediening heeft een afzonderlijke overname
en maakt geen handmatige airco-overname aan.

Voortgezet werkdaggebruik blijft bij configuratieherladen behouden zolang schema,
werkdagbron en aanwezigheidsbron gelijk blijven. Een volledige Home Assistant-herstart
wist deze gebruiksstatus. Na zo'n herstart buiten openingstijden is niet bekend
welke ruimtes vóór sluiting in gebruik waren. Een nieuwe start buiten openingstijden wordt nooit
achteraf als gewone werkdagaanwezigheid geïnterpreteerd.
