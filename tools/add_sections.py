#!/usr/bin/env python3
"""Inject the new content sections into the static MAVA pages (EN / NL / FR).

Adds to the technology page:
  * "Is MAVA right for your project?"  (suitable / not suitable)
  * installation details (indoor vs outdoor, joints, corners, substrates, tools)
  * panel calculator
  * extended FAQ (+ FAQPage structured data)
Adds to the home page:
  * services for professionals block
  * short FAQ teaser linking to the full FAQ

Idempotent: every block is wrapped in <!-- mava:NAME --> markers and replaced on re-run.
Usage:  python3 tools/add_sections.py
"""
import json
import re
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
ARROW = ('<svg class="ico-arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15m-6-6 6 6-6 6" '
         'fill="none" stroke="currentColor" stroke-width="1.5"/></svg>')

# ─────────────────────────────────────────────────────────────────────────────
# Copy
# ─────────────────────────────────────────────────────────────────────────────
T = {
    "en": {
        "tech": "en/technology.html", "home": "en/index.html",
        "tech_url": "../en/technology", "contact_url": "../en/contact", "collections_url": "../en/collections",
        # fit
        "fit_eyebrow": "Honest advice",
        "fit_title": "Is MAVA right for your project?",
        "fit_lead": "Soft stone is a cladding material, not a structural one. Here is where it shines — and where we would recommend something else.",
        "fit_yes_h": "Ideal for",
        "fit_yes": [
            "Feature walls, fireplace walls and TV walls",
            "Columns, curved walls, arches, counters and kitchen islands",
            "Facades and garden walls — renovation without a heavy support structure",
            "Bathrooms and wellness, on a properly waterproofed substrate",
            "Hotels, restaurants, shops and offices",
            "Renovation over existing flat walls — no demolition",
        ],
        "fit_no_h": "Less suitable for",
        "fit_no": [
            ("Floors and stair treads", "The panel is not load-bearing and is not designed for foot traffic or point loads."),
            ("Permanent immersion", "Swimming pool basins, fountains and ponds are not a suitable application."),
            ("Directly behind a cooktop", "Keep a heat-resistant splashback between hob and panel."),
            ("Worktops and high-wear surfaces", "Busy counters with abrasive contact need a protective finish or another material."),
            ("Moving or unstable substrates", "Cracks or movement in the wall can transfer to the panel."),
            ("De-icing salt and aggressive chemicals", "Outdoors near roads, protect the panel with a sealer or keep it out of the splash zone."),
        ],
        "fit_note": "Not sure about your situation? Send us a photo and a short description — we will tell you honestly whether MAVA is the right choice.",
        "fit_cta": "Ask for technical advice",
        # install details
        "det_title": "Installation details",
        "det": [
            ("Indoors", "Flexible tile adhesive class C2 (or C2 S1), applied to wall and panel with a 3–4 mm notched trowel. Press firmly with a rubber roller from the centre outwards."),
            ("Outdoors", "Deformable adhesive class C2 S1, always double bonding. Install between +5 °C and +30 °C, not in rain or in strong direct sun. Optionally finish with a water-repellent impregnating sealer."),
            ("Joints", "Indoors: butt-jointed for a seamless look, or a fine 1 mm joint. Outdoors: leave a 2–3 mm movement joint and fill it with a flexible, colour-matched sealant."),
            ("Corners & edges", "Bend the panel around outside corners for a continuous look without trim. For a crisp edge, mitre the back at 45° and sand lightly."),
            ("Substrates", "Plaster, concrete, plasterboard, cement board and existing flat tiles with good adhesion. The surface must be dry, flat (max. 3 mm over 2 m), dust-free and load-bearing."),
            ("Tools", "Utility knife or scissors, straightedge, notched trowel, rubber roller, sanding block. A circular saw for long, straight cuts — no water-cooled stone saw needed."),
        ],
        "det_note": "These are general guidelines. Always follow the adhesive manufacturer's instructions and our project-specific advice.",
        # calculator
        "calc_eyebrow": "Calculator",
        "calc_title": "How many panels do you need?",
        "calc_lead": "Enter the surface to clad. We add a cutting margin and calculate the number of standard 1200 × 600 mm panels (0.72 m² each).",
        "calc_area": "Surface (m²)",
        "calc_type": "Type of surface",
        "calc_types": [("5", "Straight wall, few openings (+5%)"), ("10", "Wall with doors / windows (+10%)"), ("15", "Columns, curves, many cuts (+15%)")],
        "calc_panels": "panels",
        "calc_order": "m² to order",
        "calc_weight": "kg total weight (approx.)",
        "calc_cta": "Request a quote for this area",
        "calc_note": "Indicative calculation. We confirm the exact quantity in your quote.",
        # faq
        "faq_eyebrow": "FAQ",
        "faq_title": "Frequently asked questions",
        "faq": [
            ("What are MAVA panels made of?", "A mineral base of clay and stone powders, bound with a flexible binder and cured at low temperature. Every texture is moulded from real stone, so you feel the relief — it is not a print."),
            ("What size, thickness and weight are the panels?", "The standard panel is 1200 × 600 mm (0.72 m²), 2–6 mm thick depending on the texture, and weighs about 3–6 kg/m². Other sizes are available on request for projects."),
            ("Can I use MAVA outdoors and on facades?", "Yes. The panels resist frost, UV and moisture and are suitable for facades and garden walls. Outdoors we recommend a C2 S1 adhesive, double bonding and 2–3 mm movement joints."),
            ("Can I install it over existing tiles or plaster?", "Usually yes, as long as the surface is flat, load-bearing and has good adhesion. That saves a lot of demolition in renovations. Send us a photo if you are unsure."),
            ("Is MAVA Surface fire-safe?", "The panels are classified A2-s1, d0 (non-combustible, limited smoke, no burning droplets). Ask us for the Declaration of Performance for your project file."),
            ("Do I need joints between the panels?", "Indoors you can butt-joint the panels for a seamless look. Outdoors, leave 2–3 mm so the material can move, and fill the joint with a flexible sealant."),
            ("Can I use it in a bathroom or shower?", "Bathroom walls, yes — the panels are moisture resistant. For shower walls with constant water spray, install on a waterproofed substrate and finish with a sealer. Not suitable for permanent immersion (pools, fountains)."),
            ("How do I clean and maintain the panels?", "Clean with water, a soft brush or cloth and a mild detergent. No aggressive or abrasive products. Outdoors, occasional cleaning is enough; a water-repellent sealer helps against dirt."),
            ("Can I install the panels myself?", "Handy DIYers can, with standard tile tools. For facades, curved surfaces and larger projects we recommend an experienced installer — we are happy to advise."),
            ("Are the samples really free? How fast is delivery?", "Yes, up to five samples are free. Samples ship within a few working days; project lead times depend on texture and volume — you will find them in your quote."),
        ],
        "faq_more": "More questions?",
        "faq_more_cta": "Contact us",
        # services (home)
        "svc_eyebrow": "Service",
        "svc_title": "More than a <em>panel</em>.",
        "svc": [
            ("For professionals", "Architects, designers and contractors get free sample sets, technical documentation and project pricing for larger volumes."),
            ("Project advice", "We help you choose the texture and think along about substrate, detailing, corners and joints — before the first panel goes up."),
            ("Delivery in the Benelux", "Samples within a few working days. Project volumes delivered to site, with lead times confirmed in your quote."),
        ],
        "svc_cta": "Talk to us about your project",
        "hfaq_title": "Good to know",
        "hfaq_all": "All questions & answers",
    },
    "nl": {
        "tech": "nl/technologie.html", "home": "nl/index.html",
        "tech_url": "../nl/technologie", "contact_url": "../nl/contact", "collections_url": "../nl/collecties",
        "fit_eyebrow": "Eerlijk advies",
        "fit_title": "Is MAVA geschikt voor jouw project?",
        "fit_lead": "Soft stone is een bekledingsmateriaal, geen constructief materiaal. Hier komt het tot zijn recht — en hier raden we iets anders aan.",
        "fit_yes_h": "Ideaal voor",
        "fit_yes": [
            "Accentwanden, haardwanden en tv-wanden",
            "Kolommen, gebogen wanden, bogen, toonbanken en keukeneilanden",
            "Gevels en tuinmuren — renovatie zonder zware draagconstructie",
            "Badkamers en wellness, op een correct waterdichte ondergrond",
            "Hotels, restaurants, winkels en kantoren",
            "Renovatie over bestaande vlakke wanden — zonder breekwerk",
        ],
        "fit_no_h": "Minder geschikt voor",
        "fit_no": [
            ("Vloeren en traptreden", "Het paneel is niet dragend en niet ontworpen voor belopen of puntbelasting."),
            ("Permanente onderdompeling", "Zwembadkuipen, fonteinen en vijvers zijn geen geschikte toepassing."),
            ("Direct achter een kookplaat", "Voorzie een hittebestendige spatwand tussen kookplaat en paneel."),
            ("Werkbladen en sterk belaste oppervlakken", "Drukke toonbanken met schurend contact vragen een beschermlaag of een ander materiaal."),
            ("Bewegende of instabiele ondergronden", "Scheuren of beweging in de wand kunnen zich doorzetten in het paneel."),
            ("Strooizout en agressieve chemicaliën", "Buiten langs de weg: bescherm het paneel met een impregnatie of houd het buiten de spatzone."),
        ],
        "fit_note": "Twijfel je over jouw situatie? Stuur ons een foto en een korte beschrijving — we zeggen je eerlijk of MAVA de juiste keuze is.",
        "fit_cta": "Vraag technisch advies",
        "det_title": "Plaatsing in detail",
        "det": [
            ("Binnen", "Flexibele tegellijm klasse C2 (of C2 S1), aangebracht op wand én paneel met een lijmkam van 3–4 mm. Stevig aandrukken met een rubberen roller, van het midden naar buiten."),
            ("Buiten", "Vervormbare lijm klasse C2 S1, altijd dubbel verlijmen. Plaatsen tussen +5 °C en +30 °C, niet bij regen of in fel direct zonlicht. Eventueel afwerken met een waterafstotende impregnatie."),
            ("Voegen", "Binnen: strak tegen elkaar voor een naadloze look, of een fijne voeg van 1 mm. Buiten: laat een bewegingsvoeg van 2–3 mm en vul die met een flexibele kit in een passende kleur."),
            ("Hoeken & randen", "Buig het paneel rond buitenhoeken voor een doorlopend beeld zonder hoekprofiel. Voor een strakke rand schuur je de achterkant in verstek (45°)."),
            ("Ondergronden", "Pleister, beton, gipsplaat, cementplaat en bestaande vlakke tegels met goede hechting. De ondergrond moet droog, vlak (max. 3 mm over 2 m), stofvrij en draagkrachtig zijn."),
            ("Gereedschap", "Cutter of schaar, liniaal, lijmkam, rubberen roller, schuurblok. Een cirkelzaag voor lange rechte sneden — geen watergekoelde steenzaag nodig."),
        ],
        "det_note": "Dit zijn algemene richtlijnen. Volg altijd de instructies van de lijmfabrikant en ons projectspecifiek advies.",
        "calc_eyebrow": "Calculator",
        "calc_title": "Hoeveel panelen heb je nodig?",
        "calc_lead": "Vul de te bekleden oppervlakte in. We tellen snijverlies bij en berekenen het aantal standaardpanelen van 1200 × 600 mm (0,72 m² per stuk).",
        "calc_area": "Oppervlakte (m²)",
        "calc_type": "Soort oppervlak",
        "calc_types": [("5", "Rechte wand, weinig openingen (+5%)"), ("10", "Wand met deuren / ramen (+10%)"), ("15", "Kolommen, rondingen, veel sneden (+15%)")],
        "calc_panels": "panelen",
        "calc_order": "m² te bestellen",
        "calc_weight": "kg totaalgewicht (ca.)",
        "calc_cta": "Vraag een offerte voor deze oppervlakte",
        "calc_note": "Indicatieve berekening. De exacte hoeveelheid bevestigen we in je offerte.",
        "faq_eyebrow": "FAQ",
        "faq_title": "Veelgestelde vragen",
        "faq": [
            ("Waaruit bestaan MAVA-panelen?", "Een minerale basis van klei- en steenpoeders, gebonden met een flexibel bindmiddel en uitgehard op lage temperatuur. Elke textuur is afgegoten van echte steen: je voelt het reliëf — het is geen print."),
            ("Welk formaat, welke dikte en welk gewicht hebben de panelen?", "Het standaardpaneel is 1200 × 600 mm (0,72 m²), 2–6 mm dik afhankelijk van de textuur, en weegt ca. 3–6 kg/m². Andere formaten zijn voor projecten op aanvraag mogelijk."),
            ("Kan ik MAVA buiten en op gevels gebruiken?", "Ja. De panelen zijn bestand tegen vorst, uv en vocht en geschikt voor gevels en tuinmuren. Buiten raden we een C2 S1-lijm, dubbele verlijming en bewegingsvoegen van 2–3 mm aan."),
            ("Kan ik over bestaande tegels of pleister plaatsen?", "Meestal wel, zolang de ondergrond vlak en draagkrachtig is en goed hecht. Dat bespaart bij renovaties veel breekwerk. Stuur ons een foto als je twijfelt."),
            ("Is MAVA Surface brandveilig?", "De panelen zijn geklasseerd A2-s1, d0 (onbrandbaar, beperkte rook, geen brandende druppels). Vraag de prestatieverklaring (DoP) op voor je projectdossier."),
            ("Moet ik voegen laten tussen de panelen?", "Binnen kun je de panelen strak tegen elkaar plaatsen voor een naadloze look. Buiten laat je 2–3 mm zodat het materiaal kan werken, en vul je de voeg met een flexibele kit."),
            ("Kan ik het in een badkamer of douche gebruiken?", "Badkamerwanden: ja, de panelen zijn vochtbestendig. Voor douchewanden met constant spatwater plaats je op een waterdichte ondergrond en werk je af met een impregnatie. Niet geschikt voor permanente onderdompeling (zwembaden, fonteinen)."),
            ("Hoe reinig en onderhoud ik de panelen?", "Met water, een zachte borstel of doek en een mild schoonmaakmiddel. Geen agressieve of schurende producten. Buiten volstaat af en toe reinigen; een waterafstotende impregnatie helpt tegen vuil."),
            ("Kan ik de panelen zelf plaatsen?", "Handige doe-het-zelvers kunnen dat, met standaard tegelgereedschap. Voor gevels, gebogen oppervlakken en grotere projecten raden we een ervaren plaatser aan — we adviseren je graag."),
            ("Zijn de stalen echt gratis? Hoe snel wordt er geleverd?", "Ja, tot vijf stalen zijn gratis. Stalen worden binnen enkele werkdagen verstuurd; levertermijnen voor projecten hangen af van textuur en volume — je vindt ze in je offerte."),
        ],
        "faq_more": "Nog vragen?",
        "faq_more_cta": "Neem contact op",
        "svc_eyebrow": "Service",
        "svc_title": "Meer dan een <em>paneel</em>.",
        "svc": [
            ("Voor professionals", "Architecten, ontwerpers en aannemers krijgen gratis stalensets, technische documentatie en projectprijzen voor grotere volumes."),
            ("Projectadvies", "We helpen je de textuur kiezen en denken mee over ondergrond, detaillering, hoeken en voegen — nog voor het eerste paneel aan de wand hangt."),
            ("Levering in de Benelux", "Stalen binnen enkele werkdagen. Projectvolumes geleverd op de werf, met levertermijnen bevestigd in je offerte."),
        ],
        "svc_cta": "Bespreek je project met ons",
        "hfaq_title": "Goed om te weten",
        "hfaq_all": "Alle vragen & antwoorden",
    },
    "fr": {
        "tech": "fr/technologie.html", "home": "fr/index.html",
        "tech_url": "../fr/technologie", "contact_url": "../fr/contact", "collections_url": "../fr/collections",
        "fit_eyebrow": "Conseil honnête",
        "fit_title": "MAVA convient-il à votre projet ?",
        "fit_lead": "La pierre souple est un matériau de revêtement, pas un matériau structurel. Voici où elle excelle — et où nous vous conseillerions autre chose.",
        "fit_yes_h": "Idéal pour",
        "fit_yes": [
            "Murs d’accent, murs de cheminée et murs TV",
            "Colonnes, murs courbes, arches, comptoirs et îlots de cuisine",
            "Façades et murs de jardin — rénovation sans lourde ossature",
            "Salles de bains et wellness, sur un support correctement étanchéifié",
            "Hôtels, restaurants, commerces et bureaux",
            "Rénovation sur murs plans existants — sans démolition",
        ],
        "fit_no_h": "Moins adapté pour",
        "fit_no": [
            ("Sols et marches d’escalier", "Le panneau n’est pas porteur et n’est pas conçu pour le passage ni les charges ponctuelles."),
            ("Immersion permanente", "Bassins de piscine, fontaines et étangs ne sont pas une application adaptée."),
            ("Directement derrière une plaque de cuisson", "Prévoyez une crédence résistante à la chaleur entre la plaque et le panneau."),
            ("Plans de travail et surfaces très sollicitées", "Les comptoirs fréquentés avec frottement nécessitent une couche de protection ou un autre matériau."),
            ("Supports instables ou en mouvement", "Les fissures ou mouvements du mur peuvent se transmettre au panneau."),
            ("Sels de déneigement et produits chimiques agressifs", "À l’extérieur, près d’une route, protégez le panneau avec un hydrofuge ou gardez-le hors de la zone d’éclaboussures."),
        ],
        "fit_note": "Un doute sur votre situation ? Envoyez-nous une photo et une courte description — nous vous dirons honnêtement si MAVA est le bon choix.",
        "fit_cta": "Demander un conseil technique",
        "det_title": "La pose en détail",
        "det": [
            ("Intérieur", "Colle à carrelage flexible de classe C2 (ou C2 S1), appliquée sur le mur et sur le panneau avec un peigne de 3–4 mm. Maroufler fermement au rouleau en caoutchouc, du centre vers les bords."),
            ("Extérieur", "Colle déformable de classe C2 S1, toujours en double encollage. Poser entre +5 °C et +30 °C, pas sous la pluie ni en plein soleil. Finition optionnelle avec un hydrofuge d’imprégnation."),
            ("Joints", "Intérieur : bord à bord pour un rendu sans joint, ou un joint fin de 1 mm. Extérieur : laissez un joint de dilatation de 2–3 mm, rempli d’un mastic flexible de teinte assortie."),
            ("Angles & bords", "Pliez le panneau autour des angles sortants pour un rendu continu sans profilé. Pour une arête nette, poncez l’arrière en onglet (45°)."),
            ("Supports", "Enduit, béton, plaque de plâtre, panneau de ciment et carrelage existant plan avec bonne adhérence. Le support doit être sec, plan (max. 3 mm sur 2 m), propre et porteur."),
            ("Outils", "Cutter ou ciseaux, règle, peigne à colle, rouleau en caoutchouc, cale à poncer. Une scie circulaire pour les longues coupes droites — pas besoin de scie à eau."),
        ],
        "det_note": "Ce sont des recommandations générales. Suivez toujours les instructions du fabricant de colle et nos conseils propres à votre projet.",
        "calc_eyebrow": "Calculateur",
        "calc_title": "Combien de panneaux vous faut-il ?",
        "calc_lead": "Indiquez la surface à revêtir. Nous ajoutons une marge de découpe et calculons le nombre de panneaux standard de 1200 × 600 mm (0,72 m² chacun).",
        "calc_area": "Surface (m²)",
        "calc_type": "Type de surface",
        "calc_types": [("5", "Mur droit, peu d’ouvertures (+5 %)"), ("10", "Mur avec portes / fenêtres (+10 %)"), ("15", "Colonnes, courbes, nombreuses découpes (+15 %)")],
        "calc_panels": "panneaux",
        "calc_order": "m² à commander",
        "calc_weight": "kg de poids total (env.)",
        "calc_cta": "Demander un devis pour cette surface",
        "calc_note": "Calcul indicatif. Nous confirmons la quantité exacte dans votre devis.",
        "faq_eyebrow": "FAQ",
        "faq_title": "Questions fréquentes",
        "faq": [
            ("De quoi sont faits les panneaux MAVA ?", "D’une base minérale de poudres d’argile et de pierre, liée par un liant flexible et durcie à basse température. Chaque texture est moulée sur une vraie pierre : vous sentez le relief — ce n’est pas une impression."),
            ("Quels sont le format, l’épaisseur et le poids des panneaux ?", "Le panneau standard mesure 1200 × 600 mm (0,72 m²), 2–6 mm d’épaisseur selon la texture, pour environ 3–6 kg/m². D’autres formats sont possibles sur demande pour les projets."),
            ("Puis-je utiliser MAVA à l’extérieur et en façade ?", "Oui. Les panneaux résistent au gel, aux UV et à l’humidité et conviennent aux façades et murs de jardin. À l’extérieur, nous recommandons une colle C2 S1, un double encollage et des joints de 2–3 mm."),
            ("Puis-je poser sur du carrelage ou de l’enduit existant ?", "Généralement oui, si le support est plan, porteur et offre une bonne adhérence. Cela évite beaucoup de démolition en rénovation. Envoyez-nous une photo en cas de doute."),
            ("MAVA Surface est-il sûr en cas d’incendie ?", "Les panneaux sont classés A2-s1, d0 (incombustible, fumée limitée, pas de gouttelettes enflammées). Demandez la déclaration de performance (DoP) pour votre dossier."),
            ("Faut-il des joints entre les panneaux ?", "À l’intérieur, vous pouvez poser bord à bord pour un rendu continu. À l’extérieur, laissez 2–3 mm pour que le matériau puisse travailler, et remplissez le joint d’un mastic flexible."),
            ("Puis-je l’utiliser dans une salle de bains ou une douche ?", "Murs de salle de bains : oui, les panneaux résistent à l’humidité. Pour les murs de douche exposés en permanence aux projections, posez sur un support étanchéifié et appliquez un hydrofuge. Ne convient pas à l’immersion permanente (piscines, fontaines)."),
            ("Comment nettoyer et entretenir les panneaux ?", "À l’eau, avec une brosse douce ou un chiffon et un détergent doux. Pas de produits agressifs ni abrasifs. À l’extérieur, un nettoyage occasionnel suffit ; un hydrofuge aide contre l’encrassement."),
            ("Puis-je poser les panneaux moi-même ?", "Les bricoleurs avertis le peuvent, avec l’outillage standard du carreleur. Pour les façades, les surfaces courbes et les grands projets, nous recommandons un poseur expérimenté — nous vous conseillons volontiers."),
            ("Les échantillons sont-ils vraiment gratuits ? Quels délais ?", "Oui, jusqu’à cinq échantillons sont gratuits. Ils partent en quelques jours ouvrables ; les délais des projets dépendent de la texture et du volume — ils figurent dans votre devis."),
        ],
        "faq_more": "D’autres questions ?",
        "faq_more_cta": "Contactez-nous",
        "svc_eyebrow": "Service",
        "svc_title": "Plus qu’un <em>panneau</em>.",
        "svc": [
            ("Pour les professionnels", "Architectes, designers et entrepreneurs reçoivent des jeux d’échantillons gratuits, la documentation technique et des prix projet pour les volumes importants."),
            ("Conseil projet", "Nous vous aidons à choisir la texture et réfléchissons avec vous au support, aux détails, aux angles et aux joints — avant la pose du premier panneau."),
            ("Livraison au Benelux", "Échantillons en quelques jours ouvrables. Volumes projet livrés sur chantier, avec délais confirmés dans votre devis."),
        ],
        "svc_cta": "Parlez-nous de votre projet",
        "hfaq_title": "Bon à savoir",
        "hfaq_all": "Toutes les questions & réponses",
    },
}


# ─────────────────────────────────────────────────────────────────────────────
# Templates
# ─────────────────────────────────────────────────────────────────────────────
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fit_section(t):
    yes = "".join(f"<li>{esc(x)}</li>" for x in t["fit_yes"])
    no = "".join(f"<li><strong>{esc(h)}</strong><span>{esc(p)}</span></li>" for h, p in t["fit_no"])
    return f'''<section class="fit wrap" id="suitability">
  <div class="section-head"><div><p class="eyebrow reveal">{t["fit_eyebrow"]}</p><h2 class="display reveal">{t["fit_title"]}</h2></div><p class="section-head__text reveal">{t["fit_lead"]}</p></div>
  <div class="fit-grid">
    <div class="fit-col fit-col--yes reveal"><h3 class="h3">{t["fit_yes_h"]}</h3><ul class="ticks">{yes}</ul></div>
    <div class="fit-col fit-col--no reveal"><h3 class="h3">{t["fit_no_h"]}</h3><ul class="crosses">{no}</ul></div>
  </div>
  <p class="fit-note reveal">{t["fit_note"]} <a class="link-arrow" href="{t["contact_url"]}?topic=advice">{t["fit_cta"]} {ARROW}</a></p>
</section>'''


def details_block(t):
    cards = "".join(f'<div class="detail reveal"><h3>{esc(h)}</h3><p>{esc(p)}</p></div>' for h, p in t["det"])
    return f'''<div class="install-details">
      <h3 class="h3 reveal">{t["det_title"]}</h3>
      <div class="details-grid">{cards}</div>
      <p class="details-note reveal">{t["det_note"]}</p>
    </div>'''


def calc_section(t):
    opts = "".join(f'<option value="{v}"{" selected" if v == "10" else ""}>{esc(l)}</option>' for v, l in t["calc_types"])
    return f'''<section class="calc wrap" id="calculator">
  <div class="calc-copy">
    <p class="eyebrow reveal">{t["calc_eyebrow"]}</p>
    <h2 class="display reveal">{t["calc_title"]}</h2>
    <p class="lead reveal">{t["calc_lead"]}</p>
  </div>
  <form class="calc-box reveal" data-calc data-contact="{t["contact_url"]}" onsubmit="return false">
    <label>{t["calc_area"]}<input name="area" type="number" min="0" step="0.5" inputmode="decimal" value="20"></label>
    <label>{t["calc_type"]}<select name="waste">{opts}</select></label>
    <div class="calc-out" aria-live="polite">
      <div><strong data-calc-panels>31</strong><span>{t["calc_panels"]}</span></div>
      <div><strong data-calc-m2>22.3</strong><span>{t["calc_order"]}</span></div>
      <div><strong data-calc-kg>±100</strong><span>{t["calc_weight"]}</span></div>
    </div>
    <a class="btn btn--solid" data-calc-cta href="{t["contact_url"]}">{t["calc_cta"]} {ARROW}</a>
    <p class="calc-note">{t["calc_note"]}</p>
  </form>
</section>'''


def faq_section(t):
    items = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in t["faq"])
    return f'''<section class="faq-full wrap" id="faq">
  <div class="faq-full__head">
    <p class="eyebrow reveal">{t["faq_eyebrow"]}</p>
    <h2 class="display reveal">{t["faq_title"]}</h2>
    <p class="reveal">{t["faq_more"]} <a class="link-arrow" href="{t["contact_url"]}">{t["faq_more_cta"]} {ARROW}</a></p>
  </div>
  <div class="faq reveal">{items}</div>
</section>'''


def faq_jsonld(t):
    data = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]],
    }
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"


ICONS = [
    # ruler / pro
    '<svg class="b-ico" viewBox="0 0 34 34" aria-hidden="true"><path d="M4 24 24 4l6 6-20 20z M9 19l3 3 M13 15l2 2 M17 11l3 3 M21 7l2 2" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>',
    # speech / advice
    '<svg class="b-ico" viewBox="0 0 34 34" aria-hidden="true"><path d="M5 7h24v15H14l-6 5v-5H5z M11 13h12 M11 17h8" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>',
    # truck / delivery
    '<svg class="b-ico" viewBox="0 0 34 34" aria-hidden="true"><path d="M3 9h18v13H3z M21 13h6l4 5v4H21 M8 25a2.5 2.5 0 1 0 0 .1 M26 25a2.5 2.5 0 1 0 0 .1" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>',
]


def services_section(t):
    cards = "".join(f'<div class="svc reveal" style="--d:{i*0.08:.2f}s">{ICONS[i]}<h3>{esc(h)}</h3><p>{esc(p)}</p></div>'
                    for i, (h, p) in enumerate(t["svc"]))
    faq = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in [t["faq"][i] for i in (2, 3, 4, 6)])
    return f'''<section class="services wrap">
  <div class="section-head"><div><p class="eyebrow reveal">{t["svc_eyebrow"]}</p><h2 class="display reveal">{t["svc_title"]}</h2></div><a class="link-arrow reveal" href="{t["contact_url"]}">{t["svc_cta"]} {ARROW}</a></div>
  <div class="svc-grid">{cards}</div>
  <div class="home-faq">
    <h3 class="h3 reveal">{t["hfaq_title"]}</h3>
    <div class="faq reveal">{faq}</div>
    <a class="link-arrow reveal" href="{t["tech_url"]}#faq">{t["hfaq_all"]} {ARROW}</a>
  </div>
</section>'''


# ─────────────────────────────────────────────────────────────────────────────
# Injection helpers
# ─────────────────────────────────────────────────────────────────────────────
def put(html, name, block, anchor, before=True):
    """Insert block (wrapped in markers) before/after anchor; replace if already present."""
    start, end = f"<!-- mava:{name} -->", f"<!-- /mava:{name} -->"
    wrapped = f"{start}\n{block}\n{end}\n"
    if start in html:
        return re.sub(re.escape(start) + r".*?" + re.escape(end) + r"\n?", lambda _: wrapped, html, flags=re.S)
    if html.count(anchor) != 1:
        raise SystemExit(f"anchor for {name!r} not unique/found: {anchor[:60]!r}")
    return html.replace(anchor, wrapped + anchor if before else anchor + "\n" + wrapped)


def main():
    for lang, t in T.items():
        # technology page
        p = SRC / t["tech"]
        h = p.read_text(encoding="utf-8")
        h = put(h, "fit", fit_section(t), '<section class="install install--page" id="installation">')
        # details go inside the install section, right after the steps list
        m = re.search(r'(<section class="install install--page" id="installation">.*?</ol>)', h, re.S)
        h = put(h, "details", details_block(t), m.group(1), before=False)
        h = put(h, "calc", calc_section(t), '<section class="maint wrap">')
        h = put(h, "faq", faq_section(t), '<section class="cta-band">')
        h = put(h, "faq-ld", faq_jsonld(t), "</head>")
        p.write_text(h, encoding="utf-8")

        # home page
        p = SRC / t["home"]
        h = p.read_text(encoding="utf-8")
        h = put(h, "services", services_section(t), '<section class="cta-band">')
        p.write_text(h, encoding="utf-8")
        print("updated", t["tech"], t["home"])


if __name__ == "__main__":
    main()
