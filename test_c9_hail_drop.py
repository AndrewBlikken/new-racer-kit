#!/usr/bin/python3 -I
"""Kit v1.7 candidate 9: the G14 hail drop (cold read 2; Board 4240, Work Order 176). No sudo, no network.
The dry run and garage-setup.sh run for real in a throwaway HOME; the root step's mkdir/chown are read from the text
(they need admin: the rehearsal VM proves them). Usage: test_c9_hail_drop.py <kit folder>"""
import hashlib, os, re, shutil, subprocess, sys, tempfile

K = os.path.abspath(sys.argv[1])
T = tempfile.mkdtemp(prefix="c9-")
ok = fail = 0
env = {"PATH": "/usr/bin:/bin", "HOME": T, "LANG": "C.UTF-8"}


def want(name, cond, extra=""):
    global ok, fail
    ok, fail = (ok + 1, fail) if cond else (ok, fail + 1)
    print(("PASS " if cond else "FAIL ") + name + (("  " + str(extra)[-300:]) if extra and not cond else ""))


fp = hashlib.sha256(open(os.path.join(K, "SHA256SUMS"), "rb").read()).hexdigest()
r = subprocess.run(["/bin/bash", os.path.join(K, "garage-review-setup.sh"), "--dry-run", "--name", "Sam", "--sums", fp],
                   capture_output=True, text=True, env=env, timeout=120)
want("H1 the Review setup plan makes the hail drop /srv/garage-hails", r.returncode == 0 and
     "5 make the hail drop /srv/garage-hails" in r.stdout, r.stdout + r.stderr)
rs = open(os.path.join(K, "garage-review-setup.sh"), encoding="utf-8").read()
want("H2 the drop is the Racer's, group review, 2750; an existing drop STOPs before any login is made",
     'chown "$SUDO_USER:review" "$DROP"' in rs and 'chmod 2750 "$DROP"' in rs and
     "STOP: $DROP exists" in rs and rs.index("STOP: $DROP exists") < rs.rindex("adduser --disabled-password"))
want("H3 the drop is made after Review's garage, never inside a home folder, and the script still has one rm",
     'mkdir -m 2750 "$DROP"' in rs and rs.index('mkdir -m 2750 "$DROP"') > rs.index("4 Review's garage made") and
     "DROP=/srv/garage-hails" in rs and
     sum(1 for l in rs.splitlines() if re.search(r"\brm\b", l) and not l.lstrip().startswith("#")) == 1)
r2 = subprocess.run(["/bin/bash", os.path.join(K, "garage-setup.sh"), "--name", "Sam", "--dir", T + "/g"],
                    capture_output=True, text=True, env=env, timeout=60)
seats = ""
for dp, dn, fn in os.walk(T + "/g"):
    for f in fn:
        if f.endswith(".md"):
            seats += open(os.path.join(dp, f)).read()
want("H4 the Chief's seat file says to copy every hailed file into the drop", r2.returncode == 0 and
     "HAIL DROP: Review can't read your home folder. Copy every hailed file into /srv/garage-hails/" in seats, r2.stdout)
want("H5 Review's seat file says fetch from the drop; a link or a file elsewhere is HOLD",
     "Fetch the exact file from the hail drop, /srv/garage-hails/" in seats and
     "A file that is a link, or that is not in the drop: HOLD." in seats)
os.symlink(T + "/g/root.md", T + "/lnk")
h = subprocess.run([T + "/g/bin/garage-hash", T + "/lnk"], capture_output=True, text=True)
h2 = subprocess.run([T + "/g/bin/garage-hash", T + "/g/root.md"], capture_output=True, text=True)
want("H6 garage-hash refuses a link and still hashes a plain file", h.returncode == 2 and "is a link" in h.stdout and
     h2.returncode == 0 and len(h2.stdout.split()) == 8, (h.stdout, h2.stdout))
shutil.rmtree(T, ignore_errors=True)
print("%d/%d" % (ok, ok + fail))
sys.exit(1 if fail else 0)
