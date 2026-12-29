# Humanizer FR/EN

**Réécrit les textes qui sonnent « IA », puis vérifie qu'aucun chiffre, aucune citation ni aucun lien n'a bougé.**

*[English below](#english)*

![Avant : un paragraphe gonflé de formules. Après : les mêmes faits en deux phrases, avec contrôle des nombres.](assets/demo.svg)

Un skill pour Claude Code et les agents qui lisent le format `SKILL.md`. Français et anglais, sans dépendance, licence MIT.

## Installation

```text
/plugin install humanizer-en-fr --marketplace chavigo94/humanizer-en-fr
```

Ou copiez ce dossier dans `~/.claude/skills/humanizer` (Windows : `%USERPROFILE%\.claude\skills\humanizer`). Le script de contrôle
demande Python 3 ; sans lui, l'agent compare à la main.

## Utilisation

| Vous voulez | Écrivez |
|---|---|
| Une réécriture | `Humanise ce texte : …` |
| Votre style | `Humanise ce texte dans ma voix. Échantillon : …` |
| Un avis seulement | `Audite ce texte sans le réécrire : …` |
| Comprendre les choix | `Humanise et montre les changements : …` |
| Corriger un fichier | `Humanise la prose de article.md` |
| Un profil réutilisable | `Crée mon profil de voix à partir de ces trois textes : …` |

Exemples complets : [article français](examples/article-fr-avant.md) → [réécriture](examples/article-fr-apres.md),
[billet anglais](examples/blog-en-avant.md) → [réécriture](examples/blog-en-apres.md).

## Ce qu'il y a dedans

- **[42 motifs français](references/fr.md)**, dont les calques de l'anglais, le participe présent final et les connecteurs en série
- **[32 motifs anglais](references/en.md)**, chacun avec sa correction
- **[Des règles par genre](references/genres.md)** : courriel, LinkedIn, rapport, lettre de motivation, documentation, discours, juridique…
- **[Un profil de voix](references/voice.md)** tiré de vos propres textes, qui passe avant les motifs
- **[Un mode universitaire](references/academic.md)** : terminologie, citations, prudence des conclusions
- **[Un contrôle de fidélité](scripts/check.py)**, testé automatiquement

## Le contrôle de fidélité

Un texte plus fluide qui change « pourrait » en « est » est un texte faux. Le script compare l'original et la réécriture :

```bash
python scripts/check.py avant.txt apres.txt
```

`!!` signale un nombre, une citation, une référence, un lien ou du code modifié. `??` signale ce qu'il faut relire : prudence,
négations, conditions, noms propres. Avec un seul fichier, il liste les formules types et décrit le rythme.

Ses limites : il compare des formes, pas du sens. Une phrase peut dériver sans qu'un chiffre change. Relisez.

## Pas un outil contre les détecteurs

Aucun score n'est promis. Les détecteurs se trompent aussi sur des textes humains :
[une étude de 2023](https://arxiv.org/pdf/2304.02819) les a vus classer comme générés plus de la moitié des essais TOEFL de
non-anglophones. Le skill n'emploie ni fautes volontaires ni caractères invisibles, et ne maquille pas un devoir généré par IA en
travail personnel : il aide l'étudiant à écrire le sien.

## English

Rewrites AI-sounding French and English prose in the author's voice, then checks that no number, quotation, citation or link
moved. It includes 32 English and 42 French patterns, genre rules, a reusable voice profile, an academic mode and a tested
fidelity checker.

Ask `Humanize this: …`, `Humanize this in my voice. Sample: …`, or `Review this without rewriting it: …`. Install with the
command above, or copy this folder to `~/.claude/skills/humanizer`.

It promises no detector score. The checker compares forms, not meaning, so read the result before you publish it.

## Contribuer / Contributing

Un fait changé, un motif manquant ? Voir [CONTRIBUTING.md](CONTRIBUTING.md).

## Sources

[blader/humanizer](https://github.com/blader/humanizer) (MIT) et [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh) (MIT)
pour l'approche et une partie des motifs ; Wikipédia pour les
[indices en anglais](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) et
[en français](https://fr.wikipedia.org/wiki/Aide:Identifier_l%27usage_d%27une_IA_g%C3%A9n%C3%A9rative). [Licence MIT](LICENSE).
