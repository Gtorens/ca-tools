#!/usr/bin/env python3
"""method_review - the "New method review" of a submission (submissions/README.md, rule 8).

A claim whose builds_on contains `new` says the submitter has a method of their own that no published work
gives. The array check cannot judge that, so every such claim waits for the maintainer: the workflow
method-review.yml fails until he adds the label `method-confirmed` to the pull request. To let a submitter
fix a mistaken claim at once, this tool lists, for each `new` claim, what suggests a known method instead:

  - the construction text describes a published construction without naming it (DESCRIBED, below);
  - the only novelty the text gives is a search (annealing, tabu, SAT, greedy, exhaustive search);
  - the `new` link is already a reference of table/references.csv (its keywords or its DOI match);
  - the `new` link points to run logs, a programs folder or the root of a repository, not to a description
    of the method;
  - HOW.md says the submission makes no novelty claim, or names the construction as someone else's.

These are hints for the submitter and the maintainer, never a verdict. Usage:

  method_review.py SUBMISSION_DIR [SUBMISSION_DIR ...] [--table-dir table]

Prints a Markdown report. Exit status 0 when no claim says `new`, 1 when at least one does (it then waits for
the maintainer's confirmation), 2 on a usage error.
"""
import argparse
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import builds_on  # noqa: E402
import provenance  # noqa: E402

# Published constructions as people describe them without naming them: (pattern, ids to cite, what it is).
# A hint is given only when none of the ids of its group (or RELATED) is cited already.
DESCRIBED = [
    (r"cyclic(ally)? (shift|translat|develop)|shifts? of (a |the |each )?(base|generator|starter)|"
     r"\borbits? (of|under)\b|group[- ]orbit|block[- ]cyclic|invariant under|starter (vector|word|row)s?|"
     r"base words?|constant rows?|fixed (column|point)s?",
     ("group-ms2005", "ck-cck1999", "cyclic-ck2009"),
     "arrays developed from base vectors under a group (cyclic shifts, orbits, fixed points, constant rows): "
     "the group construction of Chateauneuf, Colbourn and Kreher 1999 and Meagher and Stevens 2005, and the "
     "cyclic arrays of Colbourn and Keri 2009"),
    (r"\b(PGL|PSL|AGL)\b|chateauneuf.{0,5}kreher type",
     ("ck-cck1999", "ck-ck2002", "pgl-macc2018"),
     "arrays invariant under PGL, PSL or AGL: Chateauneuf, Colbourn and Kreher 1999, Chateauneuf and Kreher "
     "2002, and later PGL constructions"),
    (r"(columns?|rows?) (were |are )?(added|appended)|add(ing|ed)? (a |one |\d+ )?(new )?columns?|"
     r"one more column|column extension|extend(ed|ing)? (the |an? )?(array|columns)|fixed core|"
     r"(first|existing) \d* ?(rows|columns) (are |were )?(kept |held )?fixed",
     ("caex-tjaa2021",),
     "a known array kept fixed with rows or columns added: column extension and augmentation (the CA Extender "
     "of Torres-Jimenez, Acevedo-Juarez and Avila-George 2021, and earlier augmentation)"),
    (r"row (deletion|removal)|(?<!duplicate )rows? (were |are )?(deleted|removed)|remov(e|ed|ing) (one|a|\d+) rows?|"
     r"post-?optimi[sz]|delete (a|one) run|successive[- ]halving|don't[- ]care|free cells?",
     ("postop-nck2013",),
     "rows removed from a known array by making entries free: the post-optimization of Nayeri, Colbourn and "
     "Konjevod 2013"),
    (r"union of .{0,40}cosets?|\bcosets? of\b",
     ("fuse-ckrs2010",),
     "unions of cosets of a code (Colbourn, Keri, Rivas Soriano and Schlage-Puchta 2010)"),
    (r"\bproduct of\b|direct product|profile product|\bproducts?\b.{0,30}\b(CA|array)s?\b",
     ("product-cmmssy2006", "pca-ct2013"),
     "products of smaller arrays (Colbourn, Martirosyan, Mullen, Shasha, Sherwood and Yucas 2006; Colbourn "
     "and Torres-Jimenez 2013)"),
    (r"\bpaley\b|quadratic residues?",
     ("paley-c2015",),
     "Paley or quadratic-residue arrays"),
    (r"\bpower construction",
     ("power-ct2010",),
     "the power construction of Colbourn and Torres-Jimenez 2010"),
    (r"\bCPHF\b|perfect hash famil",
     ("cphf-smc2006",),
     "covering perfect hash families (Sherwood, Martirosyan and Colbourn 2006)"),
    (r"\broux\b",
     ("roux-cmtw2006",),
     "Roux-type constructions"),
    (r"focus moves|nurmela",
     ("tabu-n2004",),
     "the tabu search of Nurmela 2004"),
]
DESCRIBED = [(re.compile(p, re.I), ids, what) for p, ids, what in DESCRIBED]
# ids that count as citing a group: an older or closely related source of the same construction
RELATED = {"paley-c2015": ("paley-p1933",), "product-cmmssy2006": ("pca-ct2013",),
           "pca-ct2013": ("product-cmmssy2006",), "group-ms2005": ("orbitfree-s2026", "ck-ck2002", "pgl-macc2018"),
           "ck-cck1999": ("ck-ck2002",), "caex-tjaa2021": ("fixedcore-l2026",)}

SEARCH_ONLY = re.compile(r"simulated annealing|\bannealing\b|tabu|\b(CP-)?SAT\b|greedy|exhaustive(ly)? search|"
                         r"local search|hill[- ]climb|max(imum)?[- ]clique|branch[- ]and[- ]bound|"
                         r"large[- ]neighbou?rhood search|\bLNS\b|search system|discovery system", re.I)
NO_NOVELTY = re.compile(r"(?im:no\s+novelty\s+claim|(does|do)\s+not\s+(assert|claim)\s+(a\s+|any\s+)?new\s+"
                        r"(general\s+)?(method|construction|theorem)\b|(?:(?<=^)|(?<=[.!?]\s)|(?<=^[-#*]\s)|"
                        r"(?<=^##\s))(this\s+is\s+)?not\s+a\s+new\s+(method|construction)\b)")
WEAK_LINK = re.compile(r"/programs([/#?]|$)|_LOG\.md|RUN_LOG|UEBERSICHT|/runs?([/#?]|$)|\.log$", re.I)
REPO_ROOT = re.compile(r"^https?://github\.com/[^/\s]+/[^/\s]+/?$")

CONFIRM_LABEL = "method-confirmed"
EXIT_NONE, EXIT_REVIEW, EXIT_USAGE = 0, 1, 2


def read_claims(sub):
    out = []
    for name in ("claims.csv", "external.csv", "certificates.csv", "constructions.csv"):
        p = os.path.join(sub, name)
        if os.path.isfile(p) and not os.path.islink(p):
            with open(p, newline="", encoding="utf-8-sig") as f:
                for i, r in enumerate(csv.DictReader(f), 1):
                    out.append((name, i, {k: (v or "") for k, v in r.items() if k is not None}))
    return out


def how_text(sub):
    p = provenance.how_path(sub) or ""
    if os.path.isfile(p) and not os.path.islink(p):
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    return ""


def link_hints(link, refs):
    out = []
    for rid, r in refs.items():
        if rid in builds_on.SOURCE_IDS:
            continue
        doi = (r.get("doi") or "").lower().rstrip(".")
        kw = r.get("keywords")
        if (doi and doi in link.lower()) or (kw is not None and kw.search(link)):
            out.append("the link is already the reference `%s` (%s): cite that id instead of `new`"
                       % (rid, builds_on.citation(rid, refs)))
    if WEAK_LINK.search(link):
        out.append("the link points to run logs or a programs folder, not to a description of the method")
    elif REPO_ROOT.match(link):
        out.append("the link is the root of a repository, not a description of the method")
    return out


def review(sub, refs):
    """[(label, [hints])] for every claim of the submission whose builds_on says `new`."""
    how = how_text(sub)
    out = []
    for name, i, r in read_claims(sub):
        ids, links, _ = builds_on.parse(r.get("builds_on", ""), refs)
        parts = [x.strip().strip('"').lower() for x in (r.get("builds_on") or "").split(";")]
        if not links and not any(p == "new" or p.startswith("new ") for p in parts):
            continue
        text = " ".join(r.get(f, "") for f in ("construction", "source_detail", "notes"))
        hints = []
        for pat, cite, what in DESCRIBED:
            if pat.search(text):
                cited = set(ids)
                if any(c in cited or any(x in cited for x in RELATED.get(c, ())) for c in cite):
                    continue
                known = [c for c in cite if c in refs]
                if known:
                    hints.append("the construction text describes %s; if that is what you used, cite %s"
                                 % (what, ", ".join("`%s`" % c for c in known)))
        if SEARCH_ONLY.search(text):
            hints.append("the text names a search method; if the search is the only new part, cite the "
                         "construction it starts from instead of `new`")
        for link in links:
            hints += link_hints(link, refs)
        m = NO_NOVELTY.search(how)
        if m:
            hints.append("HOW.md says \"%s\", which does not fit `new`" % " ".join(m.group(0).split()))
        label = "%s row %d, CA(%s; %s, %s, %s)" % (name, i, r.get("N", "?"), r.get("t", "?"), r.get("k", "?"),
                                                  r.get("v", "?"))
        out.append((label, hints))
    return out


def render(results):
    lines = ["### New method review", ""]
    n = sum(len(v) for _, v in results)
    if not n:
        lines.append("No claim says `new`. Nothing to review.")
        return "\n".join(lines) + "\n", 0
    lines += ["%d %s `new`: a method of the submitter's own that no published work gives. The maintainer "
              "reviews every such claim before the merge (submissions/README.md, rule 8); this check stays "
              "failed until he adds the label `%s`, and a push after that needs his confirmation again. "
              "If one of the hints below fits, change `builds_on` to the id it names and push: a claim "
              "without `new` needs no review."
              % (n, "claim says" if n == 1 else "claims say", CONFIRM_LABEL), ""]
    for slug, claims in results:
        for label, hints in claims:
            lines.append("- **%s** (`%s`)" % (label, slug))
            for h in hints:
                lines.append("  - %s" % h)
            if not hints:
                lines.append("  - no known method recognised; the maintainer checks the claim")
    return "\n".join(lines) + "\n", n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("submissions", nargs="+")
    ap.add_argument("--table-dir", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                                        "table"))
    a = ap.parse_args(argv)
    refs = builds_on.load(a.table_dir)
    results = []
    for sub in a.submissions:
        if not os.path.isdir(sub):
            print("not a directory: %s" % sub, file=sys.stderr)
            return EXIT_USAGE
        try:
            results.append((os.path.basename(os.path.normpath(sub)), review(sub, refs)))
        except (UnicodeDecodeError, csv.Error, OSError) as e:   # unreadable files: to fix, not to review
            print("### New method review\n\nThe review could not read %s (%s: %s). Check that its CSV files "
                  "and HOW.md are UTF-8 text." % (sub, type(e).__name__, e))
            return EXIT_USAGE
    md, n = render(results)
    print(md)
    return EXIT_REVIEW if n else EXIT_NONE


if __name__ == "__main__":
    sys.exit(main())
