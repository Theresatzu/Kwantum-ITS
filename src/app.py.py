import random
import re
import unicodedata
from datetime import datetime

import streamlit as st
# ============================================================
# FYSICA AI-TUTOR — lokale versie zonder betaalde API
# ============================================================
# Deze versie werkt volledig lokaal met vaste kennis, regels en
# oefenvragen. Er worden geen API-aanroepen of kosten gemaakt.
# Later kan de functie beoordeel_open_antwoord() worden vervangen
# door een AI-beoordelaar, zonder de rest van de app te wijzigen.

APP_TITEL = "Persoonlijke fysica-tutor"
VERSIE = "2.0 — lokale versie"

CONCEPTEN = {
    "golven": {
        "naam": "Golven",
        "uitleg": "Een golf is een trilling die zich door de ruimte of een medium verplaatst. De golf transporteert energie, maar de stof zelf verplaatst zich meestal niet blijvend mee.",
        "kern": ["trilling", "energie", "amplitude", "golflengte", "frequentie", "periode"],
        "voorkennis": [],
    },
    "foton": {
        "naam": "Fotonen",
        "uitleg": "Licht kan worden beschreven als pakketjes energie: fotonen. De energie van een foton hangt af van de frequentie van het licht. Een hogere frequentie betekent een grotere fotonenergie.",
        "kern": ["licht", "energie", "frequentie", "foton"],
        "voorkennis": ["golven"],
    },
    "interferentie": {
        "naam": "Interferentie",
        "uitleg": "Interferentie ontstaat wanneer golven elkaar overlappen. Bij constructieve interferentie versterken de uitwijkingen elkaar; bij destructieve interferentie verzwakken ze elkaar.",
        "kern": ["overlap", "constructief", "destructief", "fase", "versterken", "verzwakken"],
        "voorkennis": ["golven"],
    },
    "buiging": {
        "naam": "Buiging",
        "uitleg": "Buiging is het verschijnsel waarbij golven zich achter een opening of langs een obstakel verspreiden. Het effect is duidelijker wanneer de opening ongeveer even groot is als de golflengte.",
        "kern": ["opening", "obstakel", "verspreiden", "golflengte"],
        "voorkennis": ["golven"],
    },
    "golf_deeltjedualiteit": {
        "naam": "Golf-deeltjedualiteit",
        "uitleg": "Golf-deeltjedualiteit betekent dat licht en materie eigenschappen van zowel golven als deeltjes kunnen vertonen. Welke beschrijving zichtbaar wordt, hangt af van de meting en de situatie.",
        "kern": ["golf", "deeltje", "licht", "materie", "meting"],
        "voorkennis": ["golven", "foton"],
    },
}

INSTAPVRAGEN = [
    {"concept": "golven", "vraag": "Wat wordt bij een golf in ieder geval overgedragen?", "opties": ["Stof", "Energie", "Altijd materie", "Alleen warmte"], "goed": 1, "uitleg": "Een golf transporteert energie. De deeltjes van het medium trillen meestal rond hun evenwichtsstand."},
    {"concept": "golven", "vraag": "Wat is de frequentie van een trilling?", "opties": ["Het aantal trillingen per seconde", "De afstand tussen twee toppen", "De maximale uitwijking", "De tijd voor één meter"], "goed": 0, "uitleg": "Frequentie is het aantal volledige trillingen per seconde en wordt gemeten in hertz."},
    {"concept": "foton", "vraag": "Waarvan hangt de energie van één foton rechtstreeks af?", "opties": ["De kleur van het voorwerp", "De frequentie van het licht", "De afstand tot de lamp", "De grootte van de lichtbron"], "goed": 1, "uitleg": "De fotonenergie is evenredig met de frequentie: E = h · f."},
    {"concept": "interferentie", "vraag": "Wat gebeurt er bij constructieve interferentie?", "opties": ["Golven verdwijnen altijd", "Golven versterken elkaar", "Golven veranderen in deeltjes", "De frequentie wordt nul"], "goed": 1, "uitleg": "Bij constructieve interferentie vallen toppen en toppen (en dalen en dalen) samen, waardoor de uitwijking groter wordt."},
    {"concept": "interferentie", "vraag": "Wanneer is interferentie destructief?", "opties": ["Als een top samenvalt met een dal", "Als twee toppen samenvallen", "Als er geen golven zijn", "Als de golflengte oneindig is"], "goed": 0, "uitleg": "Een top en een dal kunnen elkaar geheel of gedeeltelijk opheffen."},
    {"concept": "buiging", "vraag": "Wanneer is buiging meestal goed zichtbaar?", "opties": ["Als de opening veel groter is dan de golflengte", "Als opening en golflengte vergelijkbaar zijn", "Alleen in vacuüm", "Alleen bij geluid"], "goed": 1, "uitleg": "Buiging valt vooral op wanneer de afmetingen van de opening vergelijkbaar zijn met de golflengte."},
    {"concept": "golf_deeltjedualiteit", "vraag": "Wat betekent golf-deeltjedualiteit?", "opties": ["Alles is alleen een golf", "Licht en materie kunnen golf- én deeltjeseigenschappen vertonen", "Golven bestaan alleen uit fotonen", "Deeltjes kunnen nooit interfereren"], "goed": 1, "uitleg": "In de quantumfysica kunnen licht en materie eigenschappen van golven en deeltjes vertonen."},
]

OPEN_VRAGEN = [
    {"concept": "golven", "vraag": "Leg in je eigen woorden uit wat een golf transporteert en wat de deeltjes van het medium doen.", "woorden": ["energie", "trillen"], "uitleg": "Noem dat een golf energie overdraagt en dat de deeltjes van het medium rond hun evenwichtsstand trillen."},
    {"concept": "foton", "vraag": "Leg uit wat een foton is en hoe de energie ervan samenhangt met de frequentie.", "woorden": ["energie", "frequentie"], "uitleg": "Een foton is een pakketje lichtenergie. De energie neemt toe als de frequentie groter wordt."},
    {"concept": "interferentie", "vraag": "Beschrijf het verschil tussen constructieve en destructieve interferentie.", "woorden": ["versterk", "ophef"], "uitleg": "Bij constructieve interferentie versterken golven elkaar. Bij destructieve interferentie heffen ze elkaar geheel of gedeeltelijk op."},
]

OEFENVRAGEN = {
    "golven": [
        {"niveau": 1, "vraag": "Een golf heeft een frequentie van 5 Hz. Hoeveel volledige trillingen zijn er per seconde?", "antwoord": ["5", "vijf"], "uitleg": "Hertz betekent trillingen per seconde. Bij 5 Hz zijn dat dus 5 trillingen per seconde."},
        {"niveau": 2, "vraag": "Wat gebeurt er met de periode als de frequentie groter wordt?", "antwoord": ["kleiner", "neemt af", "korter"], "uitleg": "De periode en frequentie zijn omgekeerd evenredig: T = 1/f."},
        {"niveau": 3, "vraag": "Een golf heeft een golflengte van 2 m en een frequentie van 3 Hz. Bereken de golfsnelheid.", "antwoord": ["6", "zes"], "uitleg": "Gebruik v = f · λ. Dus v = 3 × 2 = 6 m/s."},
    ],
    "foton": [
        {"niveau": 1, "vraag": "Heeft blauw licht of rood licht gemiddeld een hogere fotonenergie?", "antwoord": ["blauw"], "uitleg": "Blauw licht heeft een hogere frequentie dan rood licht en dus een hogere fotonenergie."},
        {"niveau": 2, "vraag": "Wat gebeurt er met de fotonenergie als de frequentie verdubbelt?", "antwoord": ["verdubbelt", "twee keer", "2 keer"], "uitleg": "Omdat E = h · f, verdubbelt de fotonenergie als de frequentie verdubbelt."},
        {"niveau": 3, "vraag": "Leg uit waarom ultraviolet licht per foton meer energie heeft dan infrarood licht.", "antwoord": ["hogere frequentie", "frequentie"], "uitleg": "Ultraviolet heeft een hogere frequentie. Omdat E = h · f, heeft ieder UV-foton meer energie."},
    ],
    "interferentie": [
        {"niveau": 1, "vraag": "Twee golftoppen komen op dezelfde plek aan. Is de interferentie constructief of destructief?", "antwoord": ["constructief"], "uitleg": "Twee toppen versterken elkaar: constructieve interferentie."},
        {"niveau": 2, "vraag": "Een top valt samen met een dal met dezelfde uitwijking. Wat is het gevolg?", "antwoord": ["opheffen", "nul", "destructief"], "uitleg": "De uitwijkingen heffen elkaar op. Dit is volledige destructieve interferentie."},
        {"niveau": 3, "vraag": "Waarom kunnen bij een dubbelspleetpatroon lichte en donkere banden ontstaan?", "antwoord": ["interferentie", "constructief", "destructief"], "uitleg": "Op sommige plaatsen versterken de lichtgolven elkaar; op andere plaatsen heffen ze elkaar (gedeeltelijk) op."},
    ],
    "buiging": [
        {"niveau": 1, "vraag": "Wat gebeurt er met golven nadat ze door een smalle opening gaan?", "antwoord": ["verspreiden", "uitwaaieren", "buigen"], "uitleg": "Achter de opening verspreiden de golven zich: ze buigen."},
        {"niveau": 2, "vraag": "Bij welke opening is buiging sterker zichtbaar: een opening van 1 cm of 1 mm, bij dezelfde golflengte?", "antwoord": ["1 mm", "kleinere"], "uitleg": "Een kleinere opening kan beter vergelijkbaar zijn met de golflengte, waardoor buiging duidelijker wordt."},
        {"niveau": 3, "vraag": "Leg uit waarom geluid vaak om een deuropening heen te horen is.", "antwoord": ["golflengte", "buiging", "verspreiden"], "uitleg": "Geluidsgolven hebben vaak een golflengte die vergelijkbaar is met openingen en obstakels in een ruimte. Daardoor treedt buiging op."},
    ],
    "golf_deeltjedualiteit": [
        {"niveau": 1, "vraag": "Welke twee soorten eigenschappen kunnen licht vertonen?", "antwoord": ["golf", "deeltje"], "uitleg": "Licht kan zowel golf- als deeltjeseigenschappen vertonen."},
        {"niveau": 2, "vraag": "Welk experiment laat het golfkarakter van licht zien: het dubbelspleetexperiment of alleen een botsing van biljartballen?", "antwoord": ["dubbelspleet"], "uitleg": "Het interferentiepatroon bij de dubbelspleet laat het golfkarakter van licht zien."},
        {"niveau": 3, "vraag": "Wat bedoelen natuurkundigen met golf-deeltjedualiteit?", "antwoord": ["golf", "deeltje", "eigenschappen"], "uitleg": "Het betekent dat quantumobjecten, zoals licht en elektronen, afhankelijk van de situatie golf- en deeltjeseigenschappen laten zien."},
    ],
}

AFLEIDERS = {
    "golven": "Je verwart mogelijk de beweging van de golf met de beweging van de stof. Denk eraan: een golf verplaatst energie; de deeltjes trillen lokaal.",
    "foton": "Je kijkt mogelijk naar de helderheid in plaats van naar de energie per foton. Onthoud: de frequentie bepaalt de energie van één foton.",
    "interferentie": "Je haalt versterken en opheffen mogelijk door elkaar. Kijk naar welke delen van de golven samenvallen: top-top of top-dal.",
    "buiging": "Je let mogelijk alleen op het obstakel. Vergelijk de grootte van de opening met de golflengte.",
    "golf_deeltjedualiteit": "Je denkt misschien dat iets óf een golf óf een deeltje moet zijn. In de quantumfysica kunnen beide beschrijvingen relevant zijn.",
}


def normaliseer_tekst(tekst):
    tekst = (tekst or "").lower().strip()
    tekst = unicodedata.normalize("NFKD", tekst)
    tekst = "".join(c for c in tekst if not unicodedata.combining(c))
    tekst = re.sub(r"[^a-z0-9]+", " ", tekst)
    return re.sub(r"\s+", " ", tekst).strip()


def nieuw_studentmodel():
    return {
        key: {
            "beheersing": 0.35,
            "goed": 0,
            "fout": 0,
            "open_score": 0,
            "open_aantal": 0,
            "oefen_goed": 0,
            "oefen_fout": 0,
        }
        for key in CONCEPTEN
    }


def init_state():
    defaults = {
        "student_model": nieuw_studentmodel(),
        "instap_mc_done": False,
        "instap_open_done": False,
        "mc_index": 0,
        "mc_antwoorden": {},
        "open_antwoorden": {},
        "oefen_concept": None,
        "oefen_niveau": 1,
        "oefen_vraag": None,
        "oefen_feedback": None,
        "leerhistorie": [],
        "foutanalyses": [],
        "gerichte_vraag": None,
        "gerichte_feedback": None,
        "laatste_fout_concept": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def concept_is_beheerst(concept):
    data = st.session_state.student_model[concept]
    totaal = data["oefen_goed"] + data["oefen_fout"]
    return data["beheersing"] >= 0.80 and totaal >= 3


def ontbrekende_voorkennis(concept):
    return [
        v for v in CONCEPTEN[concept]["voorkennis"]
        if not concept_is_beheerst(v)
    ]


def kies_leerfocus():
    model = st.session_state.student_model
    niet_beheerst = [c for c in CONCEPTEN if not concept_is_beheerst(c)]
    if not niet_beheerst:
        return None
    niet_beheerst.sort(key=lambda c: model[c]["beheersing"])
    for concept in niet_beheerst:
        missend = ontbrekende_voorkennis(concept)
        if missend:
            missend.sort(key=lambda c: model[c]["beheersing"])
            return missend[0]
    return niet_beheerst[0]


def beoordeel_open_antwoord(antwoord, woorden):
    tekst = normaliseer_tekst(antwoord)
    if not tekst:
        return 0, "Je hebt nog geen antwoord ingevuld."
    gevonden = sum(1 for woord in woorden if normaliseer_tekst(woord) in tekst)
    score = round(gevonden / len(woorden) * 2)
    if score == 2:
        feedback = "Goed! Je noemt de belangrijkste onderdelen van het antwoord."
    elif score == 1:
        feedback = "Je hebt een deel goed. Bekijk de feedback en vul je uitleg eventueel aan."
    else:
        feedback = "Je antwoord bevat nog niet de belangrijkste begrippen. Gebruik de uitleg als startpunt."
    return score, feedback


def update_beheersing(concept, goed, soort="oefen"):
    data = st.session_state.student_model[concept]
    if soort == "oefen":
        data["oefen_goed" if goed else "oefen_fout"] += 1
        data["beheersing"] += 0.10 if goed else -0.08
    else:
        data["goed" if goed else "fout"] += 1
        data["beheersing"] += 0.05 if goed else -0.04
    data["beheersing"] = max(0.0, min(1.0, data["beheersing"]))


def registreer_historie(concept, goed, vraag, soort):
    st.session_state.leerhistorie.append({
        "tijd": datetime.now().strftime("%d-%m %H:%M"),
        "concept": CONCEPTEN[concept]["naam"],
        "goed": bool(goed),
        "vraag": vraag,
        "soort": soort,
    })


def maak_foutanalyse(concept, vraag, antwoord):
    analyse = {
        "tijd": datetime.now().strftime("%d-%m %H:%M"),
        "concept": concept,
        "vraag": vraag,
        "antwoord": antwoord,
        "mogelijke_denkfout": AFLEIDERS[concept],
    }
    st.session_state.foutanalyses.append(analyse)
    st.session_state.laatste_fout_concept = concept
    return analyse


def volgende_oefenvraag(concept, niveau=None):
    niveau = niveau or st.session_state.oefen_niveau
    niveau = max(1, min(3, niveau))
    opties = [v for v in OEFENVRAGEN[concept] if v["niveau"] == niveau]
    return random.choice(opties)


def controleer_oefenantwoord(concept, vraag_obj, antwoord):
    tekst = normaliseer_tekst(antwoord)
    trefwoorden = [normaliseer_tekst(x) for x in vraag_obj["antwoord"]]
    goed = any(x in tekst for x in trefwoorden) if tekst else False
    return goed


def reset_app():
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    init_state()


init_state()

st.set_page_config(page_title=APP_TITEL, page_icon="📘", layout="wide")
st.title("📘 " + APP_TITEL)
st.caption(VERSIE + " · Geen betaalde API · Je voortgang blijft in deze browsersessie bewaard")

with st.sidebar:
    st.header("Jouw leeromgeving")
    st.write("Werk stap voor stap aan de natuurkundeconcepten.")
    st.info("Deze versie beoordeelt antwoorden met een lokale begrippencheck. Er wordt geen AI-dienst aangeroepen.")
    if st.button("🔄 Voortgang resetten", use_container_width=True):
        reset_app()
        st.rerun()

tabs = st.tabs(["Start & voortgang", "Instaptoets", "Leren & oefenen", "Kennisbank", "Leerhistorie"])

with tabs[0]:
    st.subheader("Jouw voortgang")
    model = st.session_state.student_model
    percentages = [model[c]["beheersing"] for c in CONCEPTEN]
    gemiddeld = sum(percentages) / len(percentages)
    beheerst = sum(1 for c in CONCEPTEN if concept_is_beheerst(c))
    c1, c2, c3 = st.columns(3)
    c1.metric("Gemiddelde beheersing", f"{gemiddeld:.0%}")
    c2.metric("Concepten beheerst", f"{beheerst}/{len(CONCEPTEN)}")
    c3.metric("Oefenvragen gemaakt", sum(model[c]["oefen_goed"] + model[c]["oefen_fout"] for c in CONCEPTEN))
    st.progress(gemiddeld, text="Totale voortgang")
    st.markdown("#### Beheersing per onderwerp")
    for concept, info in CONCEPTEN.items():
        data = model[concept]
        status = "Beheerst" if concept_is_beheerst(concept) else "Nog oefenen"
        st.progress(data["beheersing"], text=f"{info['naam']}: {data['beheersing']:.0%} · {status}")
    if beheerst == len(CONCEPTEN):
        st.success("Je hebt alle onderwerpen op dit moment voldoende beheerst. Blijf af en toe herhalen om de kennis vast te houden.")
    else:
        focus = kies_leerfocus()
        if focus:
            st.info(f"Voorgesteld volgende onderwerp: **{CONCEPTEN[focus]['naam']}**")
    st.caption("Een onderwerp telt als beheerst bij minimaal 80% beheersing én minstens drie gemaakte oefenvragen.")

with tabs[1]:
    st.subheader("Instaptoets")
    st.write("De instaptoets brengt in kaart wat je al weet. Je kunt hem in twee delen maken.")
    if not st.session_state.instap_mc_done:
        i = st.session_state.mc_index
        vraag = INSTAPVRAGEN[i]
        st.progress((i + 1) / len(INSTAPVRAGEN), text=f"Meerkeuzevraag {i + 1} van {len(INSTAPVRAGEN)}")
        st.markdown(f"**{vraag['vraag']}**")
        keuze = st.radio("Kies één antwoord:", vraag["opties"], key=f"mc_{i}")
        if st.button("Antwoord controleren", key="mc_check"):
            goed = vraag["opties"].index(keuze) == vraag["goed"]
            st.session_state.mc_antwoorden[i] = goed
            update_beheersing(vraag["concept"], goed, soort="toets")
            registreer_historie(vraag["concept"], goed, vraag["vraag"], "Instaptoets")
            if goed:
                st.success("Helemaal goed!")
            else:
                st.warning("Nog niet juist. " + vraag["uitleg"])
            if i + 1 < len(INSTAPVRAGEN):
                if st.button("Volgende vraag", key=f"mc_next_{i}"):
                    st.session_state.mc_index += 1
                    st.rerun()
            else:
                if st.button("Meerkeuzedeel afronden", key="mc_finish"):
                    st.session_state.instap_mc_done = True
                    st.rerun()
    elif not st.session_state.instap_open_done:
        st.success("Het meerkeuzedeel is afgerond.")
        st.markdown("#### Open vragen")
        st.write("Beantwoord de vragen in je eigen woorden. De beoordeling gebruikt een eenvoudige begrippencheck.")
        for idx, vraag in enumerate(OPEN_VRAGEN):
            antwoord = st.text_area(vraag["vraag"], key=f"open_{idx}", height=90)
            if st.button("Beoordeel antwoord", key=f"open_check_{idx}"):
                score, feedback = beoordeel_open_antwoord(antwoord, vraag["woorden"])
                st.session_state.open_antwoorden[idx] = {"antwoord": antwoord, "score": score, "feedback": feedback}
                data = st.session_state.student_model[vraag["concept"]]
                data["open_aantal"] += 1
                data["open_score"] += score
                update_beheersing(vraag["concept"], score == 2, soort="toets")
                registreer_historie(vraag["concept"], score == 2, vraag["vraag"], "Open instapvraag")
                st.write(f"Score: {score}/2 — {feedback}")
                st.caption(vraag["uitleg"])
        if st.button("Instaptoets afronden", key="open_finish"):
            st.session_state.instap_open_done = True
            st.rerun()
    else:
        st.success("De instaptoets is afgerond.")
        aantal_goed = sum(st.session_state.mc_antwoorden.values())
        st.write(f"Meerkeuze: {aantal_goed} van {len(INSTAPVRAGEN)} goed.")
        st.write("Je kunt nu verder met de persoonlijke leerroute op het tabblad **Leren & oefenen**.")
        if st.button("Instaptoets opnieuw doen"):
            for key in ["instap_mc_done", "instap_open_done", "mc_index", "mc_antwoorden", "open_antwoorden"]:
                st.session_state[key] = {"mc_antwoorden": {}, "open_antwoorden": {}}.get(key, False if "done" in key else 0)
            st.rerun()

with tabs[2]:
    st.subheader("Persoonlijke leerroute")
    focus = kies_leerfocus()
    if focus is None:
        st.success("Alle concepten zijn voldoende beheerst volgens de huidige criteria.")
        st.write("Kies hieronder eventueel zelf een onderwerp om te herhalen.")
        gekozen = st.selectbox("Herhaal een onderwerp", list(CONCEPTEN), format_func=lambda x: CONCEPTEN[x]["naam"])
    else:
        gekozen = focus
        st.info(f"Op basis van je voortgang is **{CONCEPTEN[focus]['naam']}** nu een logisch onderwerp om te oefenen.")
    missend = ontbrekende_voorkennis(gekozen)
    if missend:
        st.warning("Eerst is extra aandacht nodig voor voorkennis: " + ", ".join(CONCEPTEN[x]["naam"] for x in missend))
    st.markdown("#### Uitleg")
    st.write(CONCEPTEN[gekozen]["uitleg"])
    data = st.session_state.student_model[gekozen]
    st.caption(f"Huidige beheersing: {data['beheersing']:.0%} · Goed: {data['oefen_goed']} · Nog lastig: {data['oefen_fout']}")
    st.markdown("#### Oefenvraag")
    if st.session_state.oefen_concept != gekozen or st.session_state.oefen_vraag is None:
        st.session_state.oefen_concept = gekozen
        st.session_state.oefen_vraag = volgende_oefenvraag(gekozen, st.session_state.oefen_niveau)
        st.session_state.oefen_feedback = None
    oefenvraag = st.session_state.oefen_vraag
    st.write(f"**Niveau {oefenvraag['niveau']}**")
    st.markdown(f"**{oefenvraag['vraag']}**")
    antwoord = st.text_input("Jouw antwoord", key=f"practice_answer_{gekozen}_{len(st.session_state.leerhistorie)}")
    if st.button("Controleer oefenantwoord", key="practice_check"):
        goed = controleer_oefenantwoord(gekozen, oefenvraag, antwoord)
        update_beheersing(gekozen, goed)
        registreer_historie(gekozen, goed, oefenvraag["vraag"], "Oefening")
        if goed:
            st.session_state.oefen_feedback = ("goed", "Goed gedaan! " + oefenvraag["uitleg"])
            st.session_state.oefen_niveau = min(3, oefenvraag["niveau"] + 1)
            st.session_state.gerichte_vraag = None
        else:
            maak_foutanalyse(gekozen, oefenvraag["vraag"], antwoord)
            st.session_state.oefen_feedback = ("fout", "Nog niet helemaal. " + AFLEIDERS[gekozen] + " " + oefenvraag["uitleg"])
            st.session_state.oefen_niveau = max(1, oefenvraag["niveau"] - 1)
            st.session_state.gerichte_vraag = {
                "vraag": "Gerichte vervolgcheck: " + oefenvraag["vraag"],
                "concept": gekozen,
                "uitleg": oefenvraag["uitleg"],
            }
        st.rerun()
    if st.session_state.oefen_feedback:
        soort, bericht = st.session_state.oefen_feedback
        if soort == "goed":
            st.success(bericht)
        else:
            st.warning(bericht)
    if st.session_state.gerichte_vraag:
        st.markdown("#### Gerichte vervolgcheck")
        st.write("Denk nog één keer na over hetzelfde concept voordat je verdergaat.")
        vervolg = st.text_input("Wat is volgens jou het belangrijkste idee?", key=f"follow_{gekozen}_{len(st.session_state.leerhistorie)}")
        if st.button("Controleer vervolgcheck", key="follow_check"):
            goed = controleer_oefenantwoord(gekozen, oefenvraag, vervolg)
            if goed:
                st.success("Goed, je hebt het kernidee nu te pakken.")
                st.session_state.gerichte_feedback = "goed"
            else:
                st.info("Bekijk de uitleg nog eens. Je kunt daarna gewoon verder oefenen.")
                st.session_state.gerichte_feedback = "opnieuw"
            st.session_state.gerichte_vraag = None
            st.rerun()
    if st.button("Volgende oefenvraag", key="next_practice"):
        st.session_state.oefen_vraag = volgende_oefenvraag(gekozen, st.session_state.oefen_niveau)
        st.session_state.oefen_feedback = None
        st.rerun()
    with st.expander("Waarom krijg ik dit onderwerp?"):
        st.write("De leerroute kijkt naar je geschatte beheersing en naar benodigde voorkennis. Onderwerpen met lagere beheersing krijgen meestal eerder aandacht.")
        if st.session_state.foutanalyses:
            laatste = st.session_state.foutanalyses[-1]
            st.write(f"Laatste foutanalyse ({CONCEPTEN[laatste['concept']]['naam']}): {laatste['mogelijke_denkfout']}")

with tabs[3]:
    st.subheader("Kennisbank")
    for concept, info in CONCEPTEN.items():
        with st.expander(info["naam"]):
            st.write(info["uitleg"])
            st.markdown("**Belangrijke begrippen:** " + ", ".join(info["kern"]))
            if info["voorkennis"]:
                st.caption("Voorkennis: " + ", ".join(CONCEPTEN[x]["naam"] for x in info["voorkennis"]))
            else:
                st.caption("Geen voorkennis uit deze kennisbank vereist.")

with tabs[4]:
    st.subheader("Leerhistorie en foutanalyse")
    historie = st.session_state.leerhistorie
    if not historie:
        st.info("Je hebt nog geen antwoorden gemaakt. Je resultaten verschijnen hier.")
    else:
        goed = sum(1 for item in historie if item["goed"])
        st.metric("Totaal goed", f"{goed}/{len(historie)}")
        for item in reversed(historie[-30:]):
            icoon = "✅" if item["goed"] else "🔎"
            with st.expander(f"{icoon} {item['tijd']} · {item['concept']} · {item['soort']}"):
                st.write(item["vraag"])
                st.write("Resultaat: " + ("Goed" if item["goed"] else "Nog oefenen"))
    st.markdown("#### Terugkerende aandachtspunten")
    if not st.session_state.foutanalyses:
        st.write("Nog geen foutanalyses beschikbaar.")
    else:
        telling = {}
        for item in st.session_state.foutanalyses:
            telling[item["concept"]] = telling.get(item["concept"], 0) + 1
        for concept, aantal in sorted(telling.items(), key=lambda x: x[1], reverse=True):
            st.write(f"**{CONCEPTEN[concept]['naam']}** — {aantal} fout(en)")
            st.caption(AFLEIDERS[concept])
