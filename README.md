# blib

Site du festival de bière BLIB, [festivalbieresbordeaux.fr](https://festivalbieresbordeaux.fr/).
Fait avec [Hugo](https://gohugo.io/) ; chaque push sur `main` est vérifié puis mis en ligne.

## Mettre à jour le contenu

Ne modifier que ces fichiers, jamais les templates :

| Quoi | Où |
| --- | --- |
| Dates, lieu, textes, liens, billetterie | `hugo.toml` (commenté en français) |
| Liens de l'en-tête et du pied de page | `hugo.toml`, `[[menus.…]]` |
| Programme de la semaine, lieux sur la carte | `data/programme.yaml`, `data/venues.yaml` |
| Exposants | `data/exhibitors.yaml` + logo dans `static/images/logos/` |
| Partenaires | `data/partners.yaml` + logo dans `assets/images/partners/` |
| FAQ | `data/faq.yaml` |
| Pages longues (adhésion, prévention, mentions légales…) | `content/` (Markdown) |

- Les dates s'écrivent une seule fois dans `hugo.toml` ; les textes les reprennent avec des jetons comme `{final}` (liste en haut du fichier).
- Chaque fichier de `data/` commence par un exemple commenté à copier.
- Une liste pas encore annoncée affiche un encadré « Bientôt ».
- Logos : `python3 scripts/trim_logo.py logo.png nom` (exposant), avec `--partner` pour un partenaire.

Avant de pousser : `make site` (aperçu sur http://localhost:1313), puis `make test`.

## Docs

- [Développement](docs/dev.md) : architecture, lancer et tester
- [Installation](docs/setup.md) : accès git, domaine, référencement Google
