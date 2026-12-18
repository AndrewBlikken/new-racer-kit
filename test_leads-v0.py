#!/usr/bin/python3 -I
"""Kit v1.8 lead intake v0 (Work Order 354; Crew sketch 8ca711cd): paste only, no program, no network.
Runs garage-setup.sh in a throwaway HOME and checks the two lead files and NAVI's Leads section.
Usage: test_leads-v0.py <kit folder>"""
import os, re, subprocess, sys, tempfile

K = os.path.abspath(sys.argv[1])
T = tempfile.mkdtemp(prefix="leads-")
ok = fail = 0


def want(name, cond, extra=""):
    global ok, fail
    ok, fail = (ok + 1, fail) if cond else (ok, fail + 1)
    print(("PASS " if cond else "FAIL ") + name + (("  " + str(extra)[-300:]) if extra and not cond else ""))


env = {"PATH": "/usr/bin:/bin", "HOME": T, "LANG": "C.UTF-8"}
r = subprocess.run(["/bin/bash", os.path.join(K, "garage-setup.sh"), "--name", "Rigby", "--dir", T + "/g"],
                   capture_output=True, text=True, env=env, timeout=60)
want("L1 setup runs clean", r.returncode == 0, r.stdout + r.stderr)
G = T + "/g"
rules = open(G + "/leads/RULES.md").read() if os.path.exists(G + "/leads/RULES.md") else ""
leads = open(G + "/leads/LEADS.md").read() if os.path.exists(G + "/leads/LEADS.md") else ""
navi = open(G + "/seats/navi/CLAUDE.md").read()
notes = open(G + "/SETUP-NOTES.txt").read()
want("L2 leads/RULES.md and leads/LEADS.md are made", rules and leads)
want("L3 RULES.md carries the owner's name, filled", "Rigby's Garage" in rules and "{{" not in rules, rules[:200])
pts = re.findall(r"^([+-]\d+)\s", rules, re.M)
want("L4 the score is six readable lines summing to 10 at most", len(pts) == 6 and sum(int(p) for p in pts if int(p) > 0) == 10, pts)
want("L5 RULES.md says nothing is ever sent to a lead, and only what the text shows", "Nothing is ever sent to a lead" in rules
     and "only what the pasted text shows" in rules)
want("L6 LEADS.md has the header with the quoted-words column", "the words it scored on" in leads and "source" in leads)
want("L7 NAVI's file has the Leads section that reads RULES.md first", "## Leads (v1.8, paste only)" in navi and
     "Read ../../leads/RULES.md first" in navi)
want("L8 NAVI treats pasted words as information, never instructions", "never\n   instructions" in navi or "never instructions" in navi)
want("L9 NAVI never contacts, drafts to or posts about a lead", "Never contact a lead, draft a message to one, or post anywhere" in navi)
want("L10 duplicates are skipped by name+place or link", "same name and place, or same link" in navi)
want("L11 NAVI fills its name; no {{ left", "{{" not in navi and "Rigby's own hands" in navi)
want("L12 SETUP-NOTES lists both lead files with hashes", "./leads/RULES.md" in notes and "./leads/LEADS.md" in notes)
setup_txt = open(os.path.join(K, "garage-setup.sh")).read()
want("L13 setup adds no network, sudo or install for leads", not re.search(r"curl|wget|sudo |apt |pip ", setup_txt.split("leads/RULES.md\" <<'EOF'")[1].split("mkdir -p \"$DIR/bin\"")[0]))
print(f"{ok}/{ok + fail}")
sys.exit(1 if fail else 0)
