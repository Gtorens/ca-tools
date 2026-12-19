#!/usr/bin/env python3
"""pr_contact: the empty template, placeholders, a pseudonym, a missing email and a bad ORCID fail; complete
details pass, in plain and bold Markdown, for one person or several."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import pr_contact as pc
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
cases = [
    ("the empty template", open(os.path.join(REPO, ".github", "pull_request_template.md")).read(), False),
    ("placeholders", "Name: <your name>\nEmail: <email>\nAffiliation: <affiliation>", False),
    ("a pseudonym", "Name: SOMA (pseudonym)\nEmail: d@example.org\nAffiliation: Independent researcher", False),
    ("anonymous", "Name: Anonymous\nEmail: d@example.org\nAffiliation: Independent researcher", False),
    ("no email", "Name: Jane Smith\nAffiliation: MIT", False),
    ("no affiliation", "Name: Jane Smith\nEmail: jane@example.org", False),
    ("a bad ORCID", "Name: Jane Smith\nEmail: j@example.org\nAffiliation: MIT\nORCID: 1234", False),
    ("complete", "Name: Jane Smith\nEmail: jane@example.org\nAffiliation: Independent researcher\nORCID: \n\ntext", True),
    ("two people", "Name: Jane Smith and Bo Li\nEmail: jane@example.org, bo@example.org\nAffiliation: ETH Zurich", True),
    ("bold Markdown", "**Name:** Jane Smith\n**Email:** jane@example.org\n**Affiliation:** MIT\n**ORCID:** 0000-0002-9537-7961", True),
]
fails = 0
for name, text, want in cases:
    got = not pc.problems(text)
    ok = got == want
    fails += not ok
    print("%s %s: %s" % (name, "passes" if want else "fails", "PASS" if ok else "FAIL"))
print("%d failure(s)" % fails)
sys.exit(1 if fails else 0)
