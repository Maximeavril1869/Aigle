# Architecture d’Aigle

Application web statique, sans bibliothèque ni compilation côté navigateur.

| Chemin | Rôle |
|---|---|
| `index.html` | Page unique, `APP_VERSION` |
| `sw.js` | Hors ligne ; `VERSION` = `APP_VERSION` ; liste produite par `outils/liste.py` |
| `js/regles.js` | **Logique pure** : carte, construction, services, production, mois, commerce, dieux, âges, crises, troupes, expéditions, colonies. Tous les chiffres d’équilibre sont en tête |
| `js/donnees.js` | **Contenu** : augures, événements, missions, rangs |
| `js/rendu.js` | Canvas : sol calculé par morceaux, routes, objets triés, figurants, navires, effets, caméra |
| `js/panneaux.js` | Panneaux et fiches (HTML) |
| `js/app.js` | Doigts, outil en main, dialogues, sauvegardes, titre, boucle |
| `js/icones.js`, `js/son.js` | Pictogrammes et emblèmes des dieux ; lyre et bruitages |
| `js/atlas.js`, `img/`, `icons/` | **Produits**, ne pas modifier à la main |
| `outils/trace.c` | Lanceur de rayons (soleil, ciel, matières) ; `volumes.py` décrit les formes |
| `outils/batiments.py` | Bâtiments, arbres, rochers → `cite.webp`, `ombres.webp` |
| `outils/unites.py` | Habitants, soldats, monstres, navires → `gens.webp`, puis `atlas.js` (à lancer après `batiments.py`) |
| `tests/regles.test.js` | `node --test tests/regles.test.js` |
| `tests/robot.js`, `tests/missions.js` | Robot bâtisseur : équilibre sur 20 ans et plus, missions |
| `tests/e2e.py` | Partie au doigt sur quatre écrans |

## Temps et état

Un pas = 1/10 s, un mois = 80 pas (8 s en vitesse 1). `Regles.E` est l’état complet, sauvé tel quel ; le terrain est recalculé depuis `graine` et `type`, moins les arbres coupés. **Changer `carte()` casse les parties sauvées** : ajouter alors un numéro de génération.
Le hasard vient de `E.g` : une partie rechargée continue à l’identique.

Sauvegardes : `aigle:v1:index` (liste), `aigle:v1:p:<id>` (parties), `aigle:v1:profil` (missions faites), `aigle:v1:son`.

## Gestes

Dans `app.js`. Rien en main : un doigt = la carte. Outil en main : un doigt = l'outil (tracé, ou bâtiment qui glisse : `glisse`, `defile`), deux doigts = la carte.

## Services

Un service (eau, agora, guet, dieux, médecins, culture) s’étend le long des routes jusqu’à `p` cases (`nappe`). Les figurants sont décoratifs ; les porteurs sont réels.

## Ajouter

- Un bâtiment : une ligne dans `B`, un dessin dans `batiments.py`, relancer les deux outils de dessin.
- Un augure ou un événement : `donnees.js` ; un augure passif se lit dans `regles.js` par `aug('cle')`.
- Puis `python3 outils/liste.py`, version + 1 dans `index.html` et `sw.js`, tests.
