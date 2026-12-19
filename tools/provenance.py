#!/usr/bin/env python3
"""provenance.py - the "how was it built" requirements for submissions (since 2026-11-04).

The table exists so that anyone can see how every array was built and rebuild it. A submission
that adds arrays (claims.csv, certificates.csv, constructions.csv or external.csv) therefore
needs:

1. HOW.md in the submission folder, with three labelled parts, each non-empty:
       Construction: the construction or search method, by name
       Built from:   every base array or ingredient, by table file name or by an openly
                     licensed source; "N/A" (or "nothing", "none") when the arrays were built
                     from scratch
       Program:      the program or recipe that rebuilds it: a link to the code, or the
                     commands, with seeds and settings for a search
   Submissions opened before the rule are listed in submissions/HOW_EXEMPT.txt.
2. A named construction in every claim: "unknown" (or empty) is refused.
3. No withdrawn array as a base. The arrays withdrawn on 2026-10-27 and the related data sets
   of the CAs package (TJ2level_CAs, CAEX_CAs, TJcat) may not be ingredients or starts:
   a claim is refused when its builds_on names his array repository (web-tj), when its text names
   one of those data sets or arrays, or when the array is the same as one of them up to row,
   column and symbol permutations (fingerprint). Published METHODS (for example the CA
   Extender, caex-tjaa2021) stay allowed, credited as methods.

Standard library only. Used by check_submission.py, check_certificates.py and
check_constructions.py.
"""
import csv
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOW_FILE = "HOW.md"
HOW_PARTS = ("Construction", "Built from", "Program")
ADDING = ("claims.csv", "certificates.csv", "constructions.csv", "external.csv")
UNKNOWN = re.compile(r"^\s*(unknown|n/?a|none|\?+|-+|tbd|not known)\s*\.?\s*$", re.I)
# "Built from:" may say that there is nothing to name: an array built from scratch has no ingredients.
# These answers are accepted there (and only there), with or without a short explanation after them.
NO_INGREDIENTS = re.compile(r"^\s*(n\.?\s*/?\s*a\.?|not applicable|none|nothing|from scratch)\b", re.I)
HOW_HELP = {
    "Construction": 'a line starting "Construction:" that names the construction or search method',
    "Built from": ('a line starting "Built from:" that names every base array or ingredient (by its table '
                   'file name or an openly licensed source), or "Built from: N/A" if the arrays were built '
                   'from scratch'),
    "Program": ('a line starting "Program:" with a link to the code, or the commands or recipe that rebuild '
                'the arrays (with seeds and settings for a search)'),
}
TJ_DATA = re.compile(r"TJ2level|CAEX_CAs|TJcat|\bTJRT\b|sa-tr2012", re.I)
TJ_REPO_ID = "web-tj"


def how_exempt():
    path = os.path.join(REPO, "submissions", "HOW_EXEMPT.txt")
    if not os.path.isfile(path):
        return set()
    with open(path, encoding="utf-8") as f:
        return {ln.strip() for ln in f if ln.strip() and not ln.startswith("#")}


def how_path(subdir):
    """The folder's HOW.md, however its name is capitalised (with the extension .md), or None"""
    names = os.listdir(subdir) if os.path.isdir(subdir) else []
    found = sorted(n for n in names if n.lower() == HOW_FILE.lower() and n.endswith(".md"))
    return os.path.join(subdir, found[0]) if found else None


def how_problems(subdir, slug):
    """Problems with HOW.md for a submission folder (an empty list when it is fine or not needed)."""
    names = set(os.listdir(subdir)) if os.path.isdir(subdir) else set()
    if not names.intersection(ADDING) or slug in how_exempt():
        return []                       # an upgrade request adds no array; old submissions exempt
    # HOW.md, How.md or how.md (the link check reads *.md files, so the extension stays .md)
    found = sorted(n for n in names if n.lower() == HOW_FILE.lower() and n.endswith(".md"))
    if len(found) > 1:
        return ["the folder has %s; keep one of them (the check reads a single %s)"
                % (" and ".join(found), HOW_FILE)]
    path = os.path.join(subdir, found[0] if found else HOW_FILE)
    if not os.path.isfile(path) or os.path.islink(path):
        return ["%s is missing. Every submission that adds arrays says how they were built, so "
                "that anyone can rebuild them: a %s with the parts %s (see \"How it was built\" in "
                "submissions/README.md)" % (HOW_FILE, HOW_FILE, ", ".join('"%s:"' % p for p in HOW_PARTS))]
    text = open(path, encoding="utf-8", errors="replace").read()
    out = []
    for i, part in enumerate(HOW_PARTS):
        m = re.search(r"^[ \t#*-]*%s[ \t]*:?[ \t]*\**[ \t]*:?(.*)$" % re.escape(part), text, re.I | re.M)
        if not m:
            out.append('%s has no "%s:" part. Add %s (see "How it was built" in submissions/README.md)'
                       % (HOW_FILE, part, HOW_HELP[part]))
            continue
        # the part's text: the rest of its line plus the lines up to the next part's label
        rest = text[m.start(1):]
        nxt = [re.search(r"^[ \t#*-]*%s[ \t]*:" % re.escape(p), rest, re.I | re.M) for p in HOW_PARTS if p != part]
        cut = min([x.start() for x in nxt if x and x.start() > 0] + [len(rest)])
        body = rest[:cut].strip(" \t\r\n*:#-")
        if part == "Built from" and NO_INGREDIENTS.match(body):
            continue                    # built from scratch: N/A, none or nothing is the answer
        if len(re.sub(r"\W", "", body)) < 2 or UNKNOWN.match(body):
            out.append('%s: the "%s:" part is empty. Write %s' % (HOW_FILE, part, HOW_HELP[part]))
    return out


def construction_problem(construction):
    if not (construction or "").strip() or UNKNOWN.match(construction):
        return ("construction must name the construction or search that produced the array; "
                "\"unknown\" is not accepted (since 2026-11-04)")
    if TOOL_ONLY.search(construction) and not NAMED.search(construction):
        return ("construction names only the program or package that ran it (%r); name the construction "
                "itself, for example the CAs label's method (since 2026-11-28)" % construction)
    return None


def credit_problem(credit):
    """credit must name real people (submissions/README.md, rule 5): no anonymous or pseudonymous credit
    (since 2026-11-28)"""
    c = (credit or "").strip()
    # R writes NA for an empty cell; the surname Na beside a given name is fine
    if not c or re.fullmatch(r"(?i)n\.?a\.?|nan|null", c) or re.search(r"\bNA\b", c):
        return "credit is empty; name the person or people responsible, by their real names"
    if ANON.search(c):
        return ("credit %r is anonymous or a pseudonym; credit goes to real people by their real names, and "
                "anonymous or pseudonymous submissions are not accepted (since 2026-11-28)" % c)
    return None


ANON = re.compile(r"\b(anonymous|anon|pseudonym\w*|unknown|withheld|not given|n/a|none|nobody|someone|"
                  r"identity known to the maintainer)\b", re.I)


TOOL_ONLY = re.compile(r"^\s*(the\s+)?(construction\s+)?(function|program|script|code|tool|engine|package)\b|"
                       r"\b(function|functions) of the R package\b|^\s*(built|made|generated) (with|by|in) ", re.I)
NAMED = re.compile(r"construction of |orthogonal array|hash family|cyclotom|paley|bose|bush|starter|product|"
                   r"fus(e|ing)|anneal|tabu|search|derive|power|roux|doubling|extension|augment", re.I)


def tj_codes():
    """The names of the withdrawn arrays (ca<N>.<t>.<v>.<k>) from the two fingerprint lists."""
    codes = set()
    for name in ("withdrawn_fingerprints.csv", "tj_fingerprints.csv"):
        path = os.path.join(REPO, "table", name)
        if os.path.isfile(path):
            with open(path, newline="", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    codes.update(re.findall(r"ca\d+\.\d+\.\d+\.\d+", r.get("source_detail", "")))
    return codes


_CODES = None


def tj_text_problem(raw):
    """A refusal text when a claim's fields name a withdrawn array or its repository as a base."""
    global _CODES
    if _CODES is None:
        _CODES = tj_codes()
    ids = [x.strip() for x in (raw.get("builds_on") or "").split(";")]
    if TJ_REPO_ID in ids:
        return ("builds_on names web-tj, an array repository whose arrays were withdrawn from the table "
                "on 2026-10-27: withdrawn arrays can't be used as a start or an ingredient "
                "(submissions/README.md, rule 6). Each withdrawn size has a replacement or is open; "
                "see table/withdrawn_files.csv and the table at that size")
    # source_detail and construction say what the array was built from; notes may compare with
    # his sizes ("replaces the TJcat entry ..."), which is allowed
    text = " ".join(raw.get(k) or "" for k in ("source_detail", "construction"))
    m = TJ_DATA.search(text)
    if m:
        return ("the claim names %r, a data set of withdrawn arrays: withdrawn arrays can't be used as a "
                "start or an ingredient (submissions/README.md, rule 6). Start from the table's array "
                "at that size instead" % m.group(0))
    found = sorted(c for c in set(re.findall(r"ca\d+\.\d+\.\d+\.\d+", text)) if c in _CODES)
    if found:
        return ("the claim names %s, a withdrawn array: withdrawn arrays can't be used as a start or an "
                "ingredient (submissions/README.md, rule 6). Start from the table's array at that size "
                "instead" % ", ".join(found))
    return None


def load_tj_fingerprints(table_dir):
    """Fingerprints of the withdrawn files and of the related data sets of the CAs package."""
    out = []
    for name in ("withdrawn_fingerprints.csv", "tj_fingerprints.csv"):
        path = os.path.join(table_dir, name)
        if os.path.isfile(path):
            with open(path, newline="", encoding="utf-8") as f:
                out += [r for r in csv.DictReader(f) if r.get("fingerprint")]
    return out
