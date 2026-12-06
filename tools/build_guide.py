#!/usr/bin/env python3
"""Build the DIY installation guide pages (EN / NL / FR) from the technology page template.

Creates en/installation-guide.html, nl/plaatsingsgids.html, fr/guide-de-pose.html,
links them from the technology + home pages and adds them to sitemap.xml.
Re-runnable.  Usage:  python3 tools/build_guide.py
Then (optional) python3 tools/make_pdfs.py  → assets/docs/*.pdf
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARROW = ('<svg class="ico-arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15m-6-6 6 6-6 6" '
         'fill="none" stroke="currentColor" stroke-width="1.5"/></svg>')
SLUG = {"en": "installation-guide", "nl": "plaatsingsgids", "fr": "guide-de-pose"}
TECH = {"en": "technology", "nl": "technologie", "fr": "technologie"}

G = {
    "en": {
        "title": "Install MAVA yourself: step-by-step guide | MAVA Surface",
        "desc": "How to install flexible soft stone panels yourself: shopping list, tools, step-by-step instructions, corners, columns, outdoor and bathroom tips.",
        "eyebrow": "Installation guide",
        "h1": "Install it <em>yourself</em>.",
        "lead": "With standard tile tools and a free afternoon, a handy DIYer can clad a feature wall in MAVA. This guide takes you from shopping list to the last joint.",
        "pdf": "Download PDF", "print": "Print",
        "facts": [("Level", "Handy DIYer"), ("Time", "± 1 day for 10 m²"), ("Persons", "1–2"), ("Special tools", "None")],
        "need_h": "What you need",
        "mat_h": "Materials",
        "mat": ["MAVA panels — use the calculator for the quantity (+5–15% cutting margin)",
                "Flexible tile adhesive C2 (indoors) or deformable C2 S1 (outdoors) — approx. 4–5 kg per m² with double bonding",
                "Primer suited to your substrate (on porous or very smooth surfaces)",
                "Flexible sealant in a matching colour for joints and connections",
                "Optional: water-repellent impregnating sealer (outdoors, bathrooms)"],
        "tools_h": "Tools",
        "tools": ["Utility knife with spare blades, or strong scissors", "Long straightedge or aluminium level, tape measure, pencil",
                  "Notched trowel 3–4 mm and a smoothing trowel", "Rubber roller (wallpaper or tile roller)",
                  "Fine sanding block (grit 120)", "Bucket and mixing paddle", "Optional: circular saw or jigsaw for long cuts, heat gun for tight curves"],
        "steps_h": "Step by step",
        "steps": [
            ("Check the wall", "The wall must be dry, clean, load-bearing and flat — max. 3 mm deviation over 2 m. Fill holes, sand bumps, remove loose paint. Test old paint by sticking tape on it and tearing it off: if paint comes off, sand it down."),
            ("Acclimatise the panels", "Store the panels flat for 24 hours in the room where you will install them. Do not install below +5 °C or above +30 °C."),
            ("Plan the layout", "Lay the panels out on the floor and mix panels from different boxes for a natural look. Start in the most visible corner and draw a level reference line on the wall."),
            ("Prime if needed", "Porous surfaces (plaster, plasterboard, aerated concrete) and very smooth surfaces (tiles, gloss paint) need a primer. Let it dry according to the label."),
            ("Cut to size", "Measure, mark on the back and cut with a utility knife along a straightedge. Score a few times and snap, or cut straight through. Lightly sand cut edges."),
            ("Apply adhesive to wall and panel", "Comb the adhesive onto the wall with the notched trowel, and spread a thin layer on the back of the panel (double bonding). Work in areas of about 1 m² so the adhesive does not skin over."),
            ("Place and roll", "Position the panel against your reference line and press it down with the rubber roller, from the centre outwards, so no air remains. Clean adhesive off the face immediately with a damp sponge."),
            ("Next panel & joints", "Indoors, butt the next panel tightly or leave a 1 mm joint. Outdoors, leave 2–3 mm. Keep checking that you stay level."),
            ("Finish", "After 24 hours, fill joints and edges with a flexible sealant. Outdoors and in bathrooms, optionally apply a water-repellent impregnating sealer after 48–72 hours."),
        ],
        "special_h": "Special situations",
        "special": [
            ("Outside corners", "Bend the panel around the corner for a continuous texture without a profile. Pre-bend it gently by hand before applying adhesive."),
            ("Inside corners", "Butt the panels into the corner and finish the joint with a fine bead of flexible sealant."),
            ("Columns & curves", "Wrap the panel around the column in one piece. For tight radii, warm the back gently with a heat gun so it bends more easily. Hold in place with tape until the adhesive grips."),
            ("Sockets & switches", "Switch off the power. Mark the box position on the back of the panel, cut out with a utility knife and refit the cover over the panel."),
            ("Windows & doors", "Measure the reveal, cut the panel to width and bend it around the edge into the reveal — no corner trim needed."),
            ("Facades & outdoors", "Use C2 S1 adhesive, always double bonding, 2–3 mm joints. Do not work in rain, frost or strong sun. For large facades, ask for our project advice."),
            ("Bathroom", "On walls with water spray, first apply a waterproofing membrane (tanking), then bond the panels and finish with a sealer. Not for permanent immersion."),
        ],
        "mistakes_h": "Avoid these mistakes",
        "mistakes": ["Bonding only the wall or only the panel — always bond both", "Working on a dusty or damp wall", "Installing in frost, rain or full sun",
                     "Leaving adhesive on the face until it dries", "No joints outdoors — the material needs room to move", "Using aggressive cleaning products on the surface"],
        "pro_h": "When to call a professional?",
        "pro_p": "For facades above ground-floor height, large projects, uneven walls or tricky detailing we recommend an experienced installer. Contact us — we are happy to advise and think along.",
        "pro_cta": "Ask for advice",
        "note": "This guide gives general recommendations. Always follow the adhesive manufacturer's instructions. When in doubt about your situation, contact us before you start.",
        "doc_label": "Installation guide",
    },
    "nl": {
        "title": "MAVA zelf plaatsen: stap-voor-stapgids | MAVA Surface",
        "desc": "Zo plaats je flexibele soft-stonepanelen zelf: boodschappenlijst, gereedschap, stap-voor-stapinstructies, hoeken, kolommen, tips voor buiten en de badkamer.",
        "eyebrow": "Plaatsingsgids",
        "h1": "Zelf <em>plaatsen</em>.",
        "lead": "Met standaard tegelgereedschap en een vrije namiddag bekleedt een handige doe-het-zelver een accentwand met MAVA. Deze gids neemt je mee van boodschappenlijst tot de laatste voeg.",
        "pdf": "Download pdf", "print": "Afdrukken",
        "facts": [("Niveau", "Handige doe-het-zelver"), ("Tijd", "± 1 dag voor 10 m²"), ("Personen", "1–2"), ("Speciaal gereedschap", "Geen")],
        "need_h": "Wat heb je nodig",
        "mat_h": "Materiaal",
        "mat": ["MAVA-panelen — bereken de hoeveelheid met de calculator (+5–15% snijverlies)",
                "Flexibele tegellijm C2 (binnen) of vervormbare C2 S1 (buiten) — ca. 4–5 kg per m² bij dubbele verlijming",
                "Primer afgestemd op je ondergrond (op poreuze of zeer gladde oppervlakken)",
                "Flexibele kit in een passende kleur voor voegen en aansluitingen",
                "Optioneel: waterafstotende impregnatie (buiten, badkamers)"],
        "tools_h": "Gereedschap",
        "tools": ["Cutter met reservemesjes, of een stevige schaar", "Lange rei of aluminium waterpas, rolmeter, potlood",
                  "Lijmkam 3–4 mm en een gladde spaan", "Rubberen roller (behang- of tegelroller)",
                  "Fijn schuurblok (korrel 120)", "Emmer en mengstaaf", "Optioneel: cirkel- of decoupeerzaag voor lange sneden, föhn/heteluchtpistool voor krappe bochten"],
        "steps_h": "Stap voor stap",
        "steps": [
            ("Controleer de wand", "De wand moet droog, schoon, draagkrachtig en vlak zijn — max. 3 mm afwijking over 2 m. Vul gaten op, schuur oneffenheden weg, verwijder loszittende verf. Test oude verf door er tape op te plakken en af te trekken: komt er verf mee, schuur ze dan weg."),
            ("Laat de panelen acclimatiseren", "Bewaar de panelen 24 uur plat in de ruimte waar je ze plaatst. Niet plaatsen onder +5 °C of boven +30 °C."),
            ("Plan de indeling", "Leg de panelen op de vloer en meng panelen uit verschillende dozen voor een natuurlijk beeld. Begin in de meest zichtbare hoek en teken een waterpaslijn als referentie op de wand."),
            ("Primer indien nodig", "Poreuze ondergronden (pleister, gipsplaat, cellenbeton) en zeer gladde ondergronden (tegels, glanzende verf) vragen een primer. Laat drogen volgens het etiket."),
            ("Op maat snijden", "Meet, teken af op de achterkant en snijd met een cutter langs een rei. Een paar keer insnijden en breken, of in één keer doorsnijden. Schuur snijranden licht na."),
            ("Lijm op wand én paneel", "Kam de lijm met de lijmkam op de wand en strijk een dunne laag op de achterkant van het paneel (dubbele verlijming). Werk per zone van ca. 1 m² zodat de lijm geen vel vormt."),
            ("Plaatsen en aanrollen", "Zet het paneel tegen je referentielijn en rol het met de rubberen roller aan, van het midden naar buiten, zodat er geen lucht achterblijft. Verwijder lijm op de zichtzijde meteen met een vochtige spons."),
            ("Volgend paneel & voegen", "Binnen plaats je het volgende paneel strak ertegen of met een voeg van 1 mm. Buiten laat je 2–3 mm. Controleer regelmatig of je waterpas blijft."),
            ("Afwerken", "Vul na 24 uur voegen en randen met een flexibele kit. Buiten en in badkamers kun je na 48–72 uur een waterafstotende impregnatie aanbrengen."),
        ],
        "special_h": "Bijzondere situaties",
        "special": [
            ("Buitenhoeken", "Buig het paneel rond de hoek voor een doorlopende textuur zonder profiel. Buig het voor het verlijmen voorzichtig voor met de hand."),
            ("Binnenhoeken", "Plaats de panelen strak in de hoek en werk de voeg af met een fijne rups flexibele kit."),
            ("Kolommen & rondingen", "Wikkel het paneel in één stuk rond de kolom. Bij krappe stralen verwarm je de achterkant licht met een heteluchtpistool zodat het makkelijker buigt. Zet vast met tape tot de lijm pakt."),
            ("Stopcontacten & schakelaars", "Schakel de stroom uit. Teken de doos af op de achterkant van het paneel, snijd uit met een cutter en plaats het afdekplaatje over het paneel terug."),
            ("Ramen & deuren", "Meet de dagkant, snijd het paneel op breedte en buig het over de rand in de dagkant — geen hoekprofiel nodig."),
            ("Gevels & buiten", "Gebruik C2 S1-lijm, altijd dubbel verlijmen, voegen van 2–3 mm. Niet werken bij regen, vorst of fel zonlicht. Voor grote gevels vraag je ons projectadvies."),
            ("Badkamer", "Breng op wanden met spatwater eerst een waterdichtingsmembraan aan, verlijm daarna de panelen en werk af met een impregnatie. Niet voor permanente onderdompeling."),
        ],
        "mistakes_h": "Vermijd deze fouten",
        "mistakes": ["Alleen de wand of alleen het paneel verlijmen — altijd beide", "Werken op een stoffige of vochtige wand", "Plaatsen bij vorst, regen of in volle zon",
                     "Lijm op de zichtzijde laten opdrogen", "Buiten geen voegen laten — het materiaal moet kunnen werken", "Agressieve schoonmaakmiddelen op het oppervlak gebruiken"],
        "pro_h": "Wanneer een vakman inschakelen?",
        "pro_p": "Voor gevels hoger dan de gelijkvloerse verdieping, grote projecten, oneffen wanden of lastige detaillering raden we een ervaren plaatser aan. Neem contact op — we adviseren je graag en denken mee.",
        "pro_cta": "Vraag advies",
        "note": "Deze gids geeft algemene aanbevelingen. Volg altijd de instructies van de lijmfabrikant. Twijfel je over jouw situatie? Neem contact op voor je begint.",
        "doc_label": "Plaatsingsgids",
    },
    "fr": {
        "title": "Poser MAVA soi-même : guide étape par étape | MAVA Surface",
        "desc": "Comment poser soi-même des panneaux de pierre souple : liste d’achats, outils, instructions étape par étape, angles, colonnes, conseils extérieur et salle de bains.",
        "eyebrow": "Guide de pose",
        "h1": "Posez-le <em>vous-même</em>.",
        "lead": "Avec l’outillage standard du carreleur et un après-midi libre, un bricoleur averti habille un mur d’accent en MAVA. Ce guide vous accompagne de la liste d’achats au dernier joint.",
        "pdf": "Télécharger le PDF", "print": "Imprimer",
        "facts": [("Niveau", "Bricoleur averti"), ("Durée", "± 1 jour pour 10 m²"), ("Personnes", "1–2"), ("Outils spéciaux", "Aucun")],
        "need_h": "Ce qu’il vous faut",
        "mat_h": "Matériaux",
        "mat": ["Panneaux MAVA — calculez la quantité avec le calculateur (+5–15 % de marge de découpe)",
                "Colle à carrelage flexible C2 (intérieur) ou déformable C2 S1 (extérieur) — env. 4–5 kg par m² en double encollage",
                "Primaire adapté à votre support (sur surfaces poreuses ou très lisses)",
                "Mastic flexible de teinte assortie pour les joints et raccords",
                "En option : hydrofuge d’imprégnation (extérieur, salles de bains)"],
        "tools_h": "Outils",
        "tools": ["Cutter avec lames de rechange, ou ciseaux robustes", "Longue règle ou niveau en aluminium, mètre, crayon",
                  "Peigne à colle 3–4 mm et platoir lisse", "Rouleau en caoutchouc (rouleau à papier peint ou à carrelage)",
                  "Cale à poncer fine (grain 120)", "Seau et malaxeur", "En option : scie circulaire ou sauteuse pour les longues coupes, décapeur thermique pour les courbes serrées"],
        "steps_h": "Étape par étape",
        "steps": [
            ("Vérifiez le mur", "Le mur doit être sec, propre, porteur et plan — max. 3 mm d’écart sur 2 m. Rebouchez les trous, poncez les bosses, retirez la peinture écaillée. Testez l’ancienne peinture avec un ruban adhésif : si la peinture s’arrache, poncez-la."),
            ("Acclimatez les panneaux", "Stockez les panneaux à plat pendant 24 heures dans la pièce de pose. Ne posez pas en dessous de +5 °C ni au-dessus de +30 °C."),
            ("Planifiez le calepinage", "Disposez les panneaux au sol et mélangez des panneaux de cartons différents pour un rendu naturel. Commencez dans l’angle le plus visible et tracez une ligne de niveau de référence sur le mur."),
            ("Appliquez un primaire si nécessaire", "Les supports poreux (enduit, plaque de plâtre, béton cellulaire) et très lisses (carrelage, peinture brillante) nécessitent un primaire. Laissez sécher selon l’étiquette."),
            ("Découpez à dimension", "Mesurez, tracez au dos et coupez au cutter le long d’une règle. Incisez plusieurs fois puis cassez, ou coupez d’un trait. Poncez légèrement les chants coupés."),
            ("Encollez le mur et le panneau", "Peignez la colle sur le mur avec le peigne et étalez une fine couche au dos du panneau (double encollage). Travaillez par zones d’environ 1 m² pour éviter que la colle ne croûte."),
            ("Posez et marouflez", "Placez le panneau contre votre ligne de référence et marouflez-le au rouleau, du centre vers les bords, pour chasser l’air. Retirez aussitôt la colle sur la face visible avec une éponge humide."),
            ("Panneau suivant & joints", "À l’intérieur, posez le panneau suivant bord à bord ou avec un joint de 1 mm. À l’extérieur, laissez 2–3 mm. Vérifiez régulièrement le niveau."),
            ("Finition", "Après 24 heures, remplissez joints et bords de mastic flexible. À l’extérieur et en salle de bains, appliquez si souhaité un hydrofuge après 48–72 heures."),
        ],
        "special_h": "Situations particulières",
        "special": [
            ("Angles sortants", "Pliez le panneau autour de l’angle pour une texture continue sans profilé. Pré-pliez-le doucement à la main avant l’encollage."),
            ("Angles rentrants", "Posez les panneaux bord à bord dans l’angle et finissez le joint par un fin cordon de mastic flexible."),
            ("Colonnes & courbes", "Enroulez le panneau autour de la colonne d’une seule pièce. Pour les rayons serrés, chauffez légèrement le dos au décapeur thermique pour qu’il plie plus facilement. Maintenez avec du ruban adhésif jusqu’à la prise."),
            ("Prises & interrupteurs", "Coupez le courant. Reportez la position du boîtier au dos du panneau, découpez au cutter et remontez la plaque par-dessus le panneau."),
            ("Fenêtres & portes", "Mesurez l’embrasure, coupez le panneau à largeur et pliez-le sur l’arête dans l’embrasure — sans profilé d’angle."),
            ("Façades & extérieur", "Utilisez une colle C2 S1, toujours en double encollage, joints de 2–3 mm. Ne travaillez pas sous la pluie, par gel ou en plein soleil. Pour les grandes façades, demandez notre conseil projet."),
            ("Salle de bains", "Sur les murs exposés aux projections, appliquez d’abord une membrane d’étanchéité, collez ensuite les panneaux et finissez avec un hydrofuge. Pas pour l’immersion permanente."),
        ],
        "mistakes_h": "Évitez ces erreurs",
        "mistakes": ["Encoller seulement le mur ou seulement le panneau — toujours les deux", "Travailler sur un mur poussiéreux ou humide", "Poser par gel, pluie ou en plein soleil",
                     "Laisser sécher la colle sur la face visible", "Pas de joints à l’extérieur — le matériau doit pouvoir travailler", "Utiliser des produits d’entretien agressifs sur la surface"],
        "pro_h": "Quand faire appel à un professionnel ?",
        "pro_p": "Pour les façades au-delà du rez-de-chaussée, les grands projets, les murs irréguliers ou les détails délicats, nous recommandons un poseur expérimenté. Contactez-nous — nous vous conseillons volontiers.",
        "pro_cta": "Demander conseil",
        "note": "Ce guide donne des recommandations générales. Suivez toujours les instructions du fabricant de colle. En cas de doute sur votre situation, contactez-nous avant de commencer.",
        "doc_label": "Guide de pose",
    },
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main_html(lang, g):
    facts = "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in g["facts"])
    mat = "".join(f"<li>{esc(x)}</li>" for x in g["mat"])
    tools = "".join(f"<li>{esc(x)}</li>" for x in g["tools"])
    steps = "".join(f'<li class="gstep reveal"><span class="step__n">{i:02d}</span><div><h3>{esc(h)}</h3><p>{esc(p)}</p></div></li>'
                    for i, (h, p) in enumerate(g["steps"], 1))
    special = "".join(f'<div class="detail reveal"><h3>{esc(h)}</h3><p>{esc(p)}</p></div>' for h, p in g["special"])
    mistakes = "".join(f"<li><span>{esc(x)}</span></li>" for x in g["mistakes"])
    return f'''<main id="main" class="guide">
<section class="page-head wrap">
  <p class="eyebrow reveal">{g["eyebrow"]}</p>
  <h1 class="display reveal">{g["h1"]}</h1>
  <p class="lead reveal">{g["lead"]}</p>
  <div class="btn-row guide-actions reveal">
    <a class="btn btn--solid" href="../assets/docs/mava-{SLUG[lang]}-{lang}.pdf" download>{g["pdf"]} {ARROW}</a>
    <button type="button" class="btn btn--ghost" onclick="window.print()">{g["print"]}</button>
  </div>
  <dl class="guide-facts reveal">{facts}</dl>
</section>
<section class="wrap guide-need">
  <h2 class="display reveal">{g["need_h"]}</h2>
  <div class="fit-grid">
    <div class="reveal"><h3 class="h3">{g["mat_h"]}</h3><ul class="ticks">{mat}</ul></div>
    <div class="reveal"><h3 class="h3">{g["tools_h"]}</h3><ul class="ticks">{tools}</ul></div>
  </div>
</section>
<section class="wrap guide-steps">
  <h2 class="display reveal">{g["steps_h"]}</h2>
  <ol class="gsteps">{steps}</ol>
</section>
<section class="wrap guide-special">
  <h2 class="display reveal">{g["special_h"]}</h2>
  <div class="details-grid">{special}</div>
</section>
<section class="wrap guide-end">
  <div class="reveal"><h2 class="h3">{g["mistakes_h"]}</h2><ul class="crosses">{mistakes}</ul></div>
  <div class="reveal guide-pro"><h2 class="h3">{g["pro_h"]}</h2><p>{g["pro_p"]}</p>
    <a class="btn btn--solid" href="../{lang}/contact?topic=advice">{g["pro_cta"]} {ARROW}</a>
    <p class="details-note">{g["note"]}</p></div>
</section>
</main>'''


def build(lang, g):
    tech = (ROOT / lang / f"{TECH[lang]}.html").read_text(encoding="utf-8")
    h = re.sub(r"<main id=\"main\">.*?</main>", lambda _: main_html(lang, g), tech, flags=re.S)
    h = re.sub(r"\n?<!-- mava:faq-ld -->.*?<!-- /mava:faq-ld -->\n?", "\n", h, flags=re.S)
    # head
    h = re.sub(r"<title>.*?</title>", f"<title>{esc(g['title'])}</title>", h)
    h = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', lambda m: m.group(1) + esc(g["desc"]), h)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(g["title"]), h)
    h = h.replace('data-page="technology"', 'data-page="guide"')
    # canonical / hreflang / language switchers → guide slugs (nav links stay on technology)
    for l in ("en", "nl", "fr"):
        h = h.replace(f"https://mavasurface.com/{l}/{TECH[l]}\"", f"https://mavasurface.com/{l}/{SLUG[l]}\"")
        h = re.sub(rf'href="\.\./{l}/{TECH[l]}"(\s+lang="{l}")', rf'href="../{l}/{SLUG[l]}"\1', h)
    h = h.replace(' aria-current="page"', "")
    (ROOT / lang / f"{SLUG[lang]}.html").write_text(h, encoding="utf-8")


def link_everywhere():
    for lang, g in G.items():
        url = f"../{lang}/{SLUG[lang]}"
        # technology page: documentation list → guide + PDF
        p = ROOT / lang / f"{TECH[lang]}.html"
        h = p.read_text(encoding="utf-8")
        h = re.sub(r'(<li><span>(?:Installation guidelines|Plaatsingsrichtlijnen|Guide de pose)</span><a href=")[^"]*(">)[^<]*',
                   lambda m: m.group(1) + url + m.group(2) + esc(g["doc_label"]) + " ", h)
        p.write_text(h, encoding="utf-8")
        # home: "full installation guidelines" link → guide
        p = ROOT / lang / "index.html"
        h = p.read_text(encoding="utf-8")
        h = h.replace(f'href="../{lang}/{TECH[lang]}#installation"', f'href="{url}"')
        p.write_text(h, encoding="utf-8")
    # sitemap
    p = ROOT / "sitemap.xml"
    s = p.read_text(encoding="utf-8")
    if SLUG["en"] not in s:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="https://mavasurface.com/{l}/{SLUG[l]}"/>' for l in G)
        add = "".join(f"<url><loc>https://mavasurface.com/{l}/{SLUG[l]}</loc>{alts if 'xhtml' in s else ''}</url>\n" for l in G)
        s = s.replace("</urlset>", add + "</urlset>")
        p.write_text(s, encoding="utf-8")


if __name__ == "__main__":
    for lang, g in G.items():
        build(lang, g)
        print("built", lang, SLUG[lang])
    link_everywhere()
