# LE 71 Flash News — Guide de production

Bible de la rédaction et de la production. Toute session (manuelle ou programmée) qui fabrique un flash suit ce guide.

## 1. Identité

- **Média** : LE 71 Flash News — actualité locale de la Saône-et-Loire, vidéos verticales 9:16 pour TikTok (@flashnews71000).
- **Présentateur** : **Noah**, journaliste en Saône-et-Loire (depuis le 19 déc. 2026, à la place de Léa ; décision de l'éditeur du 18/12). Voix posée, professionnelle, bien articulée. Sympathique et proche, jamais familier. Il vouvoie (« vous »). Ne plus jamais écrire « Léa » dans une voix (le moteur remplace de toute façon « Léa » par « Noah »).
- **Charte : UNIQUEMENT la DA jaune (depuis le 18-19 déc. 2026, nouveau logo compris).** C'est la seule charte de LE 71, pour tous les formats (Réveil, 20 heures, ALERTE 71, météo, flashs spéciaux…). Détail en section 5 « Charte jaune ». L'ancienne charte sombre de novembre et la charte rouge sur fond blanc sont supprimées : le moteur rend toujours en jaune, même sans champ `"charte"`. Le générique d'ouverture reste identique d'une vidéo à l'autre. Aucun texte dans la colonne de droite (x > 920, y 850→1560) ni sous y 1565 (légende TikTok).
- **Météo du jour dans le Réveil 71** (à inclure chaque matin, depuis le 18 nov. 2026) : ajouter à l'épisode `"meteo": {"titre1": "LA MÉTÉO", "titre2": "DU JOUR", "periode": "…", "source": "…", "villes": [...]}` et `voix.meteo` ; la page s'insère après le sommaire. `sommaire_items` (liste de {tag, short}) permet d'afficher la météo dans le sommaire. **Villes demandées par l'éditeur, toujours ces 6, dans cet ordre** : `{"nom": "Digoin"}`, `{"nom": "Paray-le-Monial", "label": "Paray"}`, `{"nom": "Montceau-les-Mines", "label": "Montceau"}`, `{"nom": "Autun"}`, `{"nom": "Chalon-sur-Saône", "label": "Chalon"}`, `{"nom": "Mâcon"}` — chacune avec `ciel` et `tmax` du jour, valeurs relevées ville par ville (aucune valeur estimée ou recopiée d'une ville voisine). Le moteur écarte automatiquement les étiquettes trop proches (Digoin/Paray, Autun/Montceau) avec un trait de rappel ; un réglage manuel reste possible avec `"decal": [dx, dy]`. `voix.meteo` : 2 ou 3 phrases courtes — le temps général, puis les 6 températures regroupées (« 12 degrés à Digoin et Paray, 11 à Montceau et Autun, 13 à Chalon et Mâcon »), puis un conseil pratique si besoin (pluie, gel, vent).

## 2. Les rendez-vous

| Rendez-vous | Format moteur | Publication | Préparation | Contenu |
|---|---|---|---|---|
| **Le Réveil 71** (lun–ven) | `matin` | 8h00 (depuis le 19 nov. 2026) | ~6h45 | Ce qui se passe AUJOURD'HUI (événements, travaux, circulation, grèves, marchés) + 1 fait marquant de la veille/nuit |
| **Le 20h du 71** (lun–ven) | `soir` | 20h00 | ~18h45 | Bilan : les 2 ou 3 infos importantes de la journée dans le 71 |
| **La météo de la semaine** (dimanche) | `meteo` | 18h30 | ~17h15 | Prévisions lundi→dimanche, carte des villes |
| **ALERTE 71** (tous les jours) | `alerte` | dès que justifiée | — | **2 alertes au maximum par jour** (section 5 bis) |
| **Calendrier de l'Avent** (1er–24 déc.) | à part | publié par l'éditeur | — | Une case par jour (voir CALENDRIER_AVENT) |

**Rythme (décision de l'éditeur, 22 nov. 2026)** : Réveil 71 et 20 heures du lundi au vendredi. **Week-end calme** : pas de Réveil ni de 20 heures le samedi et le dimanche ; seulement la météo de la semaine le dimanche, et une ALERTE 71 s'il y en a une. Le vendredi, le 20 heures se termine par « …et rendez-vous dimanche soir pour la météo de la semaine ! ».

## 2 bis. Ce qui fonctionne — À REPRODUIRE (mis à jour à partir des statistiques)

Bilan des 9 premières vidéos (15–16 nov. 2026, 509 abonnés) : ~25 400 vues, 419 j'aime, 64 partages, 2 commentaires.

1. **L'alerte info locale est notre meilleur format.** « Accident sur la RCEA à Molinet » (28 s) : 17 065 vues, 217 j'aime, 49 partages — 2/3 de l'audience totale. Ce qui a marché : info chaude (moins de 12 h), qui touche le quotidien (la route), lieu précis, bilan factuel, conseil de prudence, très court. → Format **ALERTE 71** (section 5 bis) dès qu'un événement important le justifie.
2. **Les vidéos de 25 à 40 s performent le mieux.** Les formats « flash ville » (Paray & Charolles, 36 s, 1 695 vues), « présentation du compte » (31 s, 1 528) et « témoignage » (Cluny, 38 s, 1 394) tiennent bien. → Flashes matin/soir : **viser 45 à 60 s**, 2 sujets forts plutôt que 3 moyens. Alerte : **20 à 35 s**.
3. **Le local concret et utile** (routes, sécurité, météo qui impacte, sorties près de chez soi) l'emporte sur l'institutionnel (budget du Département : 203 vues). → Toujours chercher l'angle « ce que ça change pour vous », le dire dès la première phrase du sujet.
5. **Règle des 10 secondes** (mesure Windsor, 9 vidéos) : nos spectateurs regardent en moyenne **~10 s**, quelle que soit la durée de la vidéo (73 s → 12 s ; 28 s → 10 s). Les vidéos qui attaquent directement sur l'info gardent le mieux (RCEA 37 % de la vidéo vue, 7 % de visionnages complets, 354 abonnés gagnés) ; les vidéos « présentation / appel au partage » décrochent en 4 à 6 s. → **L'info la plus forte est dite et affichée dans les 3 premières secondes** : générique raccourci à 1,5 s, puis l'ACCROCHE (champ `accroche`) avant même la présentation de Noah ; le sujet le plus fort est le sujet n°1.
4. **Le partage vient de l'utilité** (prévenir ses proches). → Finir les sujets utiles par « Partagez à ceux qui prennent cette route / qui habitent à… ».

## 2 ter. À corriger

1. **Presque aucun commentaire** (2 sur 9 vidéos). → Chaque vidéo se termine par UNE question simple et locale, affichée à l'écran (champ `question` de l'épisode) et dite par Noah, et reprise en tête du descriptif ; donner la phrase à épingler en commentaire dans le compte rendu.
2. **Trop de vidéos à la suite** (7 en 2 h le samedi soir) : elles se concurrencent. → Respecter les rendez-vous ; une ALERTE ne part jamais à moins de 90 min d'une autre vidéo LE 71 (sauf danger immédiat).
3. Sujets institutionnels sans angle concret : à éviter ou à reformuler.

## 2 quater. Rituel statistiques (chaque séance)

Avant d'écrire : relever dans Metricool (marque LE 71, réseau tiktok, connecteur posts : TKPO02 date, TKPO05 description, TKPO06 durée, TKPO07 vues, TKPO08 j'aime, TKPO09 commentaires, TKPO10 partages ; évolution : TKEV07 abonnés) les vidéos des 7 derniers jours. Ajouter une ligne datée dans STATS.md du dépôt (abonnés, meilleure vidéo, vues/partages des dernières vidéos). Le lundi soir : analyse de la semaine et mise à jour des sections 2 bis et 2 ter de ce guide dans le dépôt (fichier LECONS.md), en comparant formats, durées, thèmes et horaires. **Reproduire ce qui marche** (thème, durée, accroche, type de question) avant de corriger le reste.

## 2 quinquies. Ligne éditoriale — fil conducteur et sujets qui font réagir (demande de l'éditeur, 22 nov. 2026)

S'applique au Réveil 71 et au 20 heures du 71 (la veille ALERTE 71 garde ses critères stricts de la section 5 bis). Prioritaire pour le choix et l'écriture des sujets.

1. **Tenir compte de tous les éléments** : ce guide en entier (charte jaune, règle des 10 secondes, accroche, question, diction, sources), les statistiques récentes, HISTORIQUE.md et le protocole IA v2.1 de LE 71 (exactitude avant audience).
2. **Un fil conducteur** : le flash raconte une histoire cohérente, pas une liste de brèves.
   - Choisir le fil du jour : un territoire, un thème (la route, l'hiver, l'emploi, la santé) ou « ce qui change pour vous aujourd'hui ». L'annoncer dans l'accroche ou le sommaire.
   - Relier les sujets (et la météo) par des transitions de Noah qui ont du sens : « Toujours sur les routes… », « Et puisqu'on parle de Montceau… », « Avant de prendre la voiture, la météo… ».
   - **Suivi dans le temps** : quand une info des jours précédents évolue, la reprendre (« On vous en parlait hier… ») grâce à HISTORIQUE.md ; le Réveil 71 peut annoncer ce que le 20 heures suivra.
   - La question finale découle du fil.
   - Jamais de lien forcé ou inexact : si deux sujets n'ont rien en commun, une transition simple et honnête.
3. **Les sujets qui font le plus réagir** : parmi les infos vérifiées, prioriser celles qui touchent le quotidien et font partager ou commenter — sécurité, accidents, routes et circulation, appels à témoins, faits marquants près de chez soi, décisions qui changent la vie (prix, fermetures, services publics, santé, écoles, commerces), projets qui divisent l'opinion locale. Repères (15–21 nov.) : ces sujets, en 27 à 44 s, font 16 000 à 36 000 vues et jusqu'à 287 partages ; les Réveil 71 multi-sujets d'agenda restent entre 600 et 5 000 vues, l'institutionnel sans angle concret sous 2 500. Repérer ce qui fait déjà réagir dans les sources (articles les plus lus ou commentés du JSL, sujets repris par plusieurs médias). La question finale invite à témoigner ou à donner son avis, sans polariser.
4. **Limites non négociables** : faire réagir n'est jamais faire du sensationnalisme. Pas d'accroche trompeuse, d'exagération, de détail sordide, de nom de personne privée, de rumeur, ni de sujet choisi pour indigner sans intérêt local. Neutralité politique. Une info vérifiée moins « réactive » passe toujours avant une info douteuse.
5. **Traçabilité** : HISTORIQUE.md note le fil conducteur de chaque flash ; le compte rendu à l'éditeur indique le fil choisi et pourquoi chaque sujet a été retenu.

## 2 sexies. Classement des sujets — bilan d'un mois (84 vidéos, 15/11 → 18/12/2026, Metricool)

Méthode : chaque vidéo est classée selon son **sujet n°1** (celui de l'accroche et de la couverture), puis on compare la **vue médiane** (vue d'une vidéo typique) et les partages moyens. Limites : petits échantillons pour certains thèmes, audience qui a grandi pendant la période (509 → 3 905 abonnés), actualité plus ou moins forte selon les semaines. À revoir chaque mois.

| Rang | Thème du sujet n°1 | Vidéos | Vue médiane | Partages moy. |
|---|---|---|---|---|
| 1 | Appels à témoins (disparition inquiétante, source officielle) | 2 | 47 700 | 587 |
| 2 | ALERTE route immédiate (accident, route coupée) | 6 | 16 700 | 92 |
| 3 | Sécurité, cambriolages, délinquance locale | 8 | 6 400 | 81 |
| 4 | Justice locale (condamnation) | 1 | 6 100 | 47 |
| 5 | Faits divers et drames traités dans un flash | 11 | 4 100 | 41 |
| 6 | Insolite / étonnant local (pierre radioactive, loup, mégot à 135 €) | 5 | 4 000 | 80 |
| 7 | Santé et services publics utiles (masque à l'hôpital) | 4 | 3 500 | 20 |
| 8 | Incendies | 5 | 3 100 | 7 |
| 9 | Météo / vigilance | 11 | 3 100 | 18 |
| 10 | Économie / emploi | 4 | 2 400 | 5 |
| 11 | Ce qui change au quotidien (prix, collectes, services, TER) | 7 | 2 000 | 8 |
| 12 | Engagement (meilleure ville, présentation) | 3 | 1 700 | 5 (mais 11 commentaires) |
| 13 | National hors 71 | 1 | 1 000 | 2 |
| 14 | Politique locale / institutionnel | 3 | 1 000 | 2 |
| 15 | Patrimoine / découverte de ville | 1 | 950 | 0 |
| 16 | Agenda, événements, culture, sport | 5 | 850 | 1 |

### Règles qui en découlent (à appliquer dès maintenant)

**A. Sujets prioritaires (sujet n°1 du flash, ou ALERTE 71)** : appels à témoins officiels (gendarmerie, police, parquet, y compris départements voisins si la personne peut être dans le 71) ; accidents et routes coupées ; sécurité et cambriolages, avec suivi (« On vous en parlait hier… ») ; faits divers marquants ; justice locale.
- **Une info route ou un accident confirmé part en ALERTE 71 dans l'heure** (dans le respect de la section 5 bis), pas dans le 20 heures plusieurs heures après. Contre-exemple : le carambolage de l'A6 du 18/12, placé dans le 20 heures, a fait 385 vues, contre 16 700 pour une alerte route typique.

**B. Bons sujets n°2, ou sujet n°1 les jours calmes, avec un angle « ce que ça change pour vous »** : insolite ou étonnant local, santé et services publics qui changent quelque chose (obligation, fermeture, amende), incendies, météo quand elle a un impact (gel, verglas, vent, vigilance), surtout dans le Réveil 71.

**C. Seulement en sujet court n°2 ou n°3, jamais en ouverture** : économie (sauf emplois concrets, ex. Atlantic, 300 emplois : 5 400 vues), changements du quotidien (collectes, tarifs, horaires). Les dire en une ou deux phrases.

**D. À éviter, ou seulement en une ligne en fin de flash** : institutionnel et politique locale sans conséquence concrète, agenda, culture, sport, patrimoine, fêtes, actualité nationale, sujets « doux » (fermeture de la SPA de Chagny : 336 vues). Un événement n'est retenu que s'il est exceptionnel, ou si c'est une info pratique (route fermée, stationnement).

**E. Formats d'engagement** (la meilleure ville, le grand débat, le duel) : peu de vues, mais ce sont eux qui font commenter (la meilleure ville : 30 commentaires, contre 3 en moyenne). Les garder pour le week-end ou les jours calmes, sans jamais remplacer une vraie info. Duel présidentiel et grand débat : pas encore mesurés.

**F. Jour d'actualité faible** : préférer un flash court avec un seul sujet de rang A ou B plutôt que trois sujets de rang C ou D. Chercher activement dans les sources les sujets A et B (faits divers, sécurité, insolite) avant de se rabattre sur l'agenda ou l'institutionnel. Encourager les infos envoyées par les abonnés en message privé (vérifiées avant publication) : c'est la piste la plus prometteuse pour ne plus dépendre de l'actualité des journaux.

**G. Rendez-vous** : le Réveil 71 et le 20 heures ont progressé depuis le début (20 heures : vue médiane de 3 800 la semaine du 16/11, 6 100 la semaine du 23/11 et environ 4 000 début décembre ; Réveil : de 2 400 à 3 400 la semaine du 07/12). On les garde. Le Réveil ouvre sur le fait marquant de la nuit ou sur l'info pratique du jour (gel, route, changement), jamais sur l'agenda. La semaine du 14/12 a été faible (actualité creuse, sujets de rang C et D) : à surveiller avec la nouvelle DA.

## 3. Règles éditoriales (non négociables)

1. **2 sujets, 3 maximum** par flash, annoncés dans un sommaire au début.
2. **Accroche immédiate** : la première phrase après le bonjour dit pourquoi rester.
3. **Vérifier la DATE de chaque info.** Les moteurs de recherche mélangent les années (ex. un article de nov. 2025 ressort en nov. 2026). Une info n'entre dans le flash que si sa date est confirmée par la source (date de publication ou date de l'événement explicite, année comprise).
4. **Recouper** : idéalement deux sources, ou une source officielle (préfecture, mairie, Département, DREAL, organisateur, club). Sources préférées : Le JSL (lejsl.com), France 3 Bourgogne-Franche-Comté, macommune.info, Lyon Capitale (rubrique 71), La Gazette France, sites des villes, préfecture de Saône-et-Loire, Météo-France.
5. **Ne rien inventer** : pas de chiffre, de nom ou de citation non sourcé. Une info douteuse est écartée.
6. **Prudence** : faits divers sans nommer de personnes privées, présomption d'innocence (« mis en examen », « soupçonné »), pas de détails choquants, pas de contenu sur des mineurs identifiables.
7. **Neutralité** politique : faits, pas d'opinion.
8. Jour calme : un flash court avec 1 ou 2 vraies infos vaut mieux qu'un remplissage.
9. Chaque sujet indique sa **source** à l'écran (champ `source`).
10. **En cas de doute, demander à l'éditeur AVANT de finir la vidéo** (demande de Bekim, 21/12/2026) : adresse ou lieu exact, route, sens de circulation, nom, chiffre, date, image ou droits sur une image.
    - Poser une question courte et précise, avec ce qu'on sait déjà et ce qui manque (« Le JSL parle du lavoir sans donner l'adresse : c'est bien rue des Chavannes ? », « Avez-vous une photo du lieu ? »). Regrouper toutes les questions en un seul message.
    - **Séance avec Bekim dans la conversation** : attendre sa réponse avant le rendu final.
    - **Séance programmée** : envoyer la question par notification push dès que le doute apparaît, puis continuer la préparation. Si la réponse arrive avant la programmation, l'intégrer. Sinon, publier à l'heure SANS l'élément douteux (centre de la commune au lieu d'une adresse, carte au lieu d'une image) ; si le doute porte sur le fait lui-même, retirer le sujet. Le dire dans le compte rendu.
    - Une réponse de Bekim précise un lieu ou fournit une image ; un fait sensible (bilan, cause, identité) doit toujours venir d'une source publiée.

## 4. Écriture de la voix de Noah

- Phrases courtes, une idée par phrase. Virgules = respiration, points = pauses.
- Écrire les heures en toutes lettres pour la synthèse : « 20 heures 30 », « 18 heures ». À l'oral, le flash du soir s'appelle TOUJOURS « le 20 heures du 71 » (jamais « 20h », qui est seulement l'écriture à l'écran). Le moteur convertit aussi automatiquement « 20h » en « 20 heures » dans la voix, par sécurité.
- Annoncer le lieu dans chaque sujet.
- Durée cible : 45 à 60 s (matin/soir), 50 à 70 s (météo), 20 à 35 s (alerte).
- **Format « explicatif »** (présentation du département, d'une ville, d'un dossier — format `special`) : plus pédagogique. Chaque sujet explique en 3 ou 4 phrases : le fait, le chiffre, puis le *pourquoi* ou le contexte (« notre département tient son nom de deux rivières… », « c'est là qu'est né Nicéphore Niépce… »). Durée cible **80 s à 1 min 40**. La règle des 10 secondes s'applique quand même : accroche chiffrée d'abord.
- **Sigles épelés lettre par lettre** : R C E A, T G V, S N C F, T E R, S D I S, C H U, E D F, R N. Le moteur le fait automatiquement (la synthèse lisait « RCEA » comme un mot anglais) ; pour un nouveau sigle, l'écrire avec des espaces dans la voix (« S N C F »). Les autoroutes : « l'A6 » est lu « A 6 ».
- Rythme : transitions courtes (le moteur enchaîne les scènes sans temps mort). Phrases de sujet de 1 à 2 lignes ; pour un agenda (ex. 5 sorties), une phrase par sortie : jour, heure, quoi, où.
- Première phrase de chaque sujet = ce que ça change pour le spectateur.
- Finir par la question du champ `question` (« Et vous, … ? »), puis l'appel à s'abonner.
- **Ouverture = accroche d'abord** : `voix.intro` = l'accroche du jour en UNE phrase factuelle (l'info la plus forte), PUIS la présentation. Ex. : « Grave accident sur la RCEA cette nuit. Salut, je suis Noah, voici le 20 heures du 71. » Le champ `accroche` (4 à 8 mots, affiché en grand dès 1,5 s sous « À LA UNE ») reprend cette info. Jamais d'accroche trompeuse ou sensationnaliste.
- Présentations types (après l'accroche) :
  - Matin : « Salut, je suis Noah, voici le Réveil 71. »
  - Soir : « Salut, je suis Noah, voici le 20 heures du 71. »
  - Météo : « Salut, je suis Noah, voici la météo de la semaine en Saône-et-Loire. »
- **Sommaire (champ `voix.sommaire`) : UNE phrase synthétique, sans détail.** « Au sommaire ce soir : [sujet 1], [sujet 2] et [sujet 3]. » (« ce matin » pour le Réveil 71). Chaque sujet en 3 à 5 mots, sans chiffre, sans explication, sans heure : les détails viennent dans chaque sujet. Exemple : « Au sommaire ce soir : David Hallyday à Mâcon, le Marché des Plaisirs Gourmands et l'Élan Chalon face à Saint-Quentin. »
- Transitions : « On file maintenant à [ville]… », « Autre info, direction [ville]… »
- Fin : « C'était [le Réveil 71 / le 20 heures du 71]. Abonnez-vous, partagez autour de vous… et [rendez-vous ce soir à 20 heures / à demain matin] ! »

## 5. Le moteur vidéo

Fichiers (dépôt GitHub `production/`, copie dans Dropbox `/LE 71/production/`) : `le71.py` (moteur principal), `le71_jaune.py` (charte jaune, seule DA), `le71_geo.py` (contours, routes et photos IGN), `d71.json` (contour exact du 71), `setup.sh`, `voice/` (voix de Noah), ce guide.

```
bash setup.sh
python3 le71.py episode.json sortie.mp4 --stills apercus/
```

Le moteur génère la voix de Noah avec **OmniVoice** (le moteur de VoiceStudio), clonée à partir de `voice/noah_ref.wav` (enregistrement fourni par l'éditeur ; texte exact lu dans `voice/noah_ref.txt`). Le présentateur et ses fichiers sont définis dans `voice/presentateur.json`. Tant que `noah_ref.wav` n'est pas dans le dépôt, le moteur utilise la voix masculine de secours Piper `fr_FR-tom-medium` et l'écrit dans la console : le signaler dans le compte rendu. Cette voix est un peu plus lente : surveiller la durée annoncée (« OK … s ») et raccourcir le texte si besoin. (L'ancienne voix de Léa, `voice/lea_ref.wav`, n'est plus utilisée.) Si OmniVoice est absent ou plante, le moteur bascule automatiquement sur la voix de secours Piper et l'écrit dans la console (« ATTENTION : voix de Noah… ») : le signaler dans le compte rendu. `LE71_TTS=piper` force la voix de secours. Réglages facultatifs de l'épisode : `lea_speed` (0.85 par défaut, plus grand = plus rapide), `lea_steps` (20, qualité), `prononciation` ({"Nom": "lecture"} si un nom est mal dit ; dictionnaire général `PRONONCIATION` dans le71.py ; déjà dedans : **Tournus se dit « Tournu »**, s muet, demande de l'éditeur du 18/12/2026 — le moteur corrige tout seul, écrire « Tournus » normalement). Le moteur laisse « 71 » en chiffres (écrit en lettres, la voix disait « soixante-dix et onze » ; corrigé le 19 nov. 2026) et détache les noms composés (Paray le Monial). Écrire « 71 », jamais « soixante et onze », dans les champs voix. **Temps de calcul** : sur le serveur (processeur seul), compter ~12 min pour une alerte de 30 s et ~25 min pour un flash de 60 s, soit plus que la limite d'une commande : **lancer le rendu en arrière-plan** dès le début de la préparation et attendre la ligne « OK … s ». Le moteur anime chaque scène, cale l'image sur la voix et produit un MP4 1080×1920, 30 i/s. Les communes sont placées automatiquement à leur position exacte (geo.api.gouv.fr).

### Fichier épisode — formats `matin`, `soir`, `special`

```json
{
 "format": "soir",
 "date_label": "Mar. 17 nov.",
 "voice_speed": 1.05,
 "accroche": "Grave accident sur la RCEA cette nuit",
 "question": "Vous prenez souvent la RCEA ?",
 "ticker": "Le 20h du 71  •  L'essentiel de la journée en Saône-et-Loire  •  Abonnez-vous à LE 71 Flash News  •",
 "voix": {
  "intro": "Grave accident sur la RCEA cette nuit. Salut, je suis Noah, voici le 20 heures du 71.",
  "sommaire": "Au sommaire ce soir : [sujet 1], [sujet 2] et [sujet 3].",
  "fin": "C'était le 20 heures du 71. Abonnez-vous, partagez autour de vous… et rendez-vous demain matin !"
 },
 "items": [
  {"tag": "CHALON", "band": "MAR. 17 NOV.", "short": "Titre court pour le sommaire",
   "title": "Titre accrocheur (6-9 mots)", "desc": "L'essentiel en une phrase.",
   "place": "Lieu précis, Commune", "commune": "Chalon-sur-Saône", "theme": "economie",
   "source": "Le JSL", "voix": "Texte lu par Noah pour ce sujet."}
 ]
}
```

- `tag` : mot court dans la case rouge du sommaire (AUJ., HIER, ROUTE, nom de ville, DEMAIN…).
- `band` : bandeau noir sous l'image (date/heure).
- `theme` (illustration animée, aussi utilisée sur la couverture) — **choisir celui qui correspond vraiment au sujet n°1**, sinon `generic` : `route` (travaux, circulation), `secours` (faits divers, pompiers, accidents), `batiment` (artisans, chantiers, logement), `economie` (industrie, entreprises, emploi), `mairie` (politique locale, conseil municipal), `justice` (tribunal, procès, condamnation), `sante` (hôpital, urgences, médecins), `ecole` (écoles, collèges, lycées), `campagne` (agriculture, ruralité), `course` (course à pied, corrida, trail : coureurs en ville et arche d arrivée), `football`, `basket`/`sport`, `marche`, `concert`, `humour`, `theatre`/`culture`, `generic`. Jamais une illustration qui contredit le sujet (ex. `economie`, avec sa courbe qui monte, pour une mauvaise nouvelle économique : préférer `batiment`, `mairie` ou `generic`).

- `question` (au niveau de l'épisode, recommandé) : la question finale affichée sur l'écran de fin, ex. « Vous prenez souvent la RCEA ? ».

### Fichier épisode — format `alerte` (ALERTE 71)

Même structure que `soir`, avec 1 seul sujet (2 au maximum), `voix` = {"intro": "Alerte info en Saône-et-Loire.", "fin": "…"} (pas de `sommaire`). Ouverture choc rouge « ALERTE 71 » avec le titre court du sujet. `commune` doit être une commune de Saône-et-Loire (la plus proche si l'événement est à la limite du département). Thèmes usuels : `secours`, `route`.

### Fichier épisode — format `meteo`

```json
{
 "format": "meteo", "date_label": "Dim. 22 nov.",
 "voix": {"intro": "…", "carte": "Vue d'ensemble par ville…", "semaine": "Le détail jour par jour…", "fin": "Bonne semaine à tous !"},
 "meteo": {
  "periode": "Du 23 au 29 novembre",
  "villes": [
   {"nom": "Autun", "ciel": "nuages", "tmax": 7},
   {"nom": "Chalon-sur-Saône", "label": "Chalon", "ciel": "eclaircies", "tmax": 9},
   {"nom": "Montceau-les-Mines", "label": "Montceau", "ciel": "pluie", "tmax": 8},
   {"nom": "Louhans", "ciel": "nuages", "tmax": 9},
   {"nom": "Paray-le-Monial", "label": "Paray", "ciel": "pluie", "tmax": 8},
   {"nom": "Mâcon", "ciel": "soleil", "tmax": 10}
  ],
  "jours": [{"jour": "Lundi", "ciel": "soleil", "tmax": 10, "tmin": 2}]
 }
}
```

- `ciel` : `soleil`, `eclaircies`, `nuages`, `pluie`, `orage`, `neige`.
- Garder ces 6 villes (lisibles sur la carte). Valeurs `tmax` des villes = pour le lundi ou moyenne de la semaine (le dire dans la voix).
- 7 jours, lundi → dimanche. Source : Météo-France (ou prévisions publiées citant Météo-France).

### Style « satellite » (21 déc. 2026) — style par défaut de TOUTES les vidéos, en DA jaune

Décision de l'éditeur (21/12/2026) : toutes les prochaines vidéos, programmées ou non, utilisent ce style. Le moteur l'applique tout seul, aucun champ à activer. En cas de contradiction avec la suite de cette section (séquence de chaque sujet, générique, couverture), c'est ce bloc qui compte.

- **Une seule caméra** au-dessus des vraies photos aériennes IGN, qui vole d'une commune à l'autre sans coupure. Commune en relief jaune (contour réel), tracé réel de la route, puis une **fiche** : lieu, titre surligné en jaune, 2 ou 3 points qui apparaissent avec la voix, source.
- **L'accroche est à l'écran dès la première image** : plus de générique séparé, le logo « 71 FLASH NEWS » reste en haut.
- **Champ `"points"` à remplir pour chaque sujet** (2 ou 3) : `[["Titre court", "précision", "mot de la voix"], …]`. Titre : 2 à 4 mots. Précision : 8 mots au maximum. Le 3e élément, facultatif, est un mot ou groupe de mots présent dans `voix` : le point apparaît quand Noah le dit. Uniquement des faits de la source, jamais de remplissage : 2 points suffisent. Sans `points`, la fiche affiche `desc`.
- `"communes": ["Blanzy", "Torcy"]` : sujet entre plusieurs communes (`commune` = la première). Le pointillé qui les relie est un simple trait de liaison, pas un itinéraire.
- `"route"`, `"sens"`, `"label_carte"`, `"band"`, `"lieu_precis"`, `"largeur_vue_m"` : comme avant. Avec `"adresse"` ou `"point"`, la caméra plonge sur le lieu exact à mi-sujet : vérifier le lieu sur l'aperçu. Ne pas en mettre si la source ne donne pas le lieu précis.
- `"photo"` (photo de terrain dont on a les droits) : remplace la carte à partir du milieu du sujet. La photo Wikimedia de la commune n'est plus affichée.
- `"source"` : « Le JSL, 21/12 ». Le moteur ajoute « Source : » et évite le doublon.
- Titre : 9 mots au maximum (2 lignes). Avec un seul sujet, le sommaire n'est pas affiché ni lu.
- ALERTE : ouverture rouge conservée, puis vol vers le lieu. Météo : mêmes cartes, posées sur la vue satellite.
- **Durée du 20 heures : viser 40 à 45 s** (les vidéos de 52-53 s sont vues en entier par 1 à 2 % des gens).
- Contrôle : la mention « Images aériennes : IGN » doit rester visible. Si la console affiche « style satellite indisponible » ou « OpenCV absent », relancer `bash setup.sh` puis le rendu ; si cela persiste, publier en scènes jaunes classiques et le signaler dans le compte rendu.
- Code : partie « STYLE SATELLITE » de `le71_jaune.py`.

### Charte jaune (déc. 2026) — SEULE charte de LE 71

Validée par l'éditeur (19-20 déc. 2026) : toutes les vidéos, programmées ou non, sont en charte jaune. Le moteur l'applique toujours (le champ `"charte"` n'est plus nécessaire ; une autre valeur est ignorée). Le format `debat` n'existe pas encore en jaune : le moteur refuse de le rendre plutôt que de revenir à l'ancienne charte.

- Style média social : fond noir, un seul accent jaune (#FFD60A), rouge réservé aux alertes ; titres Anton, textes Inter ; logo = tuile jaune « 71 » penchée + FLASH NEWS ; barres de progression façon story ; sous-titres mot à mot (le mot prononcé est surligné). Code : `le71_jaune.py` ; données géographiques : `le71_geo.py`.
- **Séquence de chaque sujet** : carte 3D du 71 (vraies frontières) et repère → zoom sur la commune (contours réels, communes voisines, routes IGN) → **photo aérienne IGN du lieu exact** (BD ORTHO, crédit à l'écran) → **photo de la commune animée** (image officielle Wikidata / Wikimedia Commons, licence libre seulement, auteur et licence à l'écran). Une photo de terrain (`photo`) remplace la photo de la commune.
- Champs facultatifs d'un sujet :
  - `"route": "A6"` (ou `"N79"`, `"D906"`…) : tracé réel de la route en jaune (IGN BD TOPO) ; le repère se place sur la route, au plus près du centre de la commune.
  - `"sens": "sens Lyon → Paris"` : affiché sur la photo aérienne avec la route.
  - `"adresse": "Rue des Chavannes"` : lieu précis géocodé par l'IGN dans la commune (la console affiche le résultat : À VÉRIFIER sur l'aperçu) ; ou `"point": [lon, lat]` pour un point exact.
  - `"lieu_precis": "Lavoir des Chavannes"` : étiquette sur la photo aérienne.
  - `"photo_lieu": false` (pas de photo de commune) ou `"photo_lieu": "File:Nom du fichier.jpg"` (photo Commons choisie, licence vérifiée par le moteur).
  - `"surligne": ["l’a6"]` : mots du titre sur fond jaune (aussi au niveau de l'épisode pour l'accroche et la couverture ; `surligne_question` pour l'écran de fin).
  - `"largeur_vue_m": 2400` : largeur de la photo aérienne (mètres).
- Épisode : `"sous_titres": false` coupe les sous-titres ; `"partage"` remplace « Partagez autour de vous » sur l'écran de fin ; `fin_ecran` reste valable.
- Couverture : photo de terrain, sinon photo aérienne pour un sujet de route, sinon photo de la commune ; coin bas-gauche toujours vide.
- Prudence : la photo de la commune illustre le lieu, jamais l'événement (pas de photo d'accident ou de victime). Pour un fait divers sensible, mettre `"photo_lieu": false`.
- Les téléchargements sont mis en cache dans `~/.cache/le71_geo` ; si un service ne répond pas, la séquence continue sans l'élément manquant (message dans la console).

## 5 bis. ALERTE 71 — quand la déclencher

Uniquement pour un événement **important, récent (moins de 6 h), vérifié par au moins une source fiable datée**, qui concerne directement les habitants du 71 : accident grave ou fermeture d'un grand axe (RCEA/N79/N70, A6, A39, N80…), incendie important, intempéries avec vigilance orange/rouge Météo-France, coupure majeure (eau, électricité, transports), alerte des autorités (préfecture, gendarmerie). Jamais : rumeur, info non confirmée, détail sordide, nom de victime ou de suspect. En cas de doute : pas d'alerte, le sujet peut entrer dans le prochain flash. Si le doute ne porte que sur un détail (adresse, image), appliquer la règle 10 de la section 3 : question à l'éditeur, et alerte sans ce détail s'il ne répond pas.

**Plafond : 2 ALERTE 71 au maximum par jour** (jour calendaire, heure de Paris ; décision de l'éditeur du 22 nov. 2026). Si 2 alertes ont déjà été publiées ou programmées dans la journée, on n'en produit pas de troisième : le sujet va dans le prochain flash, et si c'est un danger immédiat pour la population, on prévient l'éditeur par notification sans publier.

## 6. Contrôle qualité avant publication

0. Vérifier que les aperçus ET la couverture sont en charte jaune (tuile jaune « 71 », titres Anton). Sinon : ne pas publier, refaire.
1. Rendre avec `--stills` et REGARDER chaque aperçu : textes qui débordent, titres trop longs (> 3 lignes), étiquettes de carte qui se chevauchent, commune mal placée.
2. Vérifier la durée (sortie « OK … s »).
3. Relire la voix : noms propres, chiffres, dates.
4. Corriger et relancer si besoin. Une seule vidéo publiée, jamais une version douteuse.

## 6 bis. Couverture (1re image de la vidéo)

Le moteur place automatiquement une **couverture fixe de 0,3 s en tout début de vidéo** (TikTok prend la 1re image comme couverture). Elle est conçue pour la **grille du profil**, où TikTok recadre en 3:4 (seule la bande y 240 → 1680 est visible) et pose le **compteur de vues en blanc, en bas à gauche**.

- **Le titre est l'élément le plus gros** : c'est lui qui fait cliquer. De haut en bas : bandeau rouge du rendez-vous (discret), visuel (photo de terrain ou illustration du thème du sujet n°1), **titre = l'info principale** (2 lignes de préférence, 3 au maximum ; viser 4 à 8 mots), puis **bande sombre** : à gauche RIEN (zone du compteur de vues), à droite la commune et la date.
- **Photo de terrain** : dès qu'on en a une (photo de l'éditeur ou libre de droits, jamais une photo de presse), elle remplace l'illustration et rend la couverture bien plus forte. Champ `"photo"` du sujet ou de `couverture`.
- Ne jamais mettre de texte ni de fond clair dans le coin bas-gauche de la bande visible (x < 440, y 1500 → 1680) : le compteur deviendrait illisible.
- Réglages facultatifs dans l'épisode : `"couverture": {"titre": "…", "lieu": "…", "photo": "chemin.png", "instant": 4.0, "cadrage": 150}` (`instant` = moment de l'animation figé sur la couverture, `cadrage` = hauteur de ciel masquée) ; `"couverture": false` pour la retirer. Par défaut : titre = `accroche` (ou `title` du 1er sujet pour une alerte), lieu = `commune` du 1er sujet.
- Export seul : `python3 le71.py episode.json - --cover couverture.png`. À contrôler avec les aperçus (`--stills` produit `couverture.png`) : titre lisible et non coupé, illustration cohérente avec le sujet, rien qui touche les bords.

## 7. Publication

1. Hébergement : déposer la vidéo dans le dépôt GitHub public `bekimdocs-gif/le71-videos` (`videos/AAAA-MM/`), vérifier le lien `https://raw.githubusercontent.com/bekimdocs-gif/le71-videos/main/videos/...` (HTTP 200), puis programmer dans Metricool (marque « Le 71 », blogId 8028968, réseau tiktok) à l'heure du rendez-vous, avec `isAigc: true`, `privacyOption: PUBLIC_TO_EVERYONE`, `autoAddMusic: false`, un `title` TikTok court.
2. Validation : la vidéo est programmée ~1h avant ; envoyer à l'éditeur (Bekim) une notification avec l'aperçu, le texte et le lien du planning Metricool pour qu'il puisse annuler ou corriger.
3. Si le Mac n'est pas joignable : envoyer la vidéo et le descriptif prêts à poster (fichier + notification), à publier depuis l'application TikTok ou Metricool.

### Descriptif TikTok (modèle)

```
[Emoji] [Accroche du flash en une ligne]

📍 [Commune] – [info 1 en une ligne]
📍 [Commune] – [info 2 en une ligne]

[La question finale, la même qu'à l'écran] 👇
🔔 Abonnez-vous à LE 71 Flash News pour ne rien manquer de l'actu du 71 !

#SaôneEtLoire #71 #[Ville1] #[Ville2] #FlashNews71 #ActuLocale
```
