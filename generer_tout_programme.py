import json
from pathlib import Path

DOSSIER = Path(__file__).parent

# ==============================================================================
# PROGRAMME OFFICIEL EXHAUSTIF DE LA 6ÈME À LA TERMINALE (TOUTES MATIÈRES)
# ==============================================================================
PROGRAMME_EXHAUSTIF = {
    "catalogue_6eme.json": {
        "classe": "6ème (Cycle 3)",
        "matieres": {
            "📐 Mathématiques": [
                ("Ch. 1 : Nombres entiers et décimaux (ordre, comparaison, repérage)", [
                    ("Une usine produit 18 750 pièces le lundi et 23 485 le mardi. Combien de pièces produit-elle au total ?", "Pour additionner, on aligne les rangs.", ["42 235", "41 235", "42 135", "43 235"], "42 235", "18 750 + 23 485 = 42 235 pièces."),
                    ("Range dans l'ordre croissant : 4,52 ; 4,509 ; 4,6 ; 4,09.", "On compare d'abord les dixièmes, puis les centièmes.", ["4,09 < 4,509 < 4,52 < 4,6", "4,509 < 4,52 < 4,09 < 4,6", "4,6 < 4,52 < 4,509 < 4,09", "4,09 < 4,52 < 4,509 < 4,6"], "4,09 < 4,509 < 4,52 < 4,6", "En complétant par des zéros : 4,090 < 4,509 < 4,520 < 4,600.")
                ]),
                ("Ch. 2 : Additions, soustractions et multiplications", [
                    ("Un magasin commande 48 cartons de 36 cahiers. Combien de cahiers reçoit-il ?", "48 × 36 = 48 × (30 + 6).", ["1 728", "1 628", "1 738", "1 828"], "1 728", "48 × 30 + 48 × 6 = 1 440 + 288 = 1 728 cahiers."),
                    ("Un entrepôt a 85 000 kg de stock et expédie 27 850 kg. Combien reste-t-il ?", "On soustrait la quantité sortie.", ["57 150 kg", "58 150 kg", "57 250 kg", "67 150 kg"], "57 150 kg", "85 000 - 27 850 = 57 150 kg.")
                ]),
                ("Ch. 3 : Division euclidienne et division décimale", [
                    ("On répartit équitablement 2 376 bouteilles entre 24 équipes. Combien chaque équipe reçoit-elle ?", "Le quotient donne la part de chacun.", ["99", "89", "96", "108"], "99", "2 376 ÷ 24 = 99 bouteilles."),
                    ("Dans une division euclidienne par 7, quel est le plus grand reste possible ?", "Le reste est toujours strictement inférieur au diviseur.", ["6", "7", "5", "8"], "6", "Le reste doit être < 7, donc le maximum est 6.")
                ]),
                ("Ch. 4 : Fractions (partage, quotient, fractions égales)", [
                    ("Une réserve contient 240 L d'eau. On utilise les 3/8. Combien de litres utilise-t-on ?", "On divise par 8 puis on multiplie par 3.", ["90 L", "80 L", "100 L", "120 L"], "90 L", "240 ÷ 8 = 30 ; 30 × 3 = 90 L."),
                    ("Quelle fraction est égale à 3/4 ?", "On multiplie numérateur et dénominateur par le même nombre.", ["15/20", "12/20", "9/16", "6/10"], "15/20", "3 × 5 = 15 et 4 × 5 = 20, donc 3/4 = 15/20.")
                ]),
                ("Ch. 5 : Proportionnalité et pourcentages", [
                    ("Pour 6 personnes, il faut 450 g de farine. Combien en faut-il pour 10 personnes ?", "Calcule d'abord pour 1 personne.", ["750 g", "600 g", "700 g", "900 g"], "750 g", "450 ÷ 6 = 75 g/pers ; 75 × 10 = 750 g."),
                    ("Un manteau coûte 80 €. Il est soldé à -25 %. Quel est le montant de la réduction ?", "25 % = un quart.", ["20 €", "25 €", "15 €", "60 €"], "20 €", "80 × 25 / 100 = 20 €.")
                ]),
                ("Ch. 6 : Gestion de données (tableaux, graphiques, diagrammes)", [
                    ("Dans un tableau d'effectifs, 12 élèves font du foot, 8 du basket et 10 de la natation. Quel est l'effectif total ?", "On additionne tous les effectifs.", ["30 élèves", "20 élèves", "28 élèves", "32 élèves"], "30 élèves", "12 + 8 + 10 = 30 élèves.")
                ]),
                ("Ch. 7 : Droites perpendiculaires, parallèles et médiatrice", [
                    ("Si deux droites sont perpendiculaires à une même troisième droite, comment sont-elles entre elles ?", "Propriété fondamentale de 6ème.", ["Parallèles", "Perpendiculaires", "Sécantes en un point", "Confondues"], "Parallèles", "Deux droites perpendiculaires à une même droite sont parallèles entre elles.")
                ]),
                ("Ch. 8 : Cercles, triangles et quadrilatères usuels", [
                    ("Un cercle a un rayon de 4,5 cm. Quel est son diamètre ?", "Diamètre = 2 × Rayon.", ["9 cm", "4,5 cm", "2,25 cm", "18 cm"], "9 cm", "2 × 4,5 = 9 cm.")
                ]),
                ("Ch. 9 : Angles et symétrie axiale", [
                    ("Un angle mesure 125°. Quelle est sa nature ?", "Entre 90° et 180° : angle obtus.", ["Obtus", "Aigu", "Droit", "Plat"], "Obtus", "90° < 125° < 180°, c'est un angle obtus.")
                ]),
                ("Ch. 10 : Périmètres, aires et volumes (pavé droit)", [
                    ("Un terrain rectangulaire mesure 42 m sur 25 m. Quel est son périmètre ?", "P = 2 × (L + l).", ["134 m", "67 m", "1 050 m", "124 m"], "134 m", "2 × (42 + 25) = 134 m."),
                    ("Un pavé droit mesure 5 cm de long, 4 cm de large et 3 cm de haut. Quel est son volume ?", "V = L × l × h.", ["60 cm³", "12 cm³", "20 cm³", "47 cm³"], "60 cm³", "5 × 4 × 3 = 60 cm³.")
                ])
            ],
            "⚗️ Physique-Chimie": [
                ("Ch. 1 : États physiques de la matière et changements d'état", [
                    ("Un glaçon de 150 g fond entièrement dans un récipient fermé. Quelle est la masse d'eau liquide obtenue ?", "Conservation de la masse lors d'un changement d'état.", ["150 g", "100 g", "0 g", "160 g"], "150 g", "La fusion conserve la masse : 150 g.")
                ]),
                ("Ch. 2 : Mélanges homogènes, hétérogènes et séparation", [
                    ("Quelle technique permet de séparer du sable mélangé à de l'eau ?", "Le sable est insoluble.", ["La filtration", "La fusion", "La combustion", "La dissolution"], "La filtration", "Le filtre retient le sable solide et laisse passer l'eau.")
                ]),
                ("Ch. 3 : Masse, volume et mesures", [
                    ("Une éprouvette passe de 45 mL à 68 mL quand on immerge un caillou. Quel est le volume du caillou ?", "V = V_final - V_initial.", ["23 mL", "13 mL", "45 mL", "113 mL"], "23 mL", "68 - 45 = 23 mL (soit 23 cm³).")
                ]),
                ("Ch. 4 : Électricité et circuits simples", [
                    ("Dans un circuit en série, si on dévisse une des deux lampes, que se passe-t-il ?", "Une seule boucle de courant.", ["Les deux lampes s'éteignent", "L'autre brille plus fort", "Rien ne change", "La pile chauffe"], "Les deux lampes s'éteignent", "Le circuit est ouvert : le courant ne circule plus.")
                ]),
                ("Ch. 5 : Mouvement, vitesse et sources d'énergie", [
                    ("Un cycliste parcourt 30 km en 2 heures. Quelle est sa vitesse moyenne ?", "v = d / t.", ["15 km/h", "60 km/h", "30 km/h", "20 km/h"], "15 km/h", "30 ÷ 2 = 15 km/h.")
                ])
            ],
            "📚 Français & Philosophie": [
                ("Ch. 1 : Classes grammaticales (nom, verbe, adjectif, pronom)", [
                    ("Dans « Ce vieux château domine la vallée », quelle est la classe grammaticale de « vieux » ?", "Il qualifie le nom château.", ["Adjectif qualificatif", "Adverbe", "Préposition", "Pronom"], "Adjectif qualificatif", "« Vieux » est un adjectif qualificatif épithète du nom « château ».")
                ]),
                ("Ch. 2 : Fonctions grammaticales (sujet, COD, COI, attribut)", [
                    ("Dans « Les élèves écoutent attentivement le professeur », quelle est la fonction de « le professeur » ?", "Écoutent QUI ?", ["COD", "COI", "Sujet", "Attribut du sujet"], "COD", "Relié directement au verbe sans préposition, c'est un COD.")
                ]),
                ("Ch. 3 : Conjugaison (présent, futur, imparfait, passé simple)", [
                    ("Conjugue « finir » au passé simple à la 3e personne du pluriel :", "Terminaison en -irent.", ["Ils finirent", "Ils finissaient", "Ils finiront", "Ils ont fini"], "Ils finirent", "Au passé simple : ils finirent.")
                ]),
                ("Ch. 4 : Contes, récits d'aventures et mythologie", [
                    ("Dans l'Odyssée d'Homère, quel héros met dix ans à rejoindre son île d'Ithaque après la guerre de Troie ?", "Héros grec célèbre par sa ruse.", ["Ulysse", "Achille", "Hercule", "Thésée"], "Ulysse", "Ulysse est le héros de l'Odyssée d'Homère.")
                ])
            ],
            "🌍 Histoire-Géographie & EMC": [
                ("Histoire — Ch. 1 : Les débuts de l'humanité et l'écriture", [
                    ("Où l'écriture cunéiforme a-t-elle été inventée vers 3300 av. J.-C. ?", "Entre le Tigre et l'Euphrate.", ["En Mésopotamie", "En Gaule", "En Grèce", "En Italie"], "En Mésopotamie", "L'écriture naît en Mésopotamie vers 3300 av. J.-C.")
                ]),
                ("Histoire — Ch. 2 : Le monde des cités grecques et Rome", [
                    ("À Athènes au Ve siècle av. J.-C., qui pouvait participer à l'Ecclésia et voter les lois ?", "Une minorité d'habitants.", ["Uniquement les citoyens athéniens hommes", "Tous les habitants sans exception", "Les femmes et les métèques", "Les esclaves affranchis"], "Uniquement les citoyens athéniens hommes", "Seuls les hommes nés de parents athéniens étaient citoyens.")
                ]),
                ("Géographie — Ch. 3 : Habiter une métropole", [
                    ("Comment appelle-t-on le quartier d'affaires moderne d'une grande métropole mondiale ?", "Sigle anglais de 3 lettres.", ["Un CBD (Central Business District)", "Un bidonville", "Une zone rurale", "Un polder"], "Un CBD (Central Business District)", "Le CBD concentre gratte-ciel, banques et sièges sociaux.")
                ]),
                ("Géographie — Ch. 4 : Habiter les espaces ruraux et les littoraux", [
                    ("Quelle activité économique entraîne souvent des conflits d'usage sur les littoraux touristiques ?", "Aménagement des côtes.", ["La construction de stations balnéaires et ports de plaisance", "La culture du blé", "L'exploitation minière", "La sylviculture"], "La construction de stations balnéaires et ports de plaisance", "Le tourisme littoral entre parfois en concurrence avec la pêche et la protection de l'environnement.")
                ]),
                ("EMC — Ch. 5 : Le collégien, le droit à l'éducation et la laïcité", [
                    ("Que garantit la Charte de la laïcité à l'école publique en France ?", "Liberté de conscience et neutralité.", ["La liberté de conscience et l'égalité de tous les élèves", "L'obligation d'avoir une religion", "L'interdiction d'étudier l'histoire", "La sélection selon l'origine"], "La liberté de conscience et l'égalité de tous les élèves", "La laïcité garantit à chacun la liberté de croire ou de ne pas croire dans le respect de la neutralité de l'école publique.")
                ])
            ],
            "🧬 SVT": [
                ("Ch. 1 : La cellule, unité du vivant", [
                    ("Quel élément permet de distinguer au microscope une cellule végétale d'une cellule animale ?", "Enveloppe rigide externe.", ["La paroi pectocellulosique (et les chloroplastes)", "Le noyau", "La membrane plasmique", "Le cytoplasme"], "La paroi pectocellulosique (et les chloroplastes)", "Les cellules végétales possèdent une paroi rigide autour de leur membrane.")
                ]),
                ("Ch. 2 : Biodiversité et classification du vivant", [
                    ("Sur quel critère les scientifiques classent-ils aujourd'hui les êtres vivants en groupes emboîtés ?", "Classification phylogénétique.", ["Les attributs (caractères) qu'ils partagent", "Leur lieu de vie uniquement", "Leur taille", "Leur régime alimentaire"], "Les attributs (caractères) qu'ils partagent", "On regroupe les espèces selon leurs caractères partagés (ex : vertèbres, poils, plumes).")
                ]),
                ("Ch. 3 : La planète Terre, environnement et matière organique", [
                    ("Quels êtres vivants transforment la matière organique morte (feuilles, bois) en matière minérale dans le sol ?", "Rôle essentiel dans le recyclage.", ["Les décomposeurs (vers de terre, champignons, bactéries)", "Les grands carnivores", "Les poissons", "Les oiseaux migrateurs"], "Les décomposeurs (vers de terre, champignons, bactéries)", "Les décomposeurs recyclent la matière organique en sels minéraux.")
                ])
            ],
            "💻 Technologie & NSI": [
                ("Ch. 1 : Objets techniques, fonctions et matériaux", [
                    ("À quelle famille de matériaux appartient l'aluminium utilisé pour fabriquer un cadre de vélo léger ?", "Bon conducteur et recyclable.", ["Les matériaux métalliques", "Les matériaux organiques", "Les céramiques", "Les composites"], "Les matériaux métalliques", "L'aluminium est un métal léger et résistant à la corrosion.")
                ])
            ],
            "🇬🇧 Langues Vivantes": [
                ("Ch. 1 : Se présenter, la famille et l'auxiliaire BE", [
                    ("Complète correctement : « My sister ___ twelve years old. »", "3e personne du singulier.", ["is", "are", "am", "have"], "is", "En anglais, on utilise BE pour l'âge : She is 12.")
                ])
            ],
            "📈 SES (Lycée)": [
                ("Découverte : Le budget et les besoins économiques", [
                    ("Comment appelle-t-on une dépense obligatoire chaque mois comme le loyer ou l'électricité ?", "Dépense régulière.", ["Une charge fixe", "Un revenu exceptionnel", "Une épargne", "Un bénéfice"], "Une charge fixe", "Les charges fixes reviennent chaque mois pour un montant prévisible.")
                ])
            ]
        }
    }
}

def generer_tous_les_catalogues():
    # Crée catalogue_6eme.json complet
    for nom_fichier, contenu in PROGRAMME_EXHAUSTIF.items():
        chemin = DOSSIER / nom_fichier
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(contenu, f, ensure_ascii=False, indent=2)
        print(f"✅ Fichier généré : {chemin.name}")

if __name__ == "__main__":
    generer_tous_les_catalogues()
