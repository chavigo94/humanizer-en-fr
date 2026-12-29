#!/usr/bin/env python3
"""Check that a rewrite kept the facts of its draft (French and English).

Usage:
  python check.py before.txt after.txt [--json]   compare a draft and its rewrite
  python check.py text.txt [--json]               list stock patterns and rhythm of one text

Exit codes: 0 = protected details match, 1 = differences to review, 2 = usage or read error.
!! marks a protected detail that changed. ?? marks something to reread.
This is not an AI detector and does not prove that the meaning was preserved.
"""
import json
import re
import statistics
import sys
from collections import Counter

NUMBER = re.compile(r"(?<![\w.,])[-+]?\d+(?: \d{3}(?!\d))*(?:[.,:/]\d+)*(?: ?%)?")
URL = re.compile(r"https?://[^\s<>\"»)\]]+")
QUOTE = re.compile(r"«\s*([^»]+?)\s*»|“([^”]+)”|\"([^\"\n]+)\"")
CITATION = re.compile(
    r"\\cite\w*\{[^}]+\}|\[\d+(?:\s*[,–-]\s*\d+)*\]|\([^()\n]*\b(?:1[5-9]|20)\d{2}[a-z]?\b[^()\n]*\)"
)
CODE = re.compile(r"```.*?```|`[^`\n]+`", re.S)
HEADING = re.compile(r"^#{1,6} .*$", re.M)
LIST_MARKER = re.compile(r"^\s*\d+[.)]\s+", re.M)
SENTENCE_END = re.compile(r"(?<=[.!?…])[\"»”)]*\s+(?=[«\"“(]?\s*[A-ZÀ-ÖØ-Þ\d])|\n\s*\n")
# A capitalised word that follows a lowercase word or a comma is probably a name.
NAME = re.compile(r"(?<=[a-zà-öø-ÿ,;] )(?:[LlDd]')?([A-ZÀ-ÖØ-Þ][\w'-]+(?: [A-ZÀ-ÖØ-Þ][\w'-]+)*)")
NOT_NAMES = {"I", "I'm", "I've", "I'd", "I'll"}

SIGNALS = {
    "incertitude / hedges": r"\b(?:peut-être|peu(?:t|vent)|pourrai(?:t|ent)|semble(?:nt)?|suggèren?t?|probablement|sans doute|environ|may|might|could|perhaps|probably|seems?|appears?|suggests?|about|roughly)\b",
    "négations / negations": r"\b(?:ne|sans|aucune?|jamais|not|never|no|none|without|cannot)\b|\bn'|n't\b",
    "conditions / conditions": r"\b(?:si|sauf|à condition|à moins|tant que|if|unless|except|provided|only)\b",
}

PATTERNS = {
    "annonce / announcement": r"il est (?:important|essentiel|crucial) de (?:noter|souligner|rappeler)|il convient de (?:noter|souligner)|force est de constater|it(?:'s| is) (?:important|worth) (?:to note|noting)|here's the thing|let's (?:dive|unpack)|plongeons",
    "ouverture / opener": r"à l'ère d[ue]|dans un monde (?:en|où)|de nos jours|in today's|in an era|que vous soyez|whether you're",
    "faux contraste / false contrast": r"non seulement|ce n'est pas (?:juste|seulement|qu|un simple)|not (?:just|only|merely)|isn't (?:just|merely)",
    "emphase / inflation": r"\bvéritables?\b|incontournable|\bcrucia\w+|enjeux? majeurs?|rôles? (?:clés?|essentiels?|crucia\w+)|\bpivotal\b|\btestament to\b|game.chang\w+|\bseamless\w*|\bdelv\w+|\btapestry\b|cutting.edge|révolutionn\w+",
    "commentaire final / trailing comment": r", (?:soulignant|témoignant|illustrant|reflétant|renforçant|highlighting|underscoring|reflecting|showcasing|emphasizing)\b",
    "autorité vague / vague authority": r"de nombreuses études|les experts|experts (?:say|agree)|studies (?:show|suggest)",
    "connecteur en tête / opening connector": r"(?:^|(?<=[.!?] ))(?:de plus|par ailleurs|en outre|additionally|moreover|furthermore)\b",
    "clôture / closer": r"\ben somme\b|en définitive|en conclusion|ouvr\w+ la voie|toute la différence|\bultimately\b|in conclusion|pav\w+ the way",
    "calque / anglicism": r"\bfai\w+ du sens\b|adresser (?:un|ce|le|les|des) (?:problème|défi|enjeu)|en termes de|\bimpact(?:er|e|ent|é|ée)\b",
    "résidu / chatbot residue": r"j'espère que (?:cela|ça) (?:vous |t'|te )?aide|n'hésitez pas à me|en tant qu'ia\b|i hope this helps|great question|as an ai\b|as of my last",
}


def normalise(text):
    for old, new in (("’", "'"), ("\u00a0", " "), ("\u202f", " "), ("\u2009", " ")):
        text = text.replace(old, new)
    return text


def protected(text):
    code = CODE.findall(text)
    prose = CODE.sub(" ", text)
    urls = [u.rstrip(".,;:!?") for u in URL.findall(prose)]
    bare = LIST_MARKER.sub("", URL.sub(" ", prose))
    return {
        "nombres / numbers": Counter(re.sub(r"\s", "", n) for n in NUMBER.findall(bare)),
        "citations textuelles / quotations": Counter(
            " ".join(next(g for g in m if g).split()) for m in QUOTE.findall(prose)
        ),
        "références / citations": Counter(CITATION.findall(bare)),
        "liens / links": Counter(urls),
        "code": Counter(code),
    }


def names(text):
    return {n for n in NAME.findall(HEADING.sub(" ", URL.sub(" ", CODE.sub(" ", text)))) if n not in NOT_NAMES}


def count(pattern, text):
    return len(re.findall(pattern, text, re.I | re.M))


def rhythm(text):
    prose = HEADING.sub("\n\n", URL.sub("lien", CODE.sub(" ", text)))
    sentences = [s for s in SENTENCE_END.split(prose) if s and re.search(r"\w", s)]
    lengths = [len(re.findall(r"[\w'-]+", s)) for s in sentences]
    if not lengths:
        return {"words": 0, "sentences": 0, "mean": 0, "spread": 0, "shortest": 0, "longest": 0}
    return {
        "words": sum(lengths),
        "sentences": len(lengths),
        "mean": round(statistics.mean(lengths), 1),
        "spread": round(statistics.pstdev(lengths), 1),
        "shortest": min(lengths),
        "longest": max(lengths),
    }


def audit(text):
    found = {}
    for label, pattern in PATTERNS.items():
        hits = [m.group(0).strip(" ,") for m in re.finditer(pattern, text, re.I | re.M)]
        if hits:
            found[label] = hits
    return {"patterns": found, "rhythm": rhythm(text)}


def compare(before, after):
    old, new = protected(before), protected(after)
    changes = {}
    for label in old:
        lost, added = old[label] - new[label], new[label] - old[label]
        if lost or added:
            changes[label] = {"missing": dict(lost), "added": dict(added)}
    review = []
    for label, pattern in SIGNALS.items():
        a, b = count(pattern, before), count(pattern, after)
        if a != b:
            review.append(f"{label}: {a} -> {b}")
    # Test names against the full other text, so a name moved to the start of a sentence is not reported.
    lost_names = sorted(n for n in names(before) if n not in after)
    new_names = sorted(n for n in names(after) if n not in before)
    if lost_names:
        review.append("noms disparus / names missing: " + ", ".join(lost_names))
    if new_names:
        review.append("noms ajoutés / names added: " + ", ".join(new_names))
    return {
        "protected_ok": not changes,
        "checked": {label: sum(items.values()) for label, items in old.items()},
        "changes": changes,
        "review": review,
        "patterns": {
            label: [count(p, before), count(p, after)]
            for label, p in PATTERNS.items()
            if count(p, before) or count(p, after)
        },
        "rhythm": {"before": rhythm(before), "after": rhythm(after)},
    }


def show_rhythm(label, r):
    print(
        f"  {label}: {r['words']} mots/words, {r['sentences']} phrases/sentences, "
        f"moyenne/mean {r['mean']} (écart/spread {r['spread']}, {r['shortest']}-{r['longest']})"
    )


def show_comparison(result):
    print("== Éléments protégés / protected details")
    for label, total in result["checked"].items():
        if label not in result["changes"]:
            if total:
                print(f"  OK  {label} ({total})")
            continue
        for key, title in (("missing", "disparu / missing"), ("added", "ajouté / added")):
            for item, n in result["changes"][label][key].items():
                print(f"  !!  {label}: {title}: {item}" + (f" x{n}" if n > 1 else ""))
    if result["review"]:
        print("== À relire / reread")
        for line in result["review"]:
            print(f"  ??  {line}")
    if result["patterns"]:
        print("== Formules types / stock patterns (avant -> après)")
        for label, (a, b) in result["patterns"].items():
            print(f"  {label}: {a} -> {b}")
    print("== Rythme / rhythm (description, pas un objectif / not a target)")
    show_rhythm("avant/before", result["rhythm"]["before"])
    show_rhythm("après/after", result["rhythm"]["after"])


def show_audit(result):
    print("== Formules types / stock patterns")
    for label, hits in result["patterns"].items():
        print(f"  {label}: " + " | ".join(hits))
    if not result["patterns"]:
        print("  aucune / none")
    print("== Rythme / rhythm")
    show_rhythm("texte/text", result["rhythm"])


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    as_json = "--json" in argv
    paths = [a for a in argv[1:] if a != "--json"]
    if len(paths) not in (1, 2) or any(p.startswith("--") for p in paths):
        print(__doc__)
        return 2
    texts = []
    for path in paths:
        try:
            with open(path, encoding="utf-8-sig") as handle:
                texts.append(normalise(handle.read()))
        except (OSError, UnicodeDecodeError) as error:
            print(f"Lecture impossible / cannot read {path}: {error}", file=sys.stderr)
            return 2
    single = len(texts) == 1
    result = audit(texts[0]) if single else compare(*texts)
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif single:
        show_audit(result)
    else:
        show_comparison(result)
    return 0 if single or result["protected_ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
