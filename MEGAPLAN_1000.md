# MÉGAPLAN 1000 — trafic et monétisation de to1000.com

*Rédigé le 16 décembre 2026. Compteur : 991 buts, il en reste 9. Document de travail pour Omar ; rien n'a été modifié sur le site.*

**L'essentiel en cinq phrases.** Le site reçoit environ 250 sessions par mois, presque toutes sur la page d'accueil et `/goals`, et Google ne lui envoie rien (2 visites en 90 jours). La cause la plus probable est le stock de pages `/news/` très courtes réécrites par IA, qui fait passer tout le domaine pour du contenu produit en masse. Le plan : désindexer ce stock, construire une quinzaine de pages de référence autour du compteur, capter des abonnés (e-mail, push, Telegram) avant le pic, et faire reprendre le compteur par d'autres sites. Objectif réaliste : 2 000 à 5 000 sessions le mois du 1000e but, un pic de 5 000 à 15 000 sessions sur 48 heures, puis 1 500 à 4 000 par mois. Les revenus resteront faibles (quelques dizaines à quelques centaines d'euros jusqu'à J+90) : ce que le pic peut vraiment laisser, c'est une liste d'abonnés et des liens entrants.

---

## 1. Diagnostic en 10 lignes

1. **Google ignore le site.** 2 visites en 90 jours contre 235 pour Bing : ce n'est pas un problème de mots-clés, c'est un problème de confiance sur tout le domaine.
2. **La cause probable est le stock `/news/`.** Le sitemap déclare 17 688 pages de 40 à 70 mots, réécrites par IA à partir d'articles tiers. C'est le profil exact de ce que Google appelle « scaled content abuse ». Tant que Search Console n'est pas vérifiée, cela reste une hypothèse forte, pas un fait.
3. **Ce stock ne rapporte rien.** `/news` : 56 vues et 7 utilisateurs en 90 jours. Le désindexer ne coûte donc presque aucun trafic.
4. **Le compteur fait tout le trafic.** `/` et `/goals` pèsent 86 % des vues. La thèse « l'actualité large attire, le compteur fidélise » n'est pas confirmée par les chiffres : c'est l'inverse qui se produit.
5. **Les langues sont invisibles.** Seul le français existe en HTML ; les autres passent par `?lang=`, bloqué dans `robots.txt`. La page `/goals` déclare même des hreflang vers ces URL bloquées. L'accueil se déclare en français avec un titre anglais.
6. **Les visiteurs repartent aussitôt.** 1,31 page par session (2,67 avant) : ceux qui viennent de ChatGPT ou de Bing lisent un chiffre et partent, parce que rien ne leur propose de suite.
7. **Personne ne revient.** 398 nouveaux utilisateurs sur 409. La newsletter est codée mais éteinte, le service worker d'alerte (`sw-notify.js`) n'est branché sur aucune page, le concours a disparu de l'accueil.
8. **Le social automatique a échoué.** L'envoi automatique vers Facebook et Instagram tourne depuis juillet (Make, toutes les 15 minutes) et le canal est passé de 35 sessions à 1. Publier des cartes avec lien sur des pages sans abonnés ne produit rien.
9. **Aucun lien entrant connu, aucune mention presse.** Les six posts Reddit rédigés en avril sont périmés (968 buts, concours avec maillot, vidéo de chaque but) et rien n'indique qu'ils aient été publiés.
10. **On pilote à l'aveugle.** Aucun événement clé dans GA4, trafic interne (Canada) non filtré, Search Console inconnue.

Trois incohérences relevées dans le code, à corriger au passage :
- Les métadonnées et le JSON-LD de l'accueil annoncent encore un « prediction contest » qui n'existe plus sur la page.
- La règle `form-action 'self'` de `_headers` bloquerait l'envoi du formulaire vers Buttondown le jour où la newsletter sera activée.
- `X-Frame-Options: SAMEORIGIN` interdit aujourd'hui tout widget intégrable par un autre site.

---

## 2. Objectifs chiffrés réalistes

Base : 747 sessions en 90 jours, soit environ 250 par mois (8 par jour).

| Moment | Scénario bas | Scénario médian | Scénario haut |
|---|---|---|---|
| Aujourd'hui | 250 / mois | — | — |
| Mi-janvier (995 environ) | 400 | 800 | 1 500 |
| Mois du 1000e but, hors pic | 800 | 2 000 à 5 000 | 10 000 |
| Pic : jour J et lendemain | 1 500 | 5 000 à 15 000 | 30 000 à 80 000 |
| 3 mois après | 500 / mois | 1 500 à 4 000 / mois | 8 000 / mois |

**Hypothèses.**
- **Bas** : Google ne se débloque pas avant le jour J. Une récupération après nettoyage prend souvent plusieurs mois, et le délai d'ici février-avril est court. Le trafic vient alors de Bing, de ChatGPT et des abonnés.
- **Médian** : le nettoyage est fait avant Noël, Google réindexe en janvier-février, une à trois mentions presse ou un post Reddit qui prend.
- **Haut** : une reprise par un grand média ou un compte X à forte audience le jour J. Cela ne se planifie pas, cela se prépare.
- **Le jour J**, des millions de recherches auront lieu, mais elles iront à ESPN, à la BBC, à Wikipédia et à l'encadré de Google. Un site sans autorité ne ramasse que ce que ses abonnés, ses liens et les assistants IA lui envoient.
- **Après le pic**, il reste en général 10 à 20 % du trafic du mois record, à condition que les pages de référence existent et que la liste d'abonnés ait été constituée avant.

L'objectif de 10 000 visites par jour inscrit dans `MASTER_STRATEGY.md` n'est pas atteignable dans ce délai. Les objectifs qui comptent vraiment :

| Actif à constituer avant le jour J | Cible médiane |
|---|---|
| Abonnés e-mail | 300 à 1 000 |
| Abonnés push | 200 à 800 |
| Abonnés Telegram et WhatsApp | 200 à 500 |
| Domaines référents réels | 10 à 30 |

---

## 3. Les leviers, par ordre d'impact sur effort

### Levier 1 — Débloquer Google (impact très fort, effort faible, gratuit)

**Pourquoi.** Tant que le domaine ressemble à une ferme de contenu, aucune nouvelle page ne se classera, quelle que soit sa qualité.

**Actions.**
- **[Omar]** Vérifier to1000.com dans Google Search Console par enregistrement DNS chez Cloudflare (15 minutes, gratuit). Faire de même dans Bing Webmaster Tools, avec import depuis Search Console. Regarder d'abord trois écrans : « Actions manuelles », « Pages » (indexées ou non, et pourquoi), « Statistiques d'exploration ».
- **[Claude]** Passer en `noindex, follow` toutes les pages `/news/` de moins de 200 mots et les retirer du sitemap. Les pages restent en ligne pour les visiteurs. Le sitemap passe d'environ 17 700 URL à quelques centaines.
- **[Claude]** Pour les nouveaux articles de 250 à 450 mots : source citée avec lien, et indexation réservée à ceux qui apportent une donnée propre au site (Ronaldo, Al Nassr, Saudi Pro League, course au record). Les autres restent lisibles mais en `noindex`. Trente réécritures par jour d'articles tiers, même plus longues, restent du contenu produit en masse.
- **[Claude]** Corriger l'accueil : langue déclarée, titre et description dans la même langue ; retirer les hreflang vers `?lang=` ; retirer la mention du concours tant qu'il n'est pas relancé.
- **[Claude]** Créer de vraies URL par langue, mais seulement pour l'accueil, `/goals` et les pages de référence : `/` en anglais (x-default), `/fr/`, `/es/`, `/ar/`, avec hreflang réciproques. Environ 80 fichiers, pas 70 000.
- **[Claude]** Données structurées : garder `Dataset` sur `/goals`, ajouter `SportsEvent` sur la page du prochain match, `FAQPage` seulement là où les questions sont visibles à l'écran, `dateModified` exact partout.
- **Discover et Google News** : ne rien en attendre. Google News n'accepte plus de candidature et écarte les réécritures ; Discover exige une autorité que le site n'a pas. Ajouter `max-image-preview:large` et des cartes de 1 200 px de large ne coûte rien, c'est tout.

**Effet secondaire utile.** Le plan gratuit de Cloudflare Pages limite un déploiement à 20 000 fichiers. Le dossier local compte environ 36 600 pages d'actualité et 26 000 cartes : l'élagage devient de toute façon nécessaire. À vérifier aussi : le quota mensuel de déploiements, avec des bots qui publient toutes les 30 minutes.

**Indicateurs.** Pages indexées valides, impressions et clics Google, apparition d'une action manuelle ou non.

**Choix à trancher par Omar.** Garder l'actualité large pour les visiteurs tout en la sortant de l'index, ou réduire franchement le volume publié. Je recommande la première option maintenant et un bilan en mars.

### Levier 2 — Pages de référence à forte intention (impact fort, effort moyen, gratuit)

**Pourquoi.** Les gens cherchent un chiffre, une date, une comparaison. Le site possède la donnée (991 buts structurés), mais pas les pages qui répondent à ces questions en HTML statique, par langue.

**Pages à créer [Claude], dans cet ordre.**

| Priorité | Page | Ce qu'elle contient |
|---|---|---|
| 1 | Ronaldo : combien de buts ? | Le chiffre dans le titre et la première phrase, mis à jour par le bot, avec la date |
| 2 | Quand le 1000e but ? | Trois scénarios datés, le calendrier d'Al Nassr, recalcul après chaque match |
| 3 | Prochain match de Ronaldo | Date, heure locale du visiteur, compétition, diffuseurs légaux par pays |
| 4 | Comment nous comptons | Sources, matchs officiels retenus, écarts connus avec d'autres décomptes |
| 5 | Une page par but, de 990 à 1000 | Adversaire, minute, type de but, contexte du match |
| 6 | Buts par club | Sporting, Manchester United, Real Madrid, Juventus, Al Nassr, Portugal |
| 7 | Buts par saison et par compétition | Tableaux statiques tirés de `goals-data.json` |
| 8 | Ronaldo et Messi : les buts comparés | Chiffres sourcés et datés |
| 9 | Pelé, Romário et les « 1000 buts » | Pourquoi leurs totaux sont contestés, ce qui distingue celui de Ronaldo |
| 10 | Records, triplés, penalties, coups francs, têtes | Une page par thème |

La page 4 est stratégique : elle rend le chiffre citable par la presse et par les assistants IA. Elle couvre aussi un risque réel : **si les grands médias comptent un but de plus ou de moins que le site, le 1000e « officiel » tombera un autre soir que le nôtre.** Il faut aligner le décompte sur le consensus (ESPN, Transfermarkt, RSSSF) avant 995 et documenter tout écart.

**Règles.**
- Chaque page s'ouvre sur la réponse, suivie d'un tableau statique et de la date de mise à jour.
- Chaque page renvoie vers deux autres pages et vers l'inscription à l'alerte.
- Langues : anglais et français d'abord, arabe et espagnol la semaine suivante. Pour l'arabe, viser les formulations réellement tapées (« كم هدف سجل رونالدو », « متى الهدف 1000 ») et faire relire par Omar.
- Les chiffres sur Pelé, Romário et Messi sont à vérifier à la source au moment de l'écriture. Ne rien écrire de mémoire.
- Les volumes de recherche cités dans `MARKETING_STRATEGY.md` n'ont pas de source : ne pas bâtir de prévision dessus. Search Console donnera les vraies requêtes.

**Indicateurs.** Impressions par page, position moyenne, sessions organiques par langue, pages par session (cible : 1,8).

### Levier 3 — Assistants IA et Bing (impact fort, effort faible, gratuit)

**Pourquoi.** C'est déjà 59 % du trafic (Bing 235, ChatGPT 207, DuckDuckGo 60). ChatGPT s'appuie sur l'index de Bing : soigner Bing, c'est soigner les deux.

**Actions [Claude].**
- Vérifier que le chiffre du compteur est présent dans le HTML servi, pas seulement injecté en JavaScript.
- Ajouter sur chaque page de référence un paragraphe autonome et daté : « Au 16 décembre 2026, Cristiano Ronaldo compte 991 buts en carrière. »
- Garder IndexNow à chaque but (déjà en place) et y ajouter les pages de référence modifiées.
- Laisser les robots des assistants autorisés, comme aujourd'hui. Ajouter un `llms.txt` qui pointe vers `stats.json` et la page de méthode : effet non prouvé, mais dix minutes de travail.
- Documenter `stats.json` comme source ouverte (il est déjà accessible à tous les domaines).
- Sur les pages d'arrivée, proposer une suite aux visiteurs pressés : prochain match, pronostic, alerte.

**Indicateurs.** Sessions ChatGPT, Perplexity, Copilot ; clics Bing ; pages par session de ces sources.

### Levier 4 — Rétention : transformer chaque visiteur en abonné (impact fort, effort moyen)

**Pourquoi.** Avec 97 % de nouveaux visiteurs, le pic du jour J sera perdu si rien ne les retient. C'est l'actif le plus durable du projet.

**Actions.**
- **Alerte e-mail du 1000e but.** Une seule promesse : « Un e-mail, le soir où il marque le 1000e. » **[Omar]** crée le compte chez le prestataire ; **[Claude]** corrige la règle `form-action`, active `newsletter.js`, place le formulaire sous le compteur. Coût : gratuit jusqu'à un plafond (une centaine d'abonnés chez Buttondown, environ 9 $ par mois au-delà ; plafonds actuels à vérifier, MailerLite et Brevo ont des paliers gratuits plus larges).
- **Vraies notifications push.** Le `sw-notify.js` actuel interroge `stats.json` par minuterie ; le navigateur arrête ce type de script en arrière-plan, donc il ne préviendra personne. Il faut un vrai envoi push : soit un service à palier gratuit comme OneSignal (**compte à créer par Omar**), soit un petit Worker Cloudflare gratuit **[Claude]**.
- **Calendrier abonnable.** Un fichier `.ics` « Matchs de Ronaldo », mis à jour par le bot. Gratuit, rare chez les concurrents, et il remet le site dans l'agenda du fan **[Claude]**.
- **Pronostic du 1000e.** Match, minute, type de but. Participation par e-mail, sans connexion Google ni Firebase. Je recommande aucun lot de valeur, ou un lot de moins de 50 €, avec un règlement écrit : un concours avec lot engage des obligations légales selon le pays. Décision et dépense éventuelle : **[Omar]**.
- **Telegram.** Le code d'envoi existe déjà (`notify.py`). **[Omar]** crée le canal public et fournit le jeton ; **[Claude]** branche l'alerte de but.

**Indicateurs.** Taux d'inscription par session (cible : 3 à 5 % sur l'accueil), abonnés par canal, part de visiteurs connus (cible : 15 %).

### Levier 5 — Liens et presse : faire reprendre le compteur (impact fort si ça prend, effort moyen, gratuit)

**Pourquoi.** Sans liens entrants, Google ne fera pas remonter le site à temps, et c'est la seule voie crédible vers le scénario haut.

**Actions.**
- **[Claude]** Widget : une page `/embed/counter` légère, avec lien de retour visible, une exception d'en-têtes pour autoriser l'intégration, et une page « Intégrer le compteur » avec le code à copier, en quatre langues.
- **[Claude]** Kit presse : la méthode de comptage, le jeu de données téléchargeable, trois graphiques typographiques libres de reprise avec crédit, un contact.
- **[Claude rédige, Omar envoie de son adresse]** Trente messages courts et personnalisés, en deux vagues (à 995, puis à 998). Angle : « le compteur indépendant qui documente chaque but, avec ses sources ». Cibles :
  - Portugal : A Bola, Record, O Jogo, Maisfutebol.
  - Monde arabe : Kooora, Yallakora, FilGoal, Arriyadiyah.
  - Francophonie : So Foot, RMC Sport, rubriques « insolite ».
  - Anglophones : Planet Football, GiveMeSport, lettres d'information de statistiques.
  - Clubs de supporters d'Al Nassr et du Portugal, administrateurs de pages de fans.
- Rendement attendu, honnêtement : 30 envois, une à trois reprises.
- Ne pas ajouter soi-même le site sur Wikipédia : conflit d'intérêts, retrait quasi certain.

**Indicateurs.** Domaines référents (Search Console et Bing), sessions « referral », copies du code du widget.

### Levier 6 — Réseaux et communautés : moins de canaux, mieux tenus (impact moyen, effort élevé)

**Ce qui n'a pas marché.** L'envoi automatique d'articles vers Facebook et Instagram ; le plan à sept plateformes de `MASTER_STRATEGY.md`, jamais tenu ; les posts Reddit d'avril, aujourd'hui faux.

**Ce que je recommande : trois canaux seulement.**
- **X, les soirs de match.** Carte du but publiée dans les deux minutes, puis le compteur. Envoi automatique par les bots si le palier gratuit de l'interface de X le permet (à vérifier) ; sinon **[Omar]** publie à la main la carte générée. Pas de réponses en série sous les comptes des médias : c'est du spam.
- **Vidéos verticales de 8 à 12 secondes** (TikTok, Reels, Shorts). Uniquement typographiques : « 991. Il en reste 9. », sans image du joueur ni extrait de match. **[Claude]** génère la vidéo à chaque but et une par semaine ; **[Omar]** la publie (deux minutes par vidéo). Attente réaliste : des vues sur les plateformes, peu de clics, mais des recherches du nom « to1000 ».
- **Arabe : Telegram, chaîne WhatsApp et groupes Facebook.** Le kit `MARKETING_AR.md` et le flux `rss-ar.xml` existent. Les cartes en arabe attendent toujours la police Cairo **[Claude]**. WhatsApp n'offre pas de publication automatique : **[Omar]**, à la main, à chaque but. À retenir : le ramadan 2027 tombe à peu près du 8 février au 9 mars ; les matchs saoudiens et l'audience arabophone basculeront en soirée tardive.

**Reddit.** Les règles tiennent en quatre points :
- Un compte personnel avec un historique réel.
- Un post de données originales à 995 et un à 999, image publiée directement, lien seulement en commentaire, auteur déclaré.
- Jamais le même texte dans deux communautés.
- Aucun envoi automatique. Le robot Reddit prévu dans `MASTER_STRATEGY.md` est à abandonner : bannissement garanti.

**Coût.** Gratuit. Toute création de compte est faite par Omar.

**Indicateurs.** Abonnés par canal, vues des vidéos, sessions sociales (cible modeste : 50 à 150 par mois avant le pic), recherches de marque.

### Levier 7 — La semaine du 1000e but

**À préparer dès maintenant [Claude].**
- **Une page `/1000/` publiée tout de suite**, pour qu'elle ait le temps d'être indexée. Avant : date probable, scénarios, compte à rebours, inscription à l'alerte. Après : elle bascule seule quand `stats.json` atteint 1000 (adversaire, minute, type de but, chronologie des dix derniers).
- **Article pré-rédigé en quatre langues**, avec les champs variables laissés vides.
- **Cartes et vidéos prêtes** pour 996, 997, 998, 999 et 1000, en quatre langues.
- **Messages prêts** : e-mail, push, Telegram, X, WhatsApp, et le message presse « c'est fait, voici les données ».

**Détection et charge.**
- À partir de 998, le bot de surveillance interroge ESPN chaque minute pendant les matchs (cinq aujourd'hui), et la page relit `stats.json` toutes les 30 secondes.
- Les bots d'actualité sont suspendus pendant les matchs où le 1000e peut tomber, pour ne pas bloquer la file de déploiement.
- Secours : **[Omar]** peut modifier `stats.json` depuis GitHub sur son téléphone.
- Charge : le site est statique derrière le réseau de Cloudflare, il encaissera. Le point fragile est le délai de déploiement de 2 à 4 minutes, pas le serveur.
- **But annulé par l'arbitrage vidéo** : afficher « but en cours de validation » pendant cinq minutes. L'e-mail et le push ne partent qu'après confirmation.

**Minutage du jour J.**

| Délai | Action | Qui |
|---|---|---|
| 0 à 2 min | Le compteur bascule, la page `/1000/` change d'état | Bots |
| 5 min | Push, Telegram, carte sur X | Bots |
| 5 à 10 min | WhatsApp, vidéo verticale | Omar |
| 10 min | E-mail aux abonnés, après confirmation du but | Bots, validation d'Omar |
| 15 min | IndexNow, demande d'indexation dans Search Console | Claude, Omar |
| 30 à 60 min | Message à la presse, post Reddit de données | Omar |
| Lendemain | Récapitulatif, résultat du pronostic | Claude |
| J+3 | Page « Et maintenant ? » : prochains repères, archive des 1000 buts | Claude |

**Indicateurs.** Sessions en 48 heures, inscriptions pendant le pic, taux d'ouverture de l'e-mail, délai entre le but et la mise à jour.

---

## 4. Monétisation

**Franchise d'abord.** Au trafic actuel, la publicité rapporte moins d'un euro par mois. L'audience est mondiale, avec une forte part de pays où les annonceurs paient peu : compter 0,50 à 2 € pour 1 000 sessions en moyenne, 3 à 8 € pour le trafic d'Europe de l'Ouest et d'Amérique du Nord.

| Option | Revenu réaliste | Prérequis | Risques | À faire avant le pic |
|---|---|---|---|---|
| **AdSense** | 250 sessions : < 1 €. 5 000 : 3 à 15 €. Pic de 15 000 : 10 à 60 € | Compte, `ads.txt`, bandeau de consentement certifié par Google pour l'Europe | Refus pour « contenu de faible valeur » tant que le stock `/news/` est indexé ; l'examen prend de quelques jours à plusieurs semaines | Déposer la demande début janvier, après nettoyage et dix pages de référence. Emplacements déjà codés (`ads.js`, éteints) |
| **Ezoic, Mediavine, Raptive** | Meilleur rendement, mais hors de portée | Seuils de trafic bien au-dessus du niveau actuel (à vérifier, ils changent souvent) | Scripts lourds, perte de vitesse | Rien. À réévaluer au-delà de 10 000 sessions par mois |
| **Affiliation maillots et produits officiels** | 5 000 sessions : 0 à 20 €. Pic : 10 à 80 € | Compte affilié (Amazon ou boutique sportive), mention « lien affilié » | Commissions de 1 à 5 %, cookies courts | Une page « Maillots et objets officiels », liens marqués `sponsored` |
| **Affiliation diffusion légale** | Faible, et variable selon le pays | Programme affilié du diffuseur, s'il existe là où vit le visiteur | Droits différents par pays, information vite périmée | Tableau des diffuseurs sur la page « Prochain match », liens affiliés là où ils existent |
| **Billetterie** | Quasi nul | — | Audience trop dispersée, revendeurs douteux | Ne pas faire |
| **Paris sportifs** | Élevé en théorie | Licences par pays | Illégal ou très encadré dans beaucoup de pays visés ; incohérent avec la ligne éditoriale, qui écarte déjà ces contenus | Ne pas faire |
| **Produits à la demande** | 5 à 30 ventes sur le pic, soit 30 à 200 € de marge | Boutique d'impression à la demande, visuels typographiques (« 1000 », « J'ai compté ») | Nom, visage, signature ou « CR7 » sur un objet vendu : atteinte à la marque et au droit à l'image | Deux ou trois visuels prêts à 996 ; boutique ouverte par Omar |
| **Dons** | 0 à 50 € | Compte Ko-fi ou équivalent | Aucun | Un lien discret « Soutenir le compteur » |
| **Parrainage** | 100 à 300 € ponctuels, seulement après une reprise presse | Statistiques prouvées, kit média d'une page | Marque inadaptée, temps de prospection | Préparer la page « Partenaires » ; démarcher seulement au-delà de 5 000 sessions par mois |
| **Licence du widget** | 0 € | — | Le faire payer tuerait les liens entrants | Le donner contre un lien |

**Lecture d'ensemble.** Total réaliste jusqu'à J+90 : 50 à 500 € dans le scénario médian. Il faut donc préparer la monétisation avant le pic pour ne pas le gaspiller, sans rien lui sacrifier : pas de publicité au-dessus du compteur, pas de fenêtre intrusive le jour J. La valeur durable est ailleurs : la liste d'abonnés, les liens, et un site capable de devenir « l'archive des 1000 buts ».

**Budget.**
- **Gratuit** : tout le plan, sauf dépassement des paliers gratuits.
- **Moins de 50 € par mois** : prestataire e-mail au-delà du palier gratuit (environ 9 à 15 €) ; un lot de pronostic éventuel.
- **Au-delà** : rien de recommandé. Pas de publicité payante : le coût d'acquisition dépasserait de loin le revenu par visiteur.

---

## 5. Calendrier

### Semaine par semaine jusqu'à mi-février

| Semaine | Match | Travail |
|---|---|---|
| 16-22 déc. | — | Search Console et Bing vérifiés. `noindex` sur le stock mince, sitemap réduit. Accueil corrigé. Quatre premières pages de référence en anglais et français. Événements GA4. Compte e-mail créé, formulaire activé |
| 23-29 déc. | 27 : Al Wasl | Page `/1000/`. Pages par but. URL par langue (arabe, espagnol). Telegram branché. Première vidéo verticale. Calendrier `.ics` |
| 30 déc.-5 janv. | 1er : Al Hilal | Le derby est le plus gros rendez-vous avant le 1000e : carte et vidéo spéciales, test complet de la chaîne d'alerte. Widget et page « Intégrer ». Demande AdSense |
| 6-12 janv. | 7 : Al Fateh ; 11 : Al Kholood | Pages clubs, saisons, comparaisons. Vrai push en ligne. Premier bilan Search Console : l'index se nettoie-t-il ? |
| 13-19 janv. | 15 : Al Riyadh | Kit presse. Liste des trente contacts. Pronostic relancé. Cartes arabes (police Cairo) |
| 20-26 janv. | 21 : Al Ettifaq | Records et pages thématiques. Page affiliation. Visuels pour produits |
| 27 janv.-2 févr. | 29 : Al Taawoun | Répétition générale du jour J sur un environnement de test. Messages pré-rédigés validés par Omar |
| 3-9 févr. | 8 : Al-Shamal | Début du ramadan vers le 8 : horaires de publication arabes décalés en soirée |
| 10-16 févr. | 15 : Shabab Al Ahli | Bilan : trafic, abonnés, index Google. Ajustement des objectifs pour mars-avril |

Au rythme actuel (0,75 but par match), le compteur sera vers 997 ou 998 à la mi-février. Le 1000e est donc plus probable en mars-avril, peut-être sous le maillot du Portugal pendant la trêve internationale de mars : à intégrer dans la page de prédiction.

### Par palier de buts (ces déclencheurs priment sur les dates)

- **À 993** : alignement du décompte vérifié contre ESPN, Transfermarkt et RSSSF ; page de méthode publiée.
- **À 995** : première vague presse ; premier post Reddit de données ; pronostic ouvert ; bandeau « plus que 5 » sur toutes les pages.
- **À 996** : produits en ligne ; cartes 996 à 1000 prêtes dans les quatre langues.
- **À 998** : seconde vague presse ; surveillance ESPN à la minute ; répétition du jour J ; e-mail « c'est pour bientôt » aux abonnés.
- **À 999** : second post Reddit ; bots d'actualité suspendus pendant les matchs ; Omar disponible à chaque coup d'envoi ; publicité limitée à des emplacements non intrusifs.
- **À 1000** : minutage de la section 3, levier 7.
- **J+1 à J+7** : récapitulatif, résultat du pronostic, remerciements aux abonnés, relance des médias qui ont cité le site.
- **J+30** : repositionnement en « archive des 1000 buts », avec un nouveau repère (les buts suivants, les records restants). Décision sur le volume d'actualité, chiffres à l'appui.

---

## 6. Tableau de bord GA4

**Événements à créer [Claude dans le code], puis à marquer comme événements clés [Omar dans GA4].**

| Événement | Déclencheur |
|---|---|
| `newsletter_signup` | Formulaire d'alerte envoyé |
| `push_optin` | Notification acceptée |
| `calendar_subscribe` | Clic sur le calendrier `.ics` |
| `contest_entry` | Pronostic envoyé |
| `widget_copy` | Code d'intégration copié |
| `share_click` | Partage d'une carte ou d'une page |
| `affiliate_click` | Clic sur un lien affilié (avec le partenaire en paramètre) |
| `goals_filter_use` | Filtre utilisé sur `/goals` |
| `lang_switch` | Changement de langue |

**Réglages [Omar].** Filtre de trafic interne (le Canada fausse les chiffres) ; dimension personnalisée « langue de la page » ; une annotation à chaque but.

**À regarder chaque lundi, dix minutes.**
- Sessions par canal : organique Google, organique Bing, assistants IA, direct, social, referral.
- Search Console : pages indexées, impressions, clics, les vingt premières requêtes.
- Taux d'inscription par session, abonnés cumulés par canal.
- Pages par session et part de visiteurs connus.
- Sessions le jour d'un but comparées à un jour ordinaire : c'est le meilleur indicateur avancé du pic du jour J.

La page `dashboard.html` et le script `collect_metrics.py` existent déjà : y ajouter ces lignes plutôt que créer un nouvel outil.

---

## 7. Les 10 actions prioritaires de cette semaine

1. **[Omar]** Vérifier le site dans Google Search Console et Bing Webmaster Tools ; relever « Actions manuelles » et « Pages ». Gratuit, 20 minutes.
2. **[Claude]** Passer le stock `/news/` mince en `noindex, follow` et réduire le sitemap aux pages utiles.
3. **[Claude]** Corriger l'accueil (langue, titre, hreflang), retirer les hreflang vers `?lang=` sur `/goals`, retirer la mention du concours des métadonnées.
4. **[Claude]** Publier quatre pages de référence en anglais et en français : combien de buts, quand le 1000e, prochain match, comment nous comptons.
5. **[Claude]** Publier la page `/1000/` dans son état « avant » et la page du but 991.
6. **[Omar]** Créer le compte du prestataire e-mail (gratuit au départ) et transmettre l'adresse du formulaire. **[Claude]** corrige `form-action` et active l'alerte sous le compteur.
7. **[Claude]** Poser les neuf événements GA4. **[Omar]** les marque comme événements clés et filtre le trafic interne.
8. **[Claude]** Renforcer Bing et les assistants IA : chiffre présent dans le HTML, paragraphe daté, `llms.txt`, IndexNow étendu aux pages de référence.
9. **[Omar]** Créer le canal Telegram public et fournir le jeton ; décider d'arrêter l'envoi automatique vers Facebook et Instagram. **[Claude]** branche l'alerte de but.
10. **[Claude]** Construire le widget `/embed/counter` et la page « Intégrer le compteur », avec l'exception d'en-têtes nécessaire.

---

## 8. Ce qu'il ne faut PAS faire

- **Publier plus d'articles IA pour « nourrir Google ».** C'est la cause probable du blocage. Risque : action manuelle pour contenu produit en masse, longue à lever.
- **Supprimer d'un coup les 17 688 pages.** Des milliers d'erreurs 404 brouillent le signal. Le `noindex` d'abord, la suppression ensuite et par lots, ce qui règle aussi la limite de fichiers.
- **Acheter des liens, des abonnés ou des avis.** Pénalité Google, comptes fermés, argent perdu.
- **Automatiser Reddit, ou y coller le même texte partout.** Bannissement du compte et du domaine.
- **Répondre en série sous les comptes de médias sur X.** Suspension pour spam.
- **Utiliser « CR7 », le nom, le visage, la signature ou une photo sur un logo, un produit ou une publicité.** Marque déposée, droit à l'image, droits des agences photo. Le nom dans un texte éditorial reste permis ; sur un objet vendu, non. Garder la mention « site de fan non officiel » sur chaque page, widget compris.
- **Intégrer des extraits vidéo de matchs sans droits.** Retraits et risque de suspension de l'hébergement.
- **Activer la publicité sans bandeau de consentement certifié.** Suspension du compte AdSense en Europe.
- **Mettre de la publicité au-dessus du compteur ou une fenêtre intrusive le jour J.** On perd l'inscription, qui vaut plus que l'affichage.
- **Lancer un concours avec lot sans règlement.** Obligations légales variables selon le pays.
- **Annoncer le 1000e sur une détection non confirmée.** Un but annulé après un e-mail envoyé détruit la seule chose que le site vend : la fiabilité du chiffre.
- **Promettre dans les métadonnées ce que la page n'offre pas** (concours, vidéo de chaque but). Données structurées trompeuses, perte de confiance.
- **S'ajouter soi-même sur Wikipédia.** Retrait et signalement.
- **Ouvrir sept plateformes à la fois.** C'est ce qui a été planifié en mai et qui n'a pas tenu. Trois canaux tenus valent mieux.
- **Compter sur Google Discover, Google News ou un parrain avant le pic.** Aucun n'est atteignable à ce niveau d'autorité et de trafic.
