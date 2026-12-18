#!/usr/bin/python3 -I
"""Kit v1.8 script items 1-9 (cold read, FINDINGS-TABLE c93a43d0): one check per item. No sudo, no network.
Items 1, 2, 4, 6, 7 run garage-setup.sh in a throwaway HOME; 3, 8, 9 read the script text (a real run needs admin,
a backup key or a Discord token); 5 is in test_garage-add-item.py (T04, T20). Usage: test_kit-v1.8-items.py <kit folder>"""
import os, shutil, subprocess, sys, tempfile

K = os.path.abspath(sys.argv[1])
T = tempfile.mkdtemp(prefix="k18-")
ok = fail = 0
LINK = "https://docs.google.com/spreadsheets/d/1AbCdEfGhIjKlMnOpQrStUvWxYz0123456789/edit#gid=0"


def want(name, cond, extra=""):
    global ok, fail
    ok, fail = (ok + 1, fail) if cond else (ok, fail + 1)
    print(("PASS " if cond else "FAIL ") + name + (("  " + str(extra)[-300:]) if extra and not cond else ""))


def setup(*args):
    env = {"PATH": "/usr/bin:/bin", "HOME": T, "LANG": "C.UTF-8"}
    r = subprocess.run(["/bin/bash", os.path.join(K, "garage-setup.sh")] + list(args), capture_output=True, text=True,
                       env=env, timeout=60)
    return r.returncode, r.stdout + r.stderr


c, o = setup("--name", "Sam", "Smith", "--dir", T + "/g0")
want("I4 '--name Sam Smith' says first name only, one word, and names the extra word",
     c == 2 and "first name only, one word" in o and "'Smith'" in o and not os.path.exists(T + "/g0"), o)
c, o = setup("--name", "Sam", "--board", LINK, "--dir", T + "/g1")
want("setup runs clean", c == 0, o)
want("I1 the review step's printed line carries --board with the real link",
     ("garage-review-setup.sh --name Sam --sums KIT_HASH --board " + LINK) in o, o)
want("I2 Next steps use the Starter guide's numbers (5, 2-3, 6, 7, 8-10, 11, 12) and no bare 1-6 list",
     all(s in o for s in ("Step 5:", "Steps 2-3:", "Step 6:", "Step 7:", "Steps 8-10:", "Step 11:", "Step 12:")) and
     "\n  3 Review" not in o, o)
c2, o2 = setup("--name", "Sam", "--dir", T + "/g2")
want("I1b with no --board the review line shows the --board placeholder", "--board YOUR_SHEET_LINK" in o2, o2)
root = open(T + "/g1/root.md").read()
want("I6 root.md: 'Board link:' starts its own line; no 'append-only'", ("\nBoard link: " + LINK) in root and
     "append-only" not in root, root[-400:])
want("I6b installer output: no 'allow list'", "allow list" not in o, o)
navi = ""
for dp, dn, fn in os.walk(T + "/g1"):
    for f in fn:
        p = os.path.join(dp, f)
        if "navi" in p.lower() and f.endswith(".md"):
            navi += open(p).read()
want("I7 Navi's seat file tells the Driver to message the Chief after a Work Order line",
     "Now message the Chief: take your top line." in navi, navi[:300])
src = lambda f: open(os.path.join(K, f), encoding="utf-8").read()
want("I3 review setup's STOP says 64 letters and digits", "fingerprint (64 letters and digits)" in src("garage-review-setup.sh")
     and "64-letter" not in src("garage-review-setup.sh"))
want("I8 garage-backup run prints the test-restore command with the real run folder after its RESULT",
     'print("Next, in your own terminal: ~/garage/bin/garage-backup test-restore %s" % rd)' in src("garage-backup"))
want("I9 garage-connect says where the token comes from before the hidden prompt",
     "Reset Token, Copy." in src("garage-connect") and src("garage-connect").index("Reset Token") <
     src("garage-connect").index('bash "$KIT/install/s5-radio.sh"'))
# items 10-12 (cold read 2: G14, M7, M3)
import hashlib
fp = hashlib.sha256(open(os.path.join(K, "SHA256SUMS"), "rb").read()).hexdigest()
env = {"PATH": "/usr/bin:/bin", "HOME": T, "LANG": "C.UTF-8"}
r = subprocess.run(["/bin/bash", os.path.join(K, "garage-review-setup.sh"), "--dry-run", "--name", "Sam", "--sums", fp],
                    capture_output=True, text=True, env=env, timeout=60)
want("I10 G14: Review setup's plan makes the Depot /srv/garage-hails", r.returncode == 0 and
     "5 make the Depot /srv/garage-hails" in r.stdout, r.stdout + r.stderr)
rs = src("garage-review-setup.sh")
want("I10b the drop is the Racer's, group review, 2750, and an existing drop STOPs before any login is made",
     'chown "$SUDO_USER:review" "$DROP"' in rs and 'chmod 2750 "$DROP"' in rs and
     rs.index('STOP: $DROP exists') < rs.rindex("adduser --disabled-password"))
c, o = setup("--name", "Sam", "--dir", T + "/g3")
seats = ""
for dp, dn, fn in os.walk(T + "/g3"):
    for f in fn:
        if f.endswith(".md"):
            seats += open(os.path.join(dp, f)).read()
want("I10c the Chief's file says to copy hailed files to the drop; Review's says fetch there, and a link is HOLD",
     "DEPOT: Review can't read your home folder" in seats and "Fetch the exact file from the Depot" in seats and
     "A file that is a link, or that is not in the drop: HOLD." in seats)
os.symlink(T + "/g3/root.md", T + "/lnk")
h = subprocess.run([T + "/g3/bin/garage-hash", T + "/lnk"], capture_output=True, text=True)
h2 = subprocess.run([T + "/g3/bin/garage-hash", T + "/g3/root.md"], capture_output=True, text=True)
want("I10d garage-hash refuses a link and still hashes a plain file", h.returncode == 2 and "is a link" in h.stdout and
     h2.returncode == 0 and len(h2.stdout.split()) == 8)
want("I11 r7: no --quiet anywhere: Review's plan and the printed step 6 line carry none",
     "--quiet" not in r.stdout and "--quiet" not in o and "--board YOUR_SHEET_LINK" in o, r.stdout + o)
want("I12 M3: the backup commands carry ~/garage/bin/ and the id is YOUR_DISCORD_USER_ID",
     "~/garage/bin/garage-backup run --to YOUR_DRIVE" in o and "~/garage/bin/garage-backup test-restore" in o and
     "--owner YOUR_DISCORD_USER_ID" in o and "YOUR_DISCORD_ID" not in o + rs, o)
# Crew 4282 F1: review setup checks --quiet and --board itself, before admin or any change, and shows step 4's reason
for tag, extra, msg in (("I13", ["--quiet", "22-06"], "STOP: unknown option --quiet"),
                        ("I14", ["--board", "https://example.com/x"], "STOP: --board must be your Sheet's link")):
    r = subprocess.run(["/bin/bash", os.path.join(K, "garage-review-setup.sh"), "--name", "Sam", "--sums", fp] + extra,
                       capture_output=True, text=True, env=env, timeout=60)
    want("%s a bad %s STOPs at the argument check (exit 2), before the admin check or any change" % (tag, extra[0]),
         r.returncode == 2 and msg in r.stdout and "needs admin" not in r.stdout, r.stdout + r.stderr)
rs = src("garage-review-setup.sh")
step4 = rs[rs.index("# 4 setup as review"):rs.index("# 5 the Depot")]
want("I15 step 4 keeps garage-setup's output and prints its STOP line before its own STOP (none sent to /dev/null)",
     "/dev/null" not in step4 and "grep -E '^STOP'" in step4 and "its line is above" in step4, step4)
# Crew 4288 F2: run step 4 itself under the script's own set -euo pipefail, with a runuser that STOPs
stub = ("set -euo pipefail\nrunuser() { echo 'STOP: --board must be your Sheet link'; return 2; }\n"
        "H=%s/nohome; ARGS=()\n" % T) + step4
r = subprocess.run(["/bin/bash", "-c", stub], capture_output=True, text=True, env=env, timeout=30)
want("I16 under set -e, a garage-setup STOP in step 4 is shown, then the step's own STOP, exit 1",
     r.returncode == 1 and "STOP: --board must be your Sheet link" in r.stdout and "its line is above" in r.stdout,
     "rc=%s %s" % (r.returncode, r.stdout + r.stderr))
# Crew 4294 F3: a garage-setup failure with no STOP line must still reach the step's own STOP
stub = ("set -euo pipefail\nrunuser() { printf 'one\\ntwo\\nbash: foo: command not found\\n'; return 127; }\n"
        "H=%s/nohome; ARGS=()\n" % T) + step4
r = subprocess.run(["/bin/bash", "-c", stub], capture_output=True, text=True, env=env, timeout=30)
want("I16b under set -e, a STOP-less garage-setup failure shows its last lines, then the step's own STOP, exit 1",
     r.returncode == 1 and "command not found" in r.stdout and "its line is above" in r.stdout,
     "rc=%s %s" % (r.returncode, r.stdout + r.stderr))
stub = ("set -euo pipefail\nrunuser() { for i in $(seq 1 5000); do echo \"STOP: line $i\"; done; return 2; }\n"
        "H=%s/nohome; ARGS=()\n" % T) + step4
r = subprocess.run(["/bin/bash", "-c", stub], capture_output=True, text=True, env=env, timeout=30)
want("I16c 5000 STOP lines: only the first 3 shown, then the step's own STOP, exit 1",
     r.returncode == 1 and r.stdout.count("STOP: line") == 3 and "its line is above" in r.stdout,
     "rc=%s %s" % (r.returncode, r.stdout[-300:] + r.stderr))
shutil.rmtree(T, ignore_errors=True)
print("%d/%d" % (ok, ok + fail))
sys.exit(1 if fail else 0)
