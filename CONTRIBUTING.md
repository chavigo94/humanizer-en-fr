# Contribuer / Contributing

Les contributions les plus utiles sont les cas où la réécriture a changé un fait, et les motifs français bien documentés.

Un motif a besoin de quatre choses : un exemple réel, une correction qui n'ajoute aucun fait, la raison du changement et le cas
où il faut le garder. Un mot interdit sans contexte sera refusé.

Avant une pull request : `python -m unittest discover -s tests`. Si vous ajoutez un motif, mettez à jour les totaux dans
`SKILL.md`, `README.md` et `tests/test_check.py`.

Les techniques destinées à tromper un détecteur (caractères invisibles, fautes volontaires, réglage sur un score) sont hors sujet.

*English: the most useful reports are rewrites that changed a fact. A pattern needs a real example, a repair that adds no
fact, a reason, and a case where it should stay. Run the tests before opening a pull request. Detector-evasion techniques
are out of scope.*
