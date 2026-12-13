# Manche « tir » (D'où vient le tir ?), moitié A : fiches aux positions paires de sorted(fiches).
# Usage (depuis la racine du dépôt) : python3 data/jeu/gen_tir_a.py   ->  data/jeu/lots/tir_a.json
# Chaque entrée : une critique d'une fiche, anonymisée par substitutions minimales (texte d'origine sinon).
import json, os, random, re, sys, collections, unicodedata
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from commun import charger

GR = 'Gauche radicale (LFI, extrême gauche)'
G = 'Gauche (PS, écologistes, PCF)'
C = 'Centre et gouvernement'
D = 'Droite (LR et alliés)'
ED = 'Extrême droite (RN, Reconquête)'
E = 'Économistes et think tanks'
J = 'Juristes et institutions'
S = 'Syndicats, patronat, associations'
FAM = [GR, G, C, D, ED, E, J, S]
PROCHE = {GR: [G, S], G: [GR, C, S], C: [D, G, J], D: [C, ED], ED: [D, C, GR],
          E: [J, C, S], J: [E, C, S], S: [G, GR, E]}

# La mesure visée, courte (le candidat est ajouté automatiquement).
CTX = {
 'arthaud-124-1': "Baisser le temps de travail sans perte de salaire",
 'arthaud-126-1': "Régulariser tous les sans-papiers",
 'arthaud-311-5': "Smic à 2 200 € et salaires indexés sur l'inflation",
 'asselineau-144-2': "Baisser de 50 % les charges patronales des PME",
 'asselineau-144-4': "Baisser la TVA et finir la « double taxation » des carburants",
 'attal-321-1': "Taxer les produits chinois vendus à perte",
 'attal-321-11': "Moins dépendre de la Chine (terres rares, médicaments)",
 'attal-321-2': "Aucun impôt en plus et 150 Md€ d'économies",
 'attal-321-4': "Remplacer le Code du travail par une « Constitution du travail » de 50 pages",
 'attal-321-8': "Former 200 000 professionnels de la petite enfance d'ici 2030",
 'atteindre-l-egalite-salariale-1': "Lutter contre le temps partiel contraint",
 'batho-119-1': "Retirer tout de suite les pesticides cancérigènes et perturbateurs endocriniens",
 'batho-327-1': "Une nouvelle boussole : empreinte écologique et indice de santé sociale",
 'becht-109-1': "Supprimer la moitié des 400 000 normes",
 'bertrand-65-1': "Repousser l'âge légal de la retraite",
 'bertrand-65-6': "15 % de salariés actionnaires et plus de salariés dans les conseils d'administration",
 'branco-153-1': "Rétablir l'ISF",
 'branco-337-1': "Élire le gouverneur de la Banque de France et rétablir le circuit du Trésor",
 'branco-337-3': "Plus de droits de succession pour 90 % des foyers, taux confiscatoire au-delà de 100 M€",
 'construire-la-securite-sociale-integrale-1': "Le « 100 % Sécu » : rembourser à 100 % les soins prescrits",
 'defendre-l-espace-comme-bien-commun-de-l-humanite-1': "Un traité pour que personne ne s'approprie l'espace et ses ressources",
 'dupontaignan-129-1': "Supprimer le droit du sol par référendum",
 'dupontaignan-133-1': "Sortir du commandement intégré de l'OTAN",
 'dupontaignan-344-3': "Diviser par deux les normes et supprimer les ZFE",
 'dupontaignan-344-5': "Défiscaliser les heures supplémentaires au-delà de 1 607 h par an",
 'dupontaignan-344-7': "Supprimer la directive sur les travailleurs détachés",
 'eradiquer-la-pauvrete-1': "Une garantie d'autonomie : aucun revenu sous le seuil de pauvreté",
 'etablir-la-garantie-d-emploi-1': "Une garantie d'emploi pour les chômeurs de longue durée",
 'faire-la-revolution-fiscale-1': "Un impôt sur le revenu à 14 tranches",
 'glucksmann-19-1': "Smic à 1 700 € net",
 'glucksmann-20-1': "200 Md€ d'investissements publics sur le quinquennat",
 'glucksmann-23-1': "Augmenter le salaire de tous les enseignants sur 5 ans",
 'glucksmann-24-1': "Rééquilibrer la taxation du travail, du capital et de l'héritage",
 'glucksmann-290-1': "Des prix planchers pour le revenu des agriculteurs",
 'glucksmann-290-11': "Plus de défense commerciale et des « mesures miroirs »",
 'glucksmann-290-2': "Smic à 1 600 € net en deux ans",
 'glucksmann-290-4': "Abroger la réforme des retraites de 2023",
 'glucksmann-290-6': "Un effort fiscal ciblé sur les très hauts patrimoines",
 'glucksmann-290-8': "Aider les salariés à reprendre leur entreprise en Scop",
 'glucksmann-300-13': "Un service civique universel et obligatoire de dix mois",
 'investir-pour-lancer-la-bifurcation-de-notre-economie-1': "Un grand plan d'investissements écologiques et sociaux",
 'kazib-149-1': "Smic à 2 000 € net et salaires indexés sur l'inflation",
 'kazib-149-3': "Exproprier les logements vides, geler les loyers",
 'l-egalite-des-populations-par-la-democratie-et-les-services-publics-1': "Des transports et services publics partout, y compris à la campagne",
 'la-bifurcation-ecologique-pour-une-societe-de-l-harmonie-1': "Inscrire la « règle verte » dans la Constitution",
 'labib-385-2': "Aucun revenu sous 2 000 € net",
 'lalanne-161-1': "Sortir de l'Union européenne et revenir au franc",
 'lalanne-163-1': "Abroger les lois Pleven, Gayssot et Avia",
 'les-outre-mer-avant-postes-de-la-planification-ecologique-1': "Des Outre-mer 100 % renouvelables et autosuffisants",
 'lisnard-75-2': "Un contrat de travail unique qui fusionne CDI et CDD",
 'lisnard-80-1': "Libre choix de l'école et chèque-éducation",
 'mikolajczak-387-2': "Des conditions aux aides publiques aux entreprises",
 'philippe-176-1': "Un « état d'urgence narco » dans les zones les plus touchées",
 'philippe-176-3': "Saisir l'argent des trafiquants, amendes plus fortes pour les consommateurs",
 'philippe-176-5': "Prélever les amendes impayées sur les aides sociales",
 'philippe-176-7': "Contre les casseurs, les mêmes mesures que contre le terrorisme",
 'philippe-177-2': "Des peines de prison courtes dès la première infraction",
 'philippe-177-4': "30 000 places de prison pour les peines courtes",
 'philippe-2-1': "Supprimer 250 000 postes de fonctionnaires",
 'philippe-5-1': "Une allocation familiale de 350 € dès le premier enfant",
 'philippe-7-1': "Diviser par deux l'immigration légale",
 'philippot-137-2': "Mettre fin aux accords de libre-échange",
 'philippot-137-4': "Économiser 20 Md€ par an grâce au Frexit",
 'philippot-140-1': "Le référendum d'initiative citoyenne (RIC) sur tout sujet",
 'polony-158-1': "Dans la commande publique, acheter aux agriculteurs français",
 'polony-160-1': "Augmenter de 20 à 30 % le salaire des enseignants",
 'qualifier-tout-le-monde-1': "Plus de classes et de lycées professionnels publics",
 'refonder-et-ouvrir-l-enseignement-superieur-1': "Démanteler Parcoursup, accès sans sélection à la fac",
 'reindustrialiser-et-relocaliser-pour-assurer-notre-independance-1': "Relocaliser les productions essentielles",
 'retablir-une-assurance-chomage-protectrice-1': "Annuler les réformes récentes de l'assurance chômage",
 'retailleau-29-1': "« Zéro cotisation » sur les heures au-delà de 1 623 h par an",
 'retailleau-30-11': "Un Code du travail qui ne s'applique qu'à défaut d'accord d'entreprise",
 'retailleau-30-3': "Un compte social unique, aides plafonnées à 70 % du Smic",
 'retailleau-30-5': "Retraite possible dès 63 ans, taux plein garanti à 65 ans",
 'retailleau-30-7': "Remplacer le RSA par un « revenu d'incitation à l'activité »",
 'retailleau-30-9': "Durcir l'assurance chômage (offres refusées, ruptures conventionnelles)",
 'reussir-la-renovation-energetique-1': "Isoler au moins 700 000 logements par an",
 'rn-1-1': "Fin de l'« immigration de peuplement » et du regroupement familial",
 'rn-1-3': "Réserver les aides sociales aux Français",
 'rn-1-5': "Retirer le titre de séjour à l'étranger sans travail depuis un an",
 'rn-1-7': "Supprimer le droit du sol",
 'rn-12-2': "Arrêter les éoliennes et démanteler les parcs existants",
 'rn-2': "Éradiquer les idéologies islamistes et leurs réseaux",
 'rn-3-1': "Rétablir les peines planchers",
 'rn-3-3': "Une présomption de légitime défense pour les policiers et gendarmes",
 'rn-3-5': "Inscrire les harceleurs de rue au fichier des délinquants sexuels",
 'rn-3-7': "Une perpétuité réelle",
 'rn-7-1': "Un chèque-formation de 200 à 300 € par mois pour les apprentis",
 'rn-7-3': "Pas d'impôt sur les sociétés pour les entrepreneurs de moins de 30 ans",
 'rn-cb-1': "140 Md€ d'économies nettes d'ici 2032",
 'rn-cb-4': "Fin des subventions aux renouvelables et moratoire",
 'rn-x7-2': "Préférence nationale et immigration soumises à référendum",
 'roussel-175-1': "Recruter 500 000 personnes dans les services publics",
 'roussel-45-1': "Conditionner les exonérations de cotisations patronales",
 'roussel-46-1': "Abroger la réforme de 2023 et revenir à la retraite à 60 ans",
 'roussel-48-1': "Relocaliser grâce aux marchés publics",
 'roussel-50-1': "Régulariser les travailleurs sans papiers",
 'roussel-52-1': "Une 6e République avec proportionnelle intégrale et RIC",
 'tondelier-361-7': "Une nouvelle étape de réduction du temps de travail",
 'tondelier-86-1': "Retour immédiat à 62 ans, puis viser 60 ans",
 'villepin-191-1': "Une règle pluriannuelle des déficits contrôlée par le Conseil constitutionnel",
 'villepin-192-1': "Un prix du carbone en France et, si possible, dans le monde",
 'zemmour-35-1': "Quotas d'immigration et droit du sol restreint",
 'zemmour-36-1': "Des peines planchers automatiques pour les récidivistes",
 'zemmour-42-1': "L'uniforme à l'école et la fin du collège unique",
}

L = []
def Q(f, k, fam, niv, titre, expl, subs=(), kids=False, rep=0, excl=(), dis=None):
    L.append(dict(f=f, k=k, fam=fam, niv=niv, titre=titre, expl=expl, subs=subs, kids=kids, rep=rep, excl=excl, dis=dis))

MONT = "Institut Montaigne, think tank libéral"
IFRAP = "Fondation iFRAP, think tank libéral"
CRIT = '[Le critique]'

Q('arthaud-124-1', 1, E, 2, IFRAP,
  "Ce think tank libéral juge que les 35 heures ont peu créé d'emplois. Il préfère que chaque branche négocie, plutôt qu'un ordre de l'État.",
  subs=[("L'iFRAP préfère", "[Le critique] préfère")])
Q('arthaud-126-1', 0, D, 2, "Bruno Retailleau, président de LR",
  "Le patron de LR fait de la maîtrise de l'immigration son grand combat. Régulariser tout le monde, c'est l'exact opposé de sa ligne.")
Q('arthaud-126-1', 2, G, 3, "Olivier Faure, Premier secrétaire du PS",
  "Même à gauche, on ne suit pas jusqu'au bout : le patron du PS veut régulariser les travailleurs, pas tout le monde. Arthaud, elle, ne fait pas dans la demi-mesure.", rep=1)
Q('arthaud-311-5', 0, C, 2, "Marc Ferracci, député Renaissance",
  "Ce député du camp présidentiel visait l'indexation proposée par LFI en 2023. Trois adjectifs, zéro nuance : la campagne commence toujours tôt.")
Q('arthaud-311-5', 1, ED, 3, "Victor Catteau, député RN",
  "Piège : ce député RN reconnaissait l'urgence du pouvoir d'achat, mais pas au point d'indexer les salaires. On peut défendre les salaires et craindre l'inflation.")
Q('asselineau-144-2', 1, E, 2, "Antoine Bozio (IPP) et Etienne Wasmer (Sciences Po), économistes, pour France Stratégie",
  "Deux économistes chargés d'évaluer les baisses de cotisations. Leur verdict : ça marche près du Smic, beaucoup moins au-dessus.")
Q('asselineau-144-4', 0, C, 3, "Le ministère de l'Économie et des Finances (2020)",
  "Bercy répondait à une question sur la « double taxation » des carburants : le droit européen ferme la porte. Ça tombe bien pour l'UPR, qui veut justement sortir de l'UE.")
Q('attal-321-1', 0, E, 2, "Philippe Le Corre, Center for China Analysis (Asia Society Policy Institute)",
  "Ce spécialiste de la Chine travaille pour un centre d'analyse. Pour lui, les droits de douane font gagner du temps, pas la partie.")
Q('attal-321-11', 3, S, 2, "UFC-Que Choisir, association de consommateurs",
  "L'association de consommateurs regarde d'abord les rayons des pharmacies. Elle craint qu'on relocalise ce qui rapporte, pas ce qui soigne.")
Q('attal-321-11', 0, E, 2, "Guillaume Pitron, chercheur associé à l'IRIS (institut de relations internationales)",
  "Ce chercheur juge le retard sur la Chine trop grand. Trente ans, ça ne se rattrape pas en un quinquennat.")
Q('attal-321-2', 2, G, 2, "Arthur Delaporte, député et porte-parole du PS",
  "Le porte-parole du PS visait le budget du gouvernement, mais le mot colle aussi aux 150 milliards d'économies d'Attal. À gauche, « austérité » revient face à chaque plan d'économies.")
Q('attal-321-4', 0, S, 1, "Force ouvrière (FO), confédération syndicale",
  "Un syndicat face à une réécriture du Code du travail : la méfiance est immédiate. FO l'avait déjà dit à Attal Premier ministre, en 2024.",
  subs=[("FO redoutait", "[le critique] redoutait")], rep=None)
Q('attal-321-4', 1, E, 3, "Bertrand Nouel, Fondation iFRAP (think tank libéral)",
  "Surprise : la critique ne vient pas des syndicats mais d'un think tank libéral. Il jugeait déjà inutiles les principes Badinter de 2016, une idée voisine.", rep=None)
Q('attal-321-8', 0, S, 2, "Cyrille Godfroy, Syndicat national des professionnels de la petite enfance (SNPPE)",
  "Les professionnels des crèches comptent les berceaux et les bras. Sans personnel, disent-ils, un droit opposable reste une promesse.", kids=True, rep=None)
Q('atteindre-l-egalite-salariale-1', 1, J, 3, "Une mission de l'IGAS (Inspection générale des affaires sociales)",
  "L'IGAS est un corps d'inspection de l'État. Son constat : ce sont les embauches qui font reculer le temps partiel, plus que les lois.",
  subs=[("Selon la mission,", "Selon [le critique],")], rep=None, excl=(E,))
Q('batho-119-1', 0, S, 2, "Jérôme Despey, vice-président de la FNSEA",
  "Le premier syndicat agricole se bat contre les règles françaises plus strictes que celles de l'UE. Retirer d'un coup des produits autorisés ailleurs, c'est tout ce qu'il redoute.")
Q('batho-119-1', 2, S, 1, "Des producteurs de cerises, cités par Réussir",
  "Des producteurs racontent l'après-interdiction : les fruits importés, eux, étaient encore traités. La « concurrence déloyale » est un refrain de toutes les campagnes agricoles.", kids=True, rep=1)
Q('batho-327-1', 0, E, 2, "Éloi Laurent, économiste à l'OFCE",
  "Cet économiste travaille sur les nouveaux indicateurs de richesse, mais constate qu'ils ont peu pesé jusqu'ici. Une critique de méthode, pas de principe : il propose de les caler sur le budget.")
Q('becht-109-1', 3, E, 2, IFRAP,
  "Même les amateurs de simplification trouvent la méthode trop grossière. Ce think tank libéral préfère viser des coûts chiffrés, à la néerlandaise, plutôt qu'un nombre de normes.",
  subs=[("L'IFRAP juge", "[Le critique] juge"), ("Elle cite", "[Il] cite")], rep=2)
Q('becht-109-1', 4, J, 2, "Le Conseil d'État (rapport de 2016)",
  "Le Conseil d'État, conseiller juridique du gouvernement, a étudié la question en 2016. Son avis : on ne sait pas bien compter les normes, alors en supprimer la moitié…",
  subs=[("Le Conseil d'État relevait", "[Le critique] relevait")], rep=2)
Q('bertrand-65-1', 1, ED, 3, "Marine Le Pen (RN)",
  "Sur les retraites, le RN se place à l'opposé de la droite classique. Repousser l'âge légal, très peu pour lui.", kids=True, rep=None)
Q('bertrand-65-1', 0, GR, 1, "Jean-Luc Mélenchon, candidat LFI",
  "Mélenchon veut l'inverse exact : abroger la réforme de 2023 et revenir à 60 ans. Sur l'âge de la retraite, la campagne couvre tout le cadran.", kids=True, rep=None)
Q('bertrand-65-6', 1, E, 3, "Le Haut-commissariat à la Stratégie et au Plan",
  "Cet organisme public d'expertise a épluché les études allemandes. Résultat : des salariés mieux protégés, mais un peu moins payés.", excl=(J,))
Q('branco-153-1', 0, E, 2, "Rexecode, centre de recherche économique",
  "Rexecode est un institut d'études économiques, décrit comme proche du patronat. Pour lui, l'impôt sur la fortune a surtout fait partir des contribuables.",
  subs=[("Rexecode chiffre", "[Le critique] chiffre")])
Q('branco-153-1', 3, J, 3, "Le Fonds monétaire international (FMI)",
  "Le FMI ne dit pas non à l'impôt sur la fortune. Il dit : attention aux exemptions qui le vident de ses recettes.",
  subs=[("Le FMI avertit", "[Le critique] avertit")], rep=2, excl=(E,))
Q('branco-337-1', 0, E, 2, IFRAP,
  "Ce think tank libéral défend l'indépendance de la banque centrale et la discipline budgétaire. Financer l'État par la banque centrale, c'est sa ligne rouge.")
Q('branco-337-3', 0, J, 1, "Martial Nicolas, maître de conférences en droit privé (UBO)",
  "Un juriste rappelle la limite : un impôt « confiscatoire » peut être censuré. Or le programme assume justement un taux confiscatoire au-delà de 100 millions.")
Q('branco-337-3', 2, E, 3, "Le Conseil d'analyse économique (CAE)",
  "Le CAE est un cercle d'économistes. Il trouve peu justifiées les exonérations pour les entreprises familiales, que le programme prévoit.",
  subs=[("Le CAE juge", "[Le critique] juge")], excl=(J,))
Q('construire-la-securite-sociale-integrale-1', 1, S, 2, "La Mutualité française, fédération des mutuelles",
  "Les mutuelles sont directement visées : le « 100 % Sécu » les absorberait. Leur fédération sort donc la calculette.")
Q('defendre-l-espace-comme-bien-commun-de-l-humanite-1', 0, D, 2, "Christine Lavarde (LR) et Vanina Paoli-Gagin (Les Indépendants), sénatrices",
  "Deux sénatrices de droite veulent que la France « assume » d'exploiter la Lune et Mars. LFI propose au contraire que personne ne se les approprie.", excl=(C,))
Q('dupontaignan-129-1', 0, J, 1, "Jules Lepoutre, professeur de droit public (Université Côte d'Azur)",
  "Ce juriste voit un obstacle possible : le droit du sol pourrait être protégé comme principe républicain. Dupont-Aignan répond : référendum.", rep=1)
Q('dupontaignan-129-1', 2, G, 2, "Des sénatrices et sénateurs de gauche, dont l'écologiste Mélanie Vogel",
  "Ces sénateurs de gauche avaient saisi le Conseil constitutionnel sur Mayotte. Pour eux, Mayotte était un ballon d'essai avant le reste du pays.",
  subs=[("Pour la sénatrice écologiste Mélanie Vogel,", "Pour [l'une d'eux],")], rep=2)
Q('dupontaignan-133-1', 0, ED, 3, "Jordan Bardella, président du RN",
  "Piège : le RN est souverainiste lui aussi, mais refuse de quitter le commandement de l'OTAN en pleine guerre. Les souverainistes ne marchent pas toujours au même pas.")
Q('dupontaignan-133-1', 2, C, 2, "Emmanuel Macron (campagne 2022)",
  "Macron veut rester dans l'OTAN et bâtir en plus une défense européenne. Pour lui, la guerre a clarifié les choses.", rep=1)
Q('dupontaignan-344-3', 1, G, 2, "Guillaume Gontard, président du groupe écologiste au Sénat",
  "Les écologistes défendent les ZFE au nom de la santé, tout en admettant qu'elles marchent mal sans transports. Pour eux, supprimer n'est pas réparer.")
Q('dupontaignan-344-3', 3, C, 2, "Christophe Béchu et Agnès Pannier-Runacher, anciens ministres de la Transition écologique",
  "Deux anciens ministres macronistes défendent le ZAN, la règle qui freine le bétonnage des sols. Leur formule sur « la France moche » a de quoi rester.", rep=None)
Q('dupontaignan-344-5', 0, C, 2, "David Amiel, ministre des Comptes publics",
  "Le ministre qui tient les comptes trouve l'idée trop chère. Les heures sup défiscalisées plaisent à tout le monde, sauf à celui qui paie.")
Q('dupontaignan-344-5', 1, G, 2, "Des députés de gauche",
  "À gauche, on se méfie des exonérations : mieux vaut augmenter les salaires que défiscaliser des heures. Un vieux débat, qui date de la loi Tepa.", kids=True, excl=(GR,))
Q('dupontaignan-344-7', 2, C, 2, "Emmanuel Macron, alors candidat (2017)",
  "En 2017, le futur président défendait la directive : beaucoup de Français sont eux-mêmes détachés ailleurs. Il visait plutôt la fraude.")
Q('eradiquer-la-pauvrete-1', 1, E, 2, MONT,
  "Ce think tank libéral a chiffré le programme LFI. Il craint qu'un revenu garanti dissuade les étudiants de travailler. LFI répond que c'est le but.")
Q('etablir-la-garantie-d-emploi-1', 0, J, 2, "La Cour des comptes",
  "La Cour des comptes vérifie l'usage de l'argent public. Elle a regardé l'expérience « zéro chômeur », cousine de la garantie d'emploi, et trouvé la facture salée.", rep=None)
Q('etablir-la-garantie-d-emploi-1', 2, E, 2, MONT,
  "Ce think tank libéral chiffre les programmes. LFI lui répond que son coût est « une hypothèse haute » : le ping-pong classique des chiffrages.")
Q('faire-la-revolution-fiscale-1', 1, E, 1, MONT,
  "Pour ce think tank libéral, la France taxe déjà fort ses plus hauts revenus. Il rappelle qu'aucun pays de l'OCDE n'a gardé longtemps des taux maximaux bien plus élevés.")
Q('glucksmann-19-1', 0, C, 2, "Jean-Pierre Farandou, ministre du Travail",
  "Le ministre du Travail sort un chiffre choc de destructions d'emplois, sans étude à l'appui selon Franceinfo. La campagne, c'est aussi un concours de chiffres.")
Q('glucksmann-19-1', 3, GR, 3, "Frustration Magazine, média de gauche critique",
  "Pour ce magazine très à gauche, la hausse du Smic version Glucksmann ménage trop les patrons. Le reproche inverse de celui du ministre du Travail.",
  subs=[("Le magazine juge", "[Le critique] juge")], rep=2, excl=(G,))
Q('glucksmann-20-1', 1, GR, 2, "Regards, média de la gauche radicale",
  "Pour ce média de la gauche radicale, 200 milliards ne font pas une politique. Le reproche : beaucoup de chiffres, pas assez de transformation.",
  subs=[("Le média de gauche estime", "[Le critique] estime")], rep=1, excl=(G,))
Q('glucksmann-20-1', 3, J, 2, "La Cour des comptes (sur les nouveaux réacteurs EPR2)",
  "La Cour des comptes a pointé le flou du financement des nouveaux réacteurs. Glucksmann répond qu'il attendra justement son expertise.",
  subs=[("La Cour des comptes a alerté", "[Le critique] a alerté")], rep=2)
Q('glucksmann-23-1', 1, C, 2, "Édouard Geffray, ministre de l'Éducation nationale",
  "Le ministre ne dit pas non, il dit « plus tard » : pas de marges en 2026. Le prochain quinquennat a bon dos.")
Q('glucksmann-24-1', 0, D, 2, "Bruno Retailleau, candidat LR",
  "Le candidat LR promet l'inverse : baisser les droits de succession. Sur l'héritage, gauche et droite ne jouent pas sur le même terrain.")
Q('glucksmann-24-1', 1, C, 3, "Édouard Philippe, candidat Horizons",
  "Philippe veut faciliter les donations plutôt que taxer l'héritage. « Désaccord frontal » : difficile d'être plus clair.",
  subs=[("Se dit", "[Il] se dit")])
Q('glucksmann-290-1', 0, S, 3, "Arnaud Rousseau, président de la FNSEA",
  "Le patron du premier syndicat agricole refuse des prix fixés par l'administration. « Soviétisation » sonne très politique, mais le mot vient bien d'un syndicat.",
  dis=[D, C, ED])
Q('glucksmann-290-1', 1, C, 2, "Agnès Pannier-Runacher, ministre déléguée à l'Agriculture (2024)",
  "La ministre défendait la négociation commerciale plutôt que des prix fixés par la loi. Elle craignait que des importations moins chères prennent la place.", rep=1)
Q('glucksmann-290-11', 2, J, 3, "Le Conseil général de l'alimentation, de l'agriculture et des espaces ruraux (CGAAER), dans l'administration",
  "Cette instance de l'administration agricole connaît les règles de l'OMC. Pour elle, les mesures miroirs risquent le procès.", excl=(E,))
Q('glucksmann-290-2', 2, S, 2, "Patrick Martin, président du Medef (2024)",
  "Le patron des patrons a mis la gauche et le RN dans le même sac en 2024. Une hausse du Smic, pour le Medef, c'est d'abord un coût.", kids=True)
Q('glucksmann-290-2', 3, E, 3, "Fondation Jean-Jaurès, think tank proche du PS",
  "Critique amicale : ce think tank est proche du PS. Il ne dit pas non, il dit « doucement », et la mesure prévoit justement deux ans.",
  subs=[("elle recommande", "[le critique] recommande")], rep=1, excl=(G,))
Q('glucksmann-290-4', 0, J, 2, "Pierre Moscovici, premier président de la Cour des comptes (mars 2025)",
  "Le chef de la Cour des comptes fait l'addition : abroger, c'est 10 milliards à trouver.", kids=True)
Q('glucksmann-290-4', 2, D, 2, "Bruno Retailleau (LR)",
  "Le candidat LR veut aller au-delà de 64 ans, pas revenir en arrière. Sur les retraites, la campagne va de 60 à plus de 64 ans.", kids=True)
Q('glucksmann-290-6', 0, C, 3, "Emmanuel Capus, sénateur Horizons, rapporteur au Sénat",
  "Ce sénateur du parti d'Édouard Philippe a ausculté la taxe Zucman. Trop de failles, dit-il, et un risque de censure.")
Q('glucksmann-290-6', 3, D, 3, "Dominique de Legge, sénateur LR",
  "Ce sénateur LR ne rejette pas l'idée de justice fiscale. Il veut juste en parler… plus tard, dans une grande réforme.", rep=1)
Q('glucksmann-290-8', 0, J, 2, "Bruno Zabala, avocat (cabinet CMS), en 2015",
  "Un avocat d'affaires regarde la loi Hamon, qui oblige déjà à informer les salariés avant une vente. Pour lui, c'est lourd et incertain.")
Q('glucksmann-300-13', 2, S, 2, "La FAGE, l'UNEF et une quinzaine d'organisations de jeunesse ; l'Union syndicale Solidaires",
  "Organisations étudiantes et syndicat refusent qu'on oblige les jeunes à servir. Pour elles, l'obligation part d'une défiance.",
  subs=[("Solidaires réclame", "[L'une d'elles] réclame")])
Q('investir-pour-lancer-la-bifurcation-de-notre-economie-1', 0, C, 2, "L'équipe de campagne d'Édouard Philippe (Horizons)",
  "Le camp Philippe fait de la dette son grand sujet. Face au programme LFI, il sort l'artillerie : « matraquage » et « faillite ».", kids=True, rep=1)
Q('investir-pour-lancer-la-bifurcation-de-notre-economie-1', 1, E, 2, "Mathieu Plane, économiste à l'OFCE",
  "L'OFCE est un centre de recherche économique. Cet économiste juge que le programme oublie que la France est une économie ouverte.")
Q('kazib-149-1', 2, S, 1, "Les organisations patronales (selon la CGT)",
  "Le patronat ressort son argument classique : indexer les salaires, c'est nourrir l'inflation. La CGT lui répond juste en dessous.",
  subs=[("Le patronat met en garde", "[Le critique] met en garde")])
Q('kazib-149-3', 0, E, 2, "Anja Hahn, Konstantin Kholodilin, Sofie Waltl et Marco Fongoni, chercheurs en économie",
  "Ces chercheurs ont étudié le gel des loyers à Berlin. Bonnes intentions, effets « désastreux » : moins de logements à louer.", rep=1)
Q('kazib-149-3', 2, C, 2, "Patrice Vergriete, ministre du Logement (2024)",
  "Le ministre répondait aux appels à réquisitionner par son bilan d'hébergement d'urgence. Une façon de dire : pas besoin d'exproprier.")
Q('l-egalite-des-populations-par-la-democratie-et-les-services-publics-1', 1, S, 2, "Mathilde Chouquet, Union des remplaçants et jeunes généralistes de Bretagne",
  "Cette jeune médecin représente des généralistes. Pour elle, le problème n'est pas la distance, c'est le manque de médecins.", rep=None)
Q('la-bifurcation-ecologique-pour-une-societe-de-l-harmonie-1', 1, E, 2, "Marine Braud, consultante, dans La Grande Conversation (revue de débat)",
  "Cette consultante fait le calcul : la règle verte imposerait de diviser par plus de quatre nos émissions, presque tout de suite.")
Q('la-bifurcation-ecologique-pour-une-societe-de-l-harmonie-1', 3, C, 2, "Pieyre-Alexandre Anglade, rapporteur LREM (2021)",
  "En 2021, la majorité présidentielle voulait mettre le climat dans la Constitution, mais pas à la façon LFI. Le rapporteur y voyait une tentative de VIe République.")
Q('labib-385-2', 0, E, 1, MONT,
  "Ce think tank libéral avait chiffré un Smic bien plus bas, à 1 600 €. Avec 2 000 €, l'addition grimperait encore, selon sa logique.",
  subs=[("l'institut estimait", "[le critique] estimait")])
Q('lalanne-161-1', 0, E, 2, "Christophe Blot, Xavier Ragot, Xavier Timbeau et d'autres économistes de l'OFCE",
  "Ces économistes ont cherché les gains d'un Frexit sans les trouver. Leur crainte principale : une crise bancaire.")
Q('lalanne-161-1', 2, E, 1, "Patrick Artus, économiste",
  "Cet économiste de marché rappelle une règle de la finance : on ne change pas seul la monnaie d'une dette. Les partisans de la sortie invoquent la lex monetae.")
Q('lalanne-163-1', 0, S, 2, "Gaston Crémieux, dans Le DDV, la revue de la Licra (association antiraciste)",
  "La Licra lutte contre le racisme et l'antisémitisme. Abroger la loi Gayssot, pour elle, c'est tourner le dos à l'héritage de la Résistance.")
Q('lalanne-163-1', 1, J, 2, "Gwénaële Calvès, professeure de droit public",
  "Cette juriste admet que la loi Pleven a des défauts. Mais parler de « police de la pensée » ne tient pas, selon elle.")
Q('les-outre-mer-avant-postes-de-la-planification-ecologique-1', 0, J, 3, "L'Ademe, agence publique de la transition écologique",
  "L'agence de la transition écologique n'est pas contre le 100 % renouvelable. Elle dit juste : pas avant 2035.",
  subs=[("l'Agence le juge", "[le critique] le juge")], rep=None, excl=(E,))
Q('lisnard-75-2', 0, E, 2, "Jacques Barthélémy (avocat en droit social) et Gilbert Cette (économiste)",
  "Un avocat et un économiste ont décortiqué l'idée. Pour eux, chacun met ce qu'il veut dans le contrat unique, d'où l'« auberge espagnole ».", excl=(J,))
Q('lisnard-75-2', 2, E, 3, "Olivier Blanchard et Jean Tirole, économistes",
  "Ces deux économistes de renom sont pourtant favorables au contrat unique. Mais ils préviennent : trop taxer les licenciements freine l'embauche.")
Q('lisnard-80-1', 0, E, 2, "Gabrielle Fack et Julien Grenet, chercheurs (étude de 2013, citée par la Fondation Jean-Jaurès)",
  "Ces chercheurs ont mesuré ce qui se passe quand on assouplit la carte scolaire. Ce sont surtout les familles favorisées qui en profitent.", rep=None)
Q('lisnard-80-1', 1, J, 2, "La Cour des comptes (citée par la Fondation Jean-Jaurès)",
  "La Cour des comptes a regardé qui va dans le privé sous contrat. Constat : de moins en moins de mélange social.", rep=None)
Q('mikolajczak-387-2', 2, D, 2, "Olivier Rietmann, sénateur LR, président de la commission",
  "Pour ce sénateur LR, une baisse de cotisations n'est pas un cadeau : elle compense un travail trop taxé. Tout dépend de ce qu'on appelle une « aide ».", rep=1)
Q('mikolajczak-387-2', 1, C, 2, "François Bayrou, alors Premier ministre",
  "Le Premier ministre refusait de mettre baisses de cotisations et subventions dans le même panier. Sa comparaison : on n'additionne pas des carottes et des sèche-cheveux.", kids=True)
Q('philippe-176-1', 0, J, 2, "La Commission nationale consultative des droits de l'homme (CNCDH)",
  "La CNCDH conseille l'État sur les droits de l'homme. Un « état d'urgence » contre le narcotrafic devait forcément l'inquiéter.",
  subs=[("la CNCDH dénonçait", "[le critique] dénonçait"), ("Elle s'opposait", "[Il] s'opposait")])
Q('philippe-176-3', 0, J, 2, "Aurélien Martini, Union syndicale des magistrats (USM)",
  "Les magistrats voient les amendes s'empiler sans être payées. Pour ce représentant des juges, le problème est le recouvrement.", rep=None, excl=(S,))
Q('philippe-176-3', 1, G, 2, "Raphaël Glucksmann (PS / Place publique)",
  "Glucksmann, candidat lui aussi, veut que la police vise les réseaux plutôt que les consommateurs. Entre candidats, on se renvoie la balle.", kids=True, rep=None)
Q('philippe-176-5', 1, G, 3, "Sandrine Rousseau, députée écologiste",
  "La députée écologiste a le sens de la formule. Pour elle, la mesure frappe les pauvres pour un gain faible.", kids=True, rep=1)
Q('philippe-176-5', 3, C, 3, "Christine Le Nabour, députée EPR (Renaissance)",
  "Même dans le camp présidentiel, voisin de Philippe, on tique. L'argument est juridique : la famille paierait pour la faute d'un seul.")
Q('philippe-176-7', 2, J, 2, "La rédaction du Club des juristes",
  "Ce cercle de juristes pointe un détail qui compte : prévenues trop tard, les personnes visées ne peuvent pas contester à temps devant un juge.")
Q('philippe-176-7', 3, G, 3, "Elsa Faucillon, députée GDR (communistes et apparentés)",
  "Cette députée de gauche rappelle que la loi « anticasseurs » de 2019 a déjà été en partie censurée. L'histoire juridique se répète.", excl=(GR,))
Q('philippe-177-2', 1, GR, 3, "Jean-François Coulomme, député LFI",
  "Le député insoumis expédie le texte en quelques mots. Sur la prison, LFI et Philippe sont aux antipodes.", kids=True)
Q('philippe-177-2', 4, C, 2, "Gérald Darmanin, ministre de la Justice",
  "Le ministre de la Justice gère des prisons pleines : il voit d'abord le problème de place. Philippe répond par des établissements dédiés.", rep=1)
Q('philippe-177-4', 1, S, 2, "La Ligue des droits de l'Homme (LDH), association",
  "La LDH défend les libertés publiques. Pour elle, le vrai sujet est l'envolée du nombre de détenus.", rep=None, excl=(J,))
Q('philippe-2-1', 0, C, 3, "Élisabeth Borne, ancienne Première ministre",
  "L'ancienne Première ministre, du même camp que Philippe, se moque du « concours » de suppressions de postes. Entre anciens alliés, on ne s'épargne pas.", rep=1)
Q('philippe-2-1', 2, J, 2, "La Cour des comptes (bilan de la RGPP et du « un sur deux »)",
  "La Cour des comptes a fait le bilan du « un sur deux » de la RGPP. Une partie des économies est repartie vers les agents.")
Q('philippe-5-1', 0, C, 3, "Paul Christophe, député Horizons (le parti de Philippe)",
  "Tir ami : ce député du parti de Philippe rejetait un texte voisin en 2025 à cause de son coût. Le principe lui plaisait, la facture non.")
Q('philippe-7-1', 1, GR, 2, "Jean-Luc Mélenchon, chef de file de LFI",
  "Mélenchon ne prend pas de gants avec ses adversaires. Ici, il accuse Philippe de calcul électoral.", rep=1)
Q('philippe-7-1', 2, G, 3, "Marine Tondelier, candidate écologiste",
  "La candidate écologiste sort la comparaison la plus lourde : Jean-Marie Le Pen. Le camp Philippe répond qu'il dit tout haut ce que beaucoup pensent.")
Q('philippot-137-2', 1, C, 2, "Emmanuel Macron, président de la République",
  "Le président dit non au Mercosur, mais oui au commerce. Pas question de jeter tous les accords.")
Q('philippot-137-4', 0, C, 2, "Benjamin Haddad, membre du gouvernement chargé de l'Europe",
  "Le ministre chargé de l'Europe rappelle ce que la France touche en retour, PAC en tête. Pour lui, même rogner la contribution, c'est déjà un Frexit.")
Q('philippot-137-4', 1, J, 3, "La représentation en France de la Commission européenne",
  "La Commission européenne défend l'UE, sans surprise. Son argument : environ 15 euros par Français et par an, pour l'accès au marché unique.", excl=(C,))
Q('philippot-140-1', 4, G, 2, "Jean-Pierre Sueur, sénateur PS (2018)",
  "Ce sénateur socialiste trouve le référendum trop « oui ou non ». Il préfère faciliter le référendum d'initiative partagée, qui existe déjà.")
Q('philippot-140-1', 5, C, 3, "Philippe Bonnecarrère, sénateur centriste (2018)",
  "Ce sénateur centriste défend la démocratie représentative, celle dont il fait partie. Il propose des pétitions qui obligent le Parlement à débattre.", rep=1)
Q('polony-158-1', 1, J, 2, "La chambre régionale des comptes de Bourgogne-Franche-Comté",
  "Les chambres régionales des comptes contrôlent les collectivités. Celle-ci a recalé un département qui voulait acheter local pour ses collèges.")
Q('polony-160-1', 1, GR, 2, "Une tribune anticapitaliste sur AgoraVox (média citoyen)",
  "Pour cet auteur, augmenter les profs sans changer de système ne suffit pas. Polony n'en demandait pas tant.", rep=None, excl=(G,))
Q('qualifier-tout-le-monde-1', 0, C, 2, "Emmanuel Macron, président de la République",
  "Le président a réformé le lycée pro pour fermer les filières sans débouchés. LFI veut au contraire ouvrir des classes.")
Q('refonder-et-ouvrir-l-enseignement-superieur-1', 0, C, 2, "Philippe Baptiste, ministre de l'Enseignement supérieur",
  "Le ministre défend Parcoursup, chiffres à l'appui. LFI lui répond avec d'autres chiffres : le ping-pong habituel.")
Q('refonder-et-ouvrir-l-enseignement-superieur-1', 1, D, 3, "Max Brisson, sénateur LR",
  "Pour ce sénateur LR, la sélection revient toujours : à l'entrée, ou par l'échec. Le centre dit à peu près la même chose.", rep=1)
Q('reindustrialiser-et-relocaliser-pour-assurer-notre-independance-1', 2, S, 2, "David Simonnet, PDG du groupe Axyntis (chimie fine)",
  "Ce patron d'un groupe de chimie témoignait devant le Sénat. Relocaliser le paracétamol, pour lui, c'est « une illusion ».")
Q('retablir-une-assurance-chomage-protectrice-1', 0, C, 1, "Emmanuel Macron, président de la République",
  "Le président a durci l'assurance chômage. LFI veut tout annuler : difficile de trouver deux positions plus éloignées.")
Q('retailleau-29-1', 0, E, 2, "Stéphane Carcillo, économiste du travail à l'OCDE",
  "Cet économiste du travail connaît l'histoire des heures sup exonérées. Son verdict : un effet d'aubaine plus qu'un surcroît de travail.")
Q('retailleau-30-11', 0, J, 3, "Marie-Laure Morin, juriste, au colloque du Syndicat des avocats de France",
  "Cette juriste, proche des syndicats, critiquait déjà les ordonnances de 2017. Un référendum lancé par l'employeur, selon elle, ce n'est pas une négociation.", excl=(S,))
Q('retailleau-30-3', 1, S, 1, "Des syndicats et associations (non nommés)",
  "Syndicats et associations voient dans le plafond des aides un risque pour les plus modestes. Et un fichier de plus sur chacun.", rep=None)
Q('retailleau-30-5', 0, E, 2, "Institut économique Molinari, think tank libéral",
  "Critique libérale : ce think tank trouve que Retailleau ne va pas assez loin sur la capitalisation. Il compare avec la Suède et le Danemark.")
Q('retailleau-30-7', 0, E, 2, "Institut Montaigne (analyse d'un RSA sous conditions, 2022)",
  "Ce think tank libéral avait étudié un RSA conditionné à des heures d'activité. Son alerte : les plus fragiles risquent de ne plus demander l'aide.", rep=None)
Q('retailleau-30-9', 0, GR, 3, "Ségolène Amiot, députée LFI",
  "La députée insoumise voit des économies faites sur le dos des chômeurs. Le gouvernement parle, lui, d'effets d'aubaine.")
Q('retailleau-30-9', 2, S, 1, "La CGT et la CFE-CGC, syndicats",
  "Deux syndicats ont refusé de signer l'accord de 2026 sur les ruptures conventionnelles. Ne pas signer, c'est leur façon de dire non.")
Q('reussir-la-renovation-energetique-1', 0, J, 2, "La Cour des comptes (citée par l'Institut Montaigne)",
  "Macron promettait déjà 700 000 rénovations par an en 2022. La Cour des comptes a constaté qu'on avait surtout fait des petits travaux.")
Q('rn-1-1', 2, J, 2, "Dominique Rousseau, professeur de droit constitutionnel (Paris I)",
  "Ce constitutionnaliste conteste la voie choisie : le référendum de l'article 11 ne couvre pas les libertés. Marine Le Pen promet un « bouclier constitutionnel ».")
Q('rn-1-3', 1, J, 1, "Le Conseil constitutionnel (décision du 11 avril 2024)",
  "Le Conseil constitutionnel a déjà dit non à un référendum sur ce sujet en 2024. Le RN veut donc réviser la Constitution elle-même.",
  subs=[("A rejeté", "[Le critique] a rejeté")])
Q('rn-1-3', 3, E, 3, "Institut de l'Entreprise, think tank patronal",
  "Ce think tank proche des entreprises a épluché le contre-budget du RN. Les 18 milliards espérés lui semblent juridiquement fragiles.")
Q('rn-1-5', 0, E, 2, MONT,
  "Ce think tank libéral compte les expulsions : 31 404 en 2019. La mesure en demanderait beaucoup plus.",
  subs=[("L'Institut juge", "[Le critique] juge")])
Q('rn-1-7', 0, GR, 2, "Jean-Luc Mélenchon, alors député (LFI)",
  "Pour Mélenchon, le droit du sol fait partie de l'identité française. Sur ce sujet, LFI et RN sont aux deux bouts du terrain.")
Q('rn-1-7', 2, D, 3, "Guillaume Larrivé, député LR (2018)",
  "En 2018, la droite voulait durcir le droit du sol, pas le supprimer. Marine Le Pen y voyait la preuve de « l'échec » de la droite.")
Q('rn-12-2', 2, E, 2, "Institut Montaigne (think tank libéral)",
  "Ce think tank a fait tourner les chiffres de l'énergie du RN. Même 20 EPR ne remplaceraient pas l'éolien, selon lui.", rep=1)
Q('rn-12-2', 3, C, 1, "Emmanuel Macron, président de la République",
  "Le président a choisi un mot qui pique : « climatosceptique ». Le RN l'accuse en retour d'« hystériser » le débat.", kids=True)
Q('rn-2', 1, J, 2, "Didier Leschi, préfet, ancien chef du bureau central des cultes",
  "Ce haut fonctionnaire a géré les relations entre l'État et les religions. Pour lui, une liberté ne se restreint que de façon limitée et temporaire.")
Q('rn-3-1', 1, D, 3, "Marc-Philippe Daubresse, sénateur LR",
  "Ce sénateur LR regarde la faisabilité : sans changer la Constitution, des peines planchers risquent la censure.")
Q('rn-3-1', 2, G, 2, "Marie-Pierre de la Gontrie, sénatrice PS",
  "La sénatrice socialiste visait la version Darmanin des peines planchers. Pour elle, la réforme regarde la justice en gestionnaire, et en surface.")
Q('rn-3-3', 0, GR, 1, "Le groupe La France insoumise à l'Assemblée",
  "Trois mots, et le ton est donné. Pour les insoumis, une présomption de légitime défense revient à un « permis de tuer ».",
  subs=[("Le groupe dénonce", "[Le critique] dénonce")], kids=True)
Q('rn-3-3', 1, J, 2, "Le Conseil national des barreaux (CNB), qui représente les avocats",
  "Les avocats s'inquiètent pour les victimes : la preuve serait plus dure à apporter. Ils citent aussi le Défenseur des droits.",
  subs=[("Le CNB craint", "[Le critique] craint")])
Q('rn-3-5', 2, D, 2, "François-Noël Buffet, sénateur LR",
  "Ce sénateur LR était d'accord sur le principe, pas sur la pratique. Punir le harcèlement de rue, encore faut-il le constater.")
Q('rn-3-7', 1, G, 2, "Colette Capdevielle, députée socialiste",
  "La députée socialiste ne croit pas à la perpétuité réelle. Pour elle, durcir sans fin les peines ne mène à rien.", kids=True)
Q('rn-3-7', 3, C, 3, "Perrine Goulet, présidente de commission (MoDem)",
  "La députée MoDem propose une autre voie : 30 ans de prison plutôt que la perpétuité. Le centre préfère un chiffre à une porte fermée.", kids=True)
Q('rn-7-1', 1, E, 2, "Bruno Coquet, économiste à l'OFCE",
  "Cet économiste a regardé les aides à l'apprentissage depuis 2020. Beaucoup d'apprentis auraient été embauchés de toute façon.", rep=None)
Q('rn-7-3', 2, E, 3, "Simon-Pierre Sengayrac, Fondation Jean-Jaurès (think tank proche du PS)",
  "Ce think tank proche du PS n'aime pas les cadeaux fiscaux selon l'âge. Il préfère renforcer les aides qui existent.", excl=(G,))
Q('rn-cb-1', 2, C, 2, "Édouard Philippe (Horizons)",
  "Philippe, candidat lui aussi, se pose en champion du sérieux budgétaire. Face au contre-budget du RN, il parle de désinvolture.",
  subs=[("Parle d'", "[Il] parle d'")])
Q('rn-cb-1', 0, E, 2, "Institut de l'Entreprise, think tank patronal",
  "Ce think tank patronal a vérifié les comptes du RN ligne par ligne. Sur 140 milliards, il juge crédible une amélioration d'environ 7,5 milliards en 2031.",
  subs=[("Retrouve bien", "[Le critique] retrouve bien")])
Q('rn-cb-4', 3, S, 1, "Le Syndicat des énergies renouvelables (SER)",
  "Le SER représente la filière du solaire et de l'éolien. Un moratoire, pour lui, c'est des emplois en moins.", kids=True)
Q('rn-x7-2', 4, J, 1, "Laurent Fabius, ancien président du Conseil constitutionnel",
  "L'ancien président du Conseil constitutionnel tranche net. Marine Le Pen répond : « Impossible n'est pas français ».")
Q('roussel-175-1', 0, E, 1, MONT,
  "Ce think tank libéral avait chiffré le programme Roussel de 2022. Plus de dépense soutient la demande, mais l'impôt pour la payer freine l'économie.",
  subs=[("l'institut jugeait", "[le critique] jugeait")])
Q('roussel-45-1', 0, E, 3, "Clément Carbonnier, économiste",
  "Critique venue de la gauche : cet économiste juge les exonérations inutiles pour l'emploi. Il veut les supprimer, pas les conditionner.", rep=2, excl=(G,))
Q('roussel-46-1', 2, E, 1, "Sandrine Gorreri, Fondation iFRAP (think tank libéral)",
  "Pour ce think tank libéral, même la réforme de 2023 ne suffit pas à équilibrer les retraites. Alors revenir à 60 ans…")
Q('roussel-48-1', 1, C, 2, "Cédric O, ancien secrétaire d'État au numérique (cité par l'OFCE)",
  "Cet ancien membre du gouvernement Macron rappelle que le commerce se décide à Bruxelles. Sans accord européen, pas de préférence dans les achats publics.")
Q('roussel-48-1', 0, E, 2, "Sarah Guillou, Florence G'sell et Fabien Lechevalier (OFCE / Sciences Po)",
  "Ces chercheurs ont fait les comptes : acheter national coûte plus cher et peut fâcher nos voisins.")
Q('roussel-50-1', 0, D, 1, "Bruno Retailleau, alors ministre de l'Intérieur (LR)",
  "Ministre de l'Intérieur à l'époque, Retailleau fait de l'« appel d'air » son argument central. Roussel lui demande de ne pas « hystériser » le sujet.", excl=(C,))
Q('roussel-50-1', 1, D, 3, "La majorité sénatoriale LR et centriste (2023)",
  "En 2023, la droite sénatoriale a fait sauter le titre de séjour « métiers en tension ». Régulariser par le travail, elle n'en voulait pas.", excl=(C,))
Q('roussel-52-1', 2, G, 3, "Ian Brossat, alors porte-parole du PCF (2019)",
  "Tir ami : le porte-parole du propre parti de Roussel se méfiait du RIC en 2019. Roussel répond que les droits fondamentaux seraient protégés.")
Q('roussel-52-1', 0, J, 2, "Jean-Éric Schoettl, ancien secrétaire général du Conseil constitutionnel",
  "Cet ancien haut responsable du Conseil constitutionnel voit le RIC comme un outil pour bloquer plus que pour construire.")
Q('tondelier-86-1', 1, D, 2, "Les députés LR Juvin et Marleix (amendement de 2023)",
  "Deux députés LR sortent l'argument démographique : 4 actifs pour 1 retraité en 1965, 1,7 aujourd'hui. Pour eux, revenir à 60 ans est une impasse.", rep=1)
Q('tondelier-86-1', 2, E, 1, IFRAP,
  "Ce think tank libéral avait chiffré un retour à 60 ans pour tous. L'étude est ancienne, mais l'ordre de grandeur pique.",
  subs=[("L'IFRAP chiffre", "[Le critique] chiffre")], rep=1)
Q('tondelier-361-7', 0, E, 2, MONT,
  "Ce think tank libéral avait chiffré la semaine de 32 heures du PCF. Dans le soin, dit-il, réduire le temps de travail ne rend pas plus productif.",
  subs=[("l'institut estime", "[le critique] estime")])
Q('villepin-191-1', 0, C, 2, "Matignon (Sébastien Lecornu, Premier ministre)",
  "Le gouvernement ne veut pas se lier les mains. Son argument : une règle stricte aurait empêché de faire face au Covid.",
  subs=[("Rejette une règle d'or : selon Matignon,", "[Le critique] rejette une règle d'or : selon lui,")])
Q('villepin-191-1', 1, J, 2, "Xavier Cabannes et Aurélien Baudu, professeurs de droit",
  "Ces deux professeurs de droit craignent que les juges deviennent les arbitres du budget. Le Parlement apprécierait moyennement.")
Q('villepin-192-1', 1, E, 2, "Le Conseil d'analyse économique (Bureau, Henriet, Schubert)",
  "Ces économistes du CAE sont pour la taxe carbone, à condition de la redistribuer. Sans redistribution, ce sont les plus modestes qui paient le plus.", excl=(J,))
Q('zemmour-35-1', 1, J, 1, "Le Conseil constitutionnel (décision du 25 janvier 2024)",
  "Le Conseil constitutionnel a déjà retoqué les quotas en 2024. Pour aller plus loin, il faudrait passer par la Constitution.", rep=2)
Q('zemmour-35-1', 4, E, 2, "Ekrame Boubtane, économiste (Cercle des économistes)",
  "Cette économiste étudie l'immigration et le travail. Pour elle, les immigrés occupent surtout des métiers que peu de gens veulent.", rep=1)
Q('zemmour-36-1', 0, GR, 2, "Ugo Bernalicis, député LFI",
  "Le député insoumis ne mâche pas ses mots : « lubie bas de plafond ». Sur la justice, LFI et Reconquête sont aux antipodes.")
Q('zemmour-36-1', 2, C, 3, "Ludovic Mendes, député EPR (Renaissance)",
  "Même au centre, on doute de l'effet des peines planchers. Le député pointe aussi un risque constitutionnel pour les mineurs.")
Q('zemmour-42-1', 3, C, 2, "Édouard Geffray, ministre de l'Éducation nationale",
  "Le ministre a testé l'uniforme et lu l'évaluation. Sa conclusion tient en une phrase : si ça ne marche pas, on arrête.", kids=True)
Q('zemmour-42-1', 2, J, 3, "La Depp, service statistique du ministère de l'Éducation",
  "La Depp mesure ce qui marche à l'école. Pour l'uniforme, la première année, pas grand-chose.", excl=(C,))

# Questions retirées pour l'équilibre (candidats, familles, doublons de thème) : clés (fiche, k).
RETIRE = {('lalanne-161-1', 0), ('lisnard-75-2', 0), ('attal-321-11', 0), ('rn-1-5', 0), ('rn-12-2', 2), ('rn-cb-1', 0),
          ('investir-pour-lancer-la-bifurcation-de-notre-economie-1', 1), ('etablir-la-garantie-d-emploi-1', 2), ('roussel-48-1', 0),
          ('retailleau-30-7', 0), ('qualifier-tout-le-monde-1', 0), ('dupontaignan-344-7', 2), ('dupontaignan-344-5', 0),
          ('philippe-2-1', 2), ('glucksmann-290-8', 0), ('glucksmann-20-1', 3), ('roussel-175-1', 0), ('branco-153-1', 0),
          ('batho-119-1', 0), ('bertrand-65-6', 1), ('philippot-137-2', 1), ('villepin-191-1', 1), ('dupontaignan-129-1', 0)}

# Ajoutées au mode Famille après relecture (texte court et simple).
KIDS = {('philippe-7-1', 2), ('retailleau-30-9', 2), ('glucksmann-24-1', 1), ('glucksmann-290-1', 1), ('arthaud-126-1', 2),
        ('refonder-et-ouvrir-l-enseignement-superieur-1', 1), ('rn-cb-1', 2), ('kazib-149-1', 2), ('philippe-177-4', 1),
        ('arthaud-311-5', 1), ('dupontaignan-133-1', 0), ('rn-1-7', 0), ('attal-321-11', 3),
        ('defendre-l-espace-comme-bien-commun-de-l-humanite-1', 0), ('dupontaignan-344-3', 1),
        ('dupontaignan-344-3', 3), ('arthaud-126-1', 0),
        ('rn-x7-2', 4), ('roussel-50-1', 0), ('philippe-176-5', 3)}


def choix(fam, niv, excl, dis, rng):
    if dis:
        autres = list(dis)
    else:
        proche = [f for f in PROCHE[fam] if f not in excl]
        loin = [f for f in FAM if f != fam and f not in PROCHE[fam] and f not in excl]
        rng.shuffle(proche); rng.shuffle(loin)
        n_proche = {1: 0, 2: 1, 3: 3}[niv]
        autres = proche[:n_proche]
        autres += loin[:3 - len(autres)]
        if len(autres) < 3: autres += [f for f in proche if f not in autres][:3 - len(autres)]
    c = [fam] + autres[:3]
    rng.shuffle(c)
    return [{'t': t} for t in c], c.index(fam)


def main():
    d = charger()
    mine = set(sorted(d['fiches'])[0::2])
    out, n = [], 0
    for e in L:
        if (e['f'], e['k']) in RETIRE: continue
        assert e['f'] in mine, e['f']
        f = d['fiches'][e['f']]; m = d['mesures'][e['f']]
        cr = f['critiques'][e['k']]
        texte = cr['texte']
        for a, b in e['subs']:
            assert a in texte, (e['f'], e['k'], a)
            texte = texte.replace(a, b, 1)
        n += 1
        qid = f'tir-a{n:03d}'
        rng = random.Random(qid)
        ch, bonne = choix(e['fam'], e['niv'], e['excl'], e['dis'], rng)
        rev = {'titre': e['titre'], 'explication': e['expl'],
               'critique': {k: cr[k] for k in ('qui', 'camp', 'texte', 'media', 'url')}}
        reps = f.get('reponses') or []
        if e['rep'] is not None and e['rep'] < len(reps):
            r = reps[e['rep']]
            rev['reponse'] = {k: r[k] for k in ('qui', 'texte', 'media', 'url') if k in r}
        rev['source'] = {'t': cr['media'], 'url': cr['url']}
        cand = d['candidats'][m['prog']]['cand']
        out.append({'id': qid, 'manche': 'tir', 'niveau': e['niv'], 'enfants': e['kids'] or (e['f'], e['k']) in KIDS,
                    'q': 'Qui tire sur cette mesure ?', 'texte': texte,
                    'contexte': f"La mesure visée : {CTX[e['f']]} ({cand})",
                    'choix': ch, 'bonne': bonne, 'revele': rev, 'mesures': [e['f']], 'prog': m['prog']})
    json.dump(out, open(os.path.join(H, 'lots', 'tir_a.json'), 'w'), ensure_ascii=False, indent=1)
    return out, d


# ---------- auto-contrôle ----------
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s or '').lower() if unicodedata.category(c) != 'Mn')

MOTS = {GR: ['lfi', 'insoumis', 'melenchon', 'npa', 'lutte ouvriere', 'extreme gauche'],
        G: ['ps', 'socialiste', 'ecologiste', 'pcf', 'communiste', 'place publique', 'gdr'],
        C: ['renaissance', 'modem', 'horizons', 'epr', 'ministre', 'ministere', 'matignon', 'bercy', 'premier ministre', 'majorite presidentielle'],
        D: ['lr', 'republicains', 'droite republicaine', 'senateur lr'],
        ED: ['rn', 'rassemblement national', 'reconquete', 'bardella'],
        E: ['think tank', 'institut', 'ifrap', 'ofce', 'economiste', 'montaigne', 'cae', 'fondation'],
        J: ['juriste', 'cour des comptes', 'conseil constitutionnel', 'magistrat', 'avocat', 'cncdh', 'conseil d\'etat', 'cnb'],
        S: ['syndicat', 'medef', 'patronat', 'fnsea', 'cgt', 'fo', 'association', 'mutualite', 'licra', 'ldh']}
VIDES = {'de', 'la', 'le', 'les', 'des', 'du', 'et', 'en', 'au', 'aux', 'sur', 'pour', 'par', 'un', 'une', 'alors', 'ancien', 'ancienne',
         'cite', 'cites', 'citee', 'citees', 'selon', 'dans', 'president', 'presidente', 'depute', 'deputee', 'senateur', 'senatrice',
         'professeur', 'professeure', 'droit', 'public', 'prive', 'rapport', 'analyse', 'groupe', 'general', 'national', 'nationale',
         'conseil', 'france', 'francaise', 'commission', 'etude', 'note', 'campagne', 'gouvernement', 'sur', 'candidat', 'chef', 'file',
         'membre', 'charge', 'europe', 'mesure', 'proche', 'version', 'programme', 'emmanuel', 'jean', 'pierre', 'marie', 'philippe',
         'republique', 'majorite', 'presidentielle', 'experts', 'expert', 'non', 'nommes', 'nomme', 'ont', 'qui', 'son', 'sa', 'ses'}

def controle(out, d):
    print(len(out), 'questions')
    fam = collections.Counter(q['choix'][q['bonne']]['t'] for q in out)
    for k, v in fam.most_common(): print(f'  {v:3}  {k}')
    pc = collections.Counter(q['prog'] for q in out)
    print('  par candidat :', ', '.join(f'{k} {v}' for k, v in pc.most_common()), f'(max 15 % = {0.15*len(out):.1f})')
    print('  niveaux', dict(sorted(collections.Counter(q['niveau'] for q in out).items())),
          '· enfants', sum(q['enfants'] for q in out), f"({100*sum(q['enfants'] for q in out)/len(out):.0f} %)",
          '· avec réponse', sum('reponse' in q['revele'] for q in out))
    parf = collections.Counter(q['mesures'][0] for q in out)
    assert max(parf.values()) <= 2
    for q in out:
        pb = []
        if len(q['choix']) != 4 or len({c['t'] for c in q['choix']}) != 4: pb.append('choix')
        if not q['revele']['source']['url'].startswith('http'): pb.append('url')
        if any('prog' in c for c in q['choix']): pb.append('prog dans choix')
        tout = q['texte'] + q['contexte'] + q['revele']['explication'] + q['revele']['titre']
        if '—' in tout: pb.append('tiret cadratin')
        lu = ' ' + re.sub(r'[^a-z0-9]+', ' ', norm(q['texte'] + ' ' + q['contexte'])) + ' '
        bonne = q['choix'][q['bonne']]['t']
        for w in MOTS[bonne]:
            if f' {w} ' in lu: pb.append('mot de famille : ' + w)
        qui = re.sub(r'[^a-z0-9]+', ' ', norm(q['revele']['critique']['qui'])).split()
        for w in qui:
            if len(w) > 2 and w not in VIDES and f' {w} ' in lu: pb.append('nom : ' + w)
        if pb: print(' ', q['id'], q['mesures'][0], '|', '; '.join(pb))


if __name__ == '__main__':
    out, d = main()
    controle(out, d)
