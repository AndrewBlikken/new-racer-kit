#!/usr/bin/env python3
# test_kit-v1.8-r12-offices.py: kit v1.8 r12's office logins, the parts that run without root.
#   python3 -I -B test_kit-v1.8-r12-offices.py KIT_DIR
# The root path of garage-office-setup.sh (adduser, runuser, chown) is not run here: it is read, and tried for real
# only on a throwaway machine. Nothing here needs sudo or the network.
import os, re, subprocess, sys, tempfile, shutil

K = os.path.abspath(sys.argv[1])
fails = []
n = 0
def want(name, ok, detail=""):
    global n
    n += 1
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  " + str(detail)[:300]))
    if not ok:
        fails.append(name)
def src(f):
    return open(os.path.join(K, f), encoding="utf-8").read()

fp = subprocess.run(["sha256sum", os.path.join(K, "SHA256SUMS")], capture_output=True, text=True).stdout[:64]
OS = os.path.join(K, "garage-office-setup.sh")
def run(args, cwd=None):
    return subprocess.run(["/bin/bash", OS] + args, capture_output=True, text=True, timeout=60, cwd=cwd)

# O1-O4 arguments
r = run(["--name", "Sam"])
want("O1 no --sums: STOP", r.returncode == 2 and "--sums must be the kit's fingerprint" in r.stdout, r.stdout)
r = run(["--name", "1x", "--sums", fp])
want("O2 bad name: STOP", r.returncode == 2 and "--name must be" in r.stdout, r.stdout)
r = run(["--name", "Sam", "--sums", fp, "--board", "https://evil.example/x"])
want("O3 bad board: STOP", r.returncode == 2 and "--board must be" in r.stdout, r.stdout)
r = run(["--name", "Sam", "--sums", fp, "--quiet"])
want("O4 unknown option: STOP", r.returncode == 2 and "unknown option --quiet" in r.stdout, r.stdout)

# O5 not root, no dry run: STOP before anything
r = run(["--name", "Sam", "--sums", fp])
want("O5 without sudo: STOP names sudo", r.returncode == 2 and "needs admin: sudo bash garage-office-setup.sh" in r.stdout, r.stdout)

# O6-O8 dry run
r = run(["--dry-run", "--name", "Sam", "--sums", fp])
o = r.stdout
want("O6 dry run passes the kit check", r.returncode == 0 and "1 kit checked" in o and "DRY RUN: nothing changed" in o, o + r.stderr)
want("O7 dry run plans chief and navi, never review",
     "/home/chief/garage-kit" in o and "/home/navi/garage-kit" in o and "/home/review" not in o, o)
want("O8 dry run names the Depot hand-over", "hand the Depot /srv/garage-hails to the login 'chief'" in o, o)

# O9 wrong fingerprint: STOP
r = run(["--dry-run", "--name", "Sam", "--sums", "0" * 64])
want("O9 wrong fingerprint: STOP", r.returncode == 1 and "is not the one whose fingerprint you typed" in r.stdout, r.stdout)

# O10 extra file in the kit: STOP (on a scratch copy)
with tempfile.TemporaryDirectory() as t:
    c = os.path.join(t, "kit")
    shutil.copytree(K, c, ignore=shutil.ignore_patterns("__pycache__", "RELEASE-*"))
    open(os.path.join(c, "extra.txt"), "w").write("x")
    r = subprocess.run(["/bin/bash", os.path.join(c, "garage-office-setup.sh"), "--dry-run", "--name", "Sam", "--sums", fp],
                       capture_output=True, text=True, timeout=60)
    want("O10 extra file: STOP", r.returncode == 1 and "holds a file SHA256SUMS does not list" in r.stdout, r.stdout)

# O11-O16 the root path, read
s = src("garage-office-setup.sh")
want("O11 refuses an office's own login as SUDO_USER", 'case "$SUDO_USER" in chief|navi|review)' in s)
want("O12 needs Review and the Depot first", "run garage-review-setup.sh first" in s and "/home/review/garage/root.md" in s)
pre = s.index("# 2 before anything changes")
first_change = s.index('    adduser --disabled-password', pre)  # the real call, not the dry run's echo
want("O13 every exists/running check comes before the first change",
     pre < first_change and s.index('RUN=$(pgrep -u "$o"', pre) < first_change
     and s.index('[ ! -e "$p" ]', pre) < first_change)
want("O14 pgrep cannot end the run under pipefail", "tr '\\n' ' ' || true)" in s)
want("O15 setup runs as the office with a clean env", 'runuser -u "$o" -- env -i HOME="$H"' in s)
want("O16 Depot: chief owns, group review, 2750", 'chown chief:review "$DROP"' in s and 'chmod 2750 "$DROP"' in s)
# the undo lines are only printed (UNDO strings, echo text); no line runs a network or delete command
code = "\n".join(l for l in s.split("set -euo pipefail", 1)[1].splitlines()
                 if not l.lstrip().startswith(("#", "echo ", "UNDO=")) and "*) UNDO=" not in l)
want("O17 no network, no delete is run", not re.search(r"\b(curl|wget|deluser|userdel)\b", code)
     and not re.search(r"(^|[;&|]\s*)rm -r[^f]", code, re.M))

want("O18 an existing admin login is refused before any change (Crew 5932)",
     "is an admin (in the sudo group)" in s and s.index("is an admin") < first_change)
want("O19 a STOP after changes prints what was made and its undo (Crew 5932)",
     "trap finish EXIT" in s and "STOP came after changes" in s and 'UNDO="${UNDO}  sudo loginctl terminate-user $o; sudo deluser --remove-home $o' in s)   # r13: Ledger 815 FOUND 2
want("O20 K7: each office's Garage is backed up in its own login",
     "Each office with its own login has its own Garage" in src("K7-backup-steps.md")
     and "in each login that has a Garage (K7)" in src("garage-setup.sh"))

# C1-C4 garage-connect and s6-seats pick seats per login
c = src("garage-connect")
want("C1 connect: an office login runs only its own seat", 'chief|navi|review) SEATS="$(id -un)" ;;' in c)
want("C2 connect: in the driver's login with office logins present, STOP", "have their own logins here" in c)
want("C3 connect: legacy Garage keeps navi chief", 'SEATS="navi chief" ;;' in c)
s6 = src("install/s6-seats.sh")
want("C4 s6: per login, legacy kept", 'case "$(id -un)" in chief|navi|review) SEATS="$(id -un)"; OWN=1 ;; *) SEATS="chief navi"; OWN="" ;; esac' in s6)   # r13: OWN adds the seal line

# C5 connect really refuses in a driver login when a 'chief' login exists, or runs legacy when none does
idchief = subprocess.run(["id", "chief"], capture_output=True).returncode == 0
with tempfile.TemporaryDirectory() as h:
    os.makedirs(os.path.join(h, "garage", "seats"))
    env = {"HOME": h, "PATH": "/usr/bin:/bin"}
    r = subprocess.run(["/bin/bash", os.path.join(K, "garage-connect"), "--owner", "123456789012345678"],
                       capture_output=True, text=True, timeout=60, env=env)
    if idchief:
        want("C5 driver login, chief exists: STOP", "have their own logins here" in r.stdout, r.stdout)
    else:
        want("C5 driver login, no chief: no office-login STOP", "have their own logins here" not in r.stdout, r.stdout)

# W1-W6 words
k1 = src("K1-starter-guide.md")
want("W1 K1 names the office setup with --sums", "sudo bash garage-office-setup.sh --name YOURNAME --sums KIT_HASH" in k1)
want("W2 K1 says one Claude account, no login by hand", "one Claude account; no new Claude account" in k1 and "You make no login by hand" in k1)
want("W3 K1 starts each office in its own login", "sudo -iu chief`, then `~/garage/bin/start-chief`" in k1)
want("W4 lock-or-rule: K1 and README", "waits for your Ignition before anything that matters" in k1
     and "waits for your Ignition before anything big" in src("README.md"))
k6 = src("K6-discord-steps.md")
want("W5 lock-or-rule: K6", "You change the list only from your own terminal" in k6 and "ignore other bots' messages" in k6
     and "Bots can't hear" not in k6)
gs = src("garage-setup.sh")
want("W6 setup prints the office setup line and step 12 words", "garage-office-setup.sh in place of garage-review-setup.sh" in gs
     and "The run step needs no secret" in gs and "never an office's window" in gs)
want("W7 headers say v1.8", "Kit v1.7" not in src("garage-connect").splitlines()[1]
     and "Kit v1.7" not in src("garage-review-setup.sh").splitlines()[1])

print(f"{n - len(fails)}/{n} PASS" if not fails else f"{len(fails)} FAIL of {n}: {', '.join(fails)}")
sys.exit(1 if fails else 0)
