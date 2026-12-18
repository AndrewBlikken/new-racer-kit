#!/usr/bin/python3 -I
"""test_garage-add-item.py (BAY 1 · Crew, 2026-12-13, Work Order 133). No root, no network; everything in one temp folder.
usage: python3 -I test_garage-add-item.py <folder holding garage-add-item>"""
import os, shutil, stat, subprocess, sys, tempfile

TOOL = os.path.join(sys.argv[1], "garage-add-item")
T = tempfile.mkdtemp(prefix="gai-")
G = T + "/garage"
os.makedirs(G)
results = []


def want(name, cond, info=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not info else "  [" + str(info)[-300:] + "]"))


def run(answers, *args, home=T):
    env = {"PATH": "/usr/bin:/bin", "HOME": home, "LANG": "C.UTF-8"}
    r = subprocess.run(["/bin/bash", TOOL] + list(args), input="\n".join(answers) + "\n", capture_output=True,
                       text=True, env=env, timeout=30)
    return r.returncode, r.stdout + r.stderr


def good(id_="laptop-sam", name="Sam's laptop", kind="computer"):
    return [id_, name, kind, "homework and email", "Sam; the crew may read disk space", "Sam's room, Wi-Fi",
            "router, printer", "Google sign-in, wifi password", "Windows 11", "keyboard; never install anything",
            "shows in the router app", "", "anything that installs software", "sign out, remove from router"]


def listing():
    return sorted(os.listdir(G + "/items")) if os.path.isdir(G + "/items") else []


src = open(TOOL).read()
want("T01 no network or admin tool in the script", not any(w in src for w in ("curl", "wget", "ssh ", "nc ", "sudo ")))

c, o = run(good(), "--dir", G)
P = G + "/items/laptop-sam.md"
want("T02 a good run exits 0 and writes the page and INDEX", c == 0 and os.path.isfile(P) and
     os.path.isfile(G + "/items/INDEX.md"), o)
page = open(P).read() if os.path.isfile(P) else ""
want("T03 the page holds all 12 fields in order", all(("\n%-2d " % i) in page for i in range(1, 13)) and
     page.index("\n1  ") < page.index("\n12 "), page)
want("T04 an empty answer to question 10 becomes 'none' (kit v1.8 item 5, M10)", "10 known problems: none" in page, page)
want("T05 the page is private (0600)", stat.S_IMODE(os.stat(P).st_mode) == 0o600 if page else False)
idx = open(G + "/items/INDEX.md").read() if page else ""
want("T06 INDEX has the header once and one line for the item", idx.count("| id | kind |") == 1 and
     idx.count("| laptop-sam | computer |") == 1, idx)
want("T07 no temp file is left", listing() == ["INDEX.md", "laptop-sam.md"], listing())

before = page
c, o = run(good(name="other"), "--dir", G)
want("T08 the same id again is refused and the page is unchanged", c == 3 and "already exists" in o and
     open(P).read() == before, o)

ans = good(id_="router-home", kind="router")
ans[7] = "wifi password Xk3mQ9vL2pR8sT4wY7zA1bC5dE6fG0hJ2kL"
c, o = run(ans, "--dir", G)
want("T09 a key-like answer is refused; nothing written", c == 3 and "NAME only" in o and
     not os.path.exists(G + "/items/router-home.md") and "router-home" not in open(G + "/items/INDEX.md").read(), o)

c, o = run(good(id_="Bad Id"), "--dir", G)
want("T10 a bad id is refused", c == 3 and "id must be" in o, o)
c, o = run(good(id_="fridge", kind="fridge"), "--dir", G)
want("T11 an unknown kind is refused; nothing written", c == 3 and "kind must be" in o and
     not os.path.exists(G + "/items/fridge.md"), o)
c, o = run(good(), "--dir", T + "/nope")
want("T12 a missing garage folder is refused", c == 2 and "not your garage folder" in o, o)

os.symlink(T + "/elsewhere-target", G + "/items/tablet-kid.md")
c, o = run(good(id_="tablet-kid", kind="tablet"), "--dir", G)
want("T13 a page name that is a link is refused; nothing written through it", c == 3 and
     not os.path.exists(T + "/elsewhere-target"), o)
os.unlink(G + "/items/tablet-kid.md")

c, o = run(good(id_="phone-sam", name="Sam | phone", kind="phone"), "--dir", G)
idx = open(G + "/items/INDEX.md").read()
want("T14 a '|' in the name does not break the INDEX table", c == 0 and "| phone-sam | phone | Sam / phone |" in idx, idx)
want("T15 two items: header once, two item lines", idx.count("| id | kind |") == 1 and idx.count(".md |") == 2, idx)

c, o = run(["box-den"], "--dir", G)
want("T16 answers that stop early: refused at the kind, nothing written", c == 3 and
     not os.path.exists(G + "/items/box-den.md"), o)

L = T + "/g2"
os.makedirs(L + "/real")
os.symlink(L + "/real", L + "/items")
c, o = run(good(), "--dir", L)
want("T17 an items folder that is a link is refused", c == 2 and "is a link" in o and os.listdir(L + "/real") == [], o)

c, o = run(good(), "--dir", G, "--extra")
want("T18 an unknown option: usage, nothing written", c == 2 and "Use:" in o, o)

ans = good(id_="acct-google", name="Google", kind="account")
ans[3] = "x" * 301
c, o = run(ans, "--dir", G)
want("T19 an answer over 300 characters is refused; nothing written", c == 3 and
     not os.path.exists(G + "/items/acct-google.md"), o)

ans = good(id_="tablet-kid", name="Kid's tablet", kind="tablet")
ans[11] = "x"      # question 10 answered
ans[10] = ""       # question 9 empty
c, o = run(ans, "--dir", G)
p20 = open(G + "/items/tablet-kid.md").read() if os.path.exists(G + "/items/tablet-kid.md") else ""
want("T20 any other empty answer still becomes [unknown], and the 1a/1b/1c banner shows (kit v1.8 item 5)",
     c == 0 and "[unknown]" in p20 and "10 known problems: x" in p20 and "1a Short id" in o and "1c Its kind" in o, o[-300:])

shutil.rmtree(T, ignore_errors=True)
print("%d/%d" % (sum(results), len(results)))
