#!/usr/bin/python3 -I
"""test_kit-v1.7.py (BAY 1 · Crew, 2026-12-13, Work Order 138). No root, no network, no real account: fake claude,
curl and id on PATH, everything in one temp folder. usage: python3 -I test_kit-v1.7.py <kit-v1.7 folder>"""
import hashlib, os, shutil, stat, subprocess, sys, tempfile

KIT = os.path.abspath(sys.argv[1])
T = tempfile.mkdtemp(prefix="kit17-")
FAKE = T + "/fakebin"
os.makedirs(FAKE)
results = []
TOKEN = "A" * 24 + "." + "b" * 6 + "." + "C" * 38


def want(name, cond, info=""):
    results.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + ("" if cond or not info else "  [" + str(info)[-400:] + "]"))


def w(path, text, mode=0o755):
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, mode)


# fake claude: 'plugin list' prints the state file; 'plugin install X' appends X
w(FAKE + "/claude", '#!/bin/bash\nS="$HOME/.fake-plugins"\nif [ "$1 $2" = "plugin list" ]; then cat "$S" 2>/dev/null; exit 0; fi\n'
  'if [ "$1 $2" = "plugin install" ]; then echo "$3" >> "$S"; echo "installed $3"; exit 0; fi\nexit 9\n')
# fake curl: writes an install script that makes ~/.bun/bin/bun
w(FAKE + "/curl", '#!/bin/bash\nout=""\nwhile [ $# -gt 0 ]; do [ "$1" = -o ] && out="$2"; shift; done\n'
  'printf \'mkdir -p "$HOME/.bun/bin"; printf "#!/bin/sh\\\\n" > "$HOME/.bun/bin/bun"; chmod 755 "$HOME/.bun/bin/bun"\\n\' > "$out"\n')
# fake id: -u prints FAKE_UID (default 1000), -un prints FAKE_UN (default racer)
w(FAKE + "/id", '#!/bin/bash\ncase "$1" in -u) echo "${FAKE_UID:-1000}";; -un) echo "${FAKE_UN:-racer}";; *) /usr/bin/id "$@";; esac\n')


def run(cmd, home, stdin="", extra=None, path_fake=True):
    env = {"PATH": (FAKE + ":" if path_fake else "") + "/usr/bin:/bin", "HOME": home, "LANG": "C.UTF-8"}
    env.update(extra or {})
    r = subprocess.run(cmd, input=stdin, capture_output=True, text=True, env=env, timeout=60)
    return r.returncode, r.stdout + r.stderr


def newhome(n):
    h = T + "/" + n
    os.makedirs(h)
    return h


SETUP = ["/bin/bash", KIT + "/garage-setup.sh"]
src_all = "".join(open(KIT + "/" + f).read() for f in ("garage-setup.sh", "garage-connect", "garage-add-item"))
want("K01 setup, connect and add-item hold no sudo", "sudo " not in src_all.replace("sudo apt install", "").replace(
    "sudo bash garage-review-setup.sh", "").replace("sudo -iu review", ""))

# ---- garage-setup.sh
H = newhome("h1")
c, o = run(SETUP + ["--name", "Sam"], H)
R = open(H + "/garage/root.md").read() if os.path.isfile(H + "/garage/root.md") else ""
want("K02 setup with no options passes", c == 0 and R, o)
want("K03 r7: root.md has no quiet-hours line at all", "uiet hours" not in R and "QLINE" not in R, R[-600:])
want("K04 no board: the paste-here line stays", "Board link: (paste it here when you make the Sheet)" in R)
want("K05 root.md carries the four why lines under items 1-4", R.count("   Why: ") == 4 and
     R.index("1. Anything") < R.index("   Why: admin") < R.index("2. Anything"))
gai = H + "/garage/bin/garage-add-item"
want("K06 garage-add-item installed, 0755, equal to the kit's copy", os.path.isfile(gai) and
     stat.S_IMODE(os.stat(gai).st_mode) == 0o755 and open(gai, "rb").read() == open(KIT + "/garage-add-item", "rb").read())
want("K07 items/ folder made", os.path.isdir(H + "/garage/items"))
want("K08 no template braces left in any file", all("{{" not in open(os.path.join(dp, f)).read()
                                                     for dp, _, fs in os.walk(H + "/garage") for f in fs))
c, o = run(SETUP + ["--name", "Sam"], H)
want("K09 setup never overwrites", c == 1 and "already exists" in o, o)

H = newhome("h2")
link = "https://docs.google.com/spreadsheets/d/1AbC_dEf-123456789012345/edit?usp=sharing&x=1#gid=0"
c, o = run(SETUP + ["--name", "Sam", "--board", link], H)
R = open(H + "/garage/root.md").read() if c == 0 else ""
want("K10 --board writes the exact link (with & and #) on the Board link line", ("Board link: " + link) in R, o + R[-300:])
want("K11 r7: --quiet is refused as an unknown option", run(SETUP + ["--name", "Sam", "--quiet", "23-07"], newhome("hq"))[1].find("unknown option --quiet") >= 0)
want("K12 setup notes: step 1 says the link is in place", "link is on root.md" in o, o)
for n, args, msg in [("K13", ["--board", "http://evil.example/x"], "--board must"),
                     ("K14", ["--board", "https://docs.google.com/spreadsheets/d/1AbC_dEf-123456789012345/edit;rm -rf ~"], "--board must"),
                     ("K15", ["--quiet", "22-06"], "unknown option --quiet")]:
    H = newhome("h" + n)
    c, o = run(SETUP + ["--name", "Sam"] + args, H)
    want(n + " bad " + args[0] + " refused; nothing made", c == 2 and msg in o and not os.path.exists(H + "/garage"), o)

# ---- garage-connect
CONN = ["/bin/bash", KIT + "/garage-connect"]
OWN = "123456789012345678"
H = newhome("c1")
c, o = run(CONN + ["--owner", OWN], H)
want("K16 connect before setup stops", c == 1 and "run garage-setup.sh first" in o, o)
run(SETUP + ["--name", "Sam"], H)
c, o = run(CONN + ["--owner", "12"], H)
want("K17 a bad --owner is refused", c == 2 and "--owner must" in o, o)
c, o = run(CONN + ["--owner", OWN], H, extra={"FAKE_UID": "0"})
want("K18 connect as root is refused", c == 2 and "not with sudo" in o, o)
c, o = run(CONN + ["--owner", OWN], H, stdin="no\n")
want("K19 Bun: a 'no' stops before the plugin and before any token", c == 1 and "Bun not installed" in o and
     not os.path.exists(H + "/.fake-plugins") and not os.path.exists(H + "/.claude"), o)
c, o = run(CONN + ["--owner", OWN], H, stdin="yes\n" + TOKEN + "\n" + TOKEN + "\n")
want("K20 full run as yourself: CONNECT PASS for navi and chief", c == 0 and "CONNECT PASS for navi chief" in o, o)
want("K21 Bun installed through the downloaded script, sha256 shown first", os.path.isfile(H + "/.bun/bin/bun") and
     "sha256 " in o and o.index("sha256 ") < o.index("Run it now?"), o)
want("K22 plugin installed once", open(H + "/.fake-plugins").read().count("discord@claude-plugins-official") == 1)
envs = [H + "/.claude/channels/discord-%s/.env" % s for s in ("navi", "chief")]
want("K23 both tokens written 0600 by s5-radio", all(os.path.isfile(e) and stat.S_IMODE(os.stat(e).st_mode) == 0o600
                                                     for e in envs), o)
want("K24 the token never appears in the output", TOKEN not in o and TOKEN[:20] not in o)
want("K25 start-navi and start-chief made; no start-review", os.path.isfile(H + "/garage/bin/start-navi") and
     os.path.isfile(H + "/garage/bin/start-chief") and not os.path.exists(H + "/garage/bin/start-review"))
before = {e: open(e).read() for e in envs}
c, o = run(CONN + ["--owner", OWN], H)
want("K26 a second run changes nothing and asks for nothing", c == 0 and "already here" in o and "already installed" in o
     and o.count("has its bot token already") == 2 and "already made" in o and all(open(e).read() == before[e] for e in envs), o)
os.unlink(H + "/garage/bin/start-chief")
c, o = run(CONN + ["--owner", OWN], H)
want("K27 one start command missing: stops rather than overwrite the other", c == 1 and "move" in o and
     os.path.isfile(H + "/garage/bin/start-navi"), o)

H = newhome("c2")
run(SETUP + ["--name", "Sam"], H)
c, o = run(CONN + ["--owner", OWN], H, stdin="yes\n" + TOKEN + "\n", extra={"FAKE_UN": "review"})
want("K28 as review: only the review seat", c == 0 and "CONNECT PASS for review" in o and
     os.path.isfile(H + "/garage/bin/start-review") and not os.path.exists(H + "/garage/bin/start-navi"), o)

H = newhome("c3")
run(SETUP + ["--name", "Sam"], H)
c, o = run(CONN + ["--owner", OWN], H, stdin="yes\nnot-a-token\n")
want("K29 a bad token: s5-radio refuses, connect stops, no start command", c != 0 and "does not look like a bot token" in o
     and not os.path.exists(H + "/garage/bin/start-navi"), o)

# ---- garage-review-setup.sh (only what runs without root)
RS = ["/bin/bash", KIT + "/garage-review-setup.sh"]
KSUMS = hashlib.sha256(open(KIT + "/SHA256SUMS", "rb").read()).hexdigest()
STMP = T + "/stagetmp"
os.makedirs(STMP)
H = newhome("r1")
c, o = run(RS + ["--name", "Sam", "--sums", KSUMS], H)
want("K30 review setup without sudo stops", c == 2 and "needs admin" in o, o)
c, o = run(RS + ["--dry-run", "--name", "Sam", "--sums", KSUMS, "--board", link], H, extra={"TMPDIR": STMP})
want("K31 --dry-run with the kit's real fingerprint: checked, prints the plan, changes nothing, leaves no stage",
     c == 0 and "1 kit checked" in o and "DRY RUN" in o and "garage-setup.sh --name Sam --board" in o and
     os.listdir(H) == [] and os.listdir(STMP) == [], (o, os.listdir(STMP)))
c, o = run(RS + ["--name", "Sam;id", "--sums", KSUMS], H)
want("K32 a bad --name is refused", c == 2 and "--name must" in o, o)
c, o = run(RS + ["--name", "Sam", "--sums", KSUMS], H, extra={"FAKE_UID": "0", "SUDO_USER": "review"}, path_fake=True)
want("K33 as root from the review login: refused", c == 2 and "not from review" in o, o)
c, o = run(RS + ["--name", "Sam", "--sums", KSUMS], H, extra={"FAKE_UID": "0"})
want("K34 as root with no SUDO_USER (a root shell): refused", c == 2 and "not from a root shell" in o, o)
rs = open(KIT + "/garage-review-setup.sh").read()
want("K35 review setup: no network tool, no password set; its one rm is its own stage; STOPs while review runs",
     not any(x in rs for x in ("curl", "wget", "chpasswd")) and "--disabled-password" in rs and
     rs.count("rm -") == 1 and 'rm -rf --one-file-system -- "$STAGE"' in rs and "pgrep -u review" in rs)


def kitcopy(tag):
    d = T + "/kitcopy-" + tag
    shutil.copytree(KIT, d, symlinks=True)
    return d


for n, tag, change, msg in [
        ("K37", "wrong", None, "not the one whose fingerprint you typed"),
        ("K38", "tamper", lambda d: open(d + "/garage-setup.sh", "a").write("# planted\n"), "does not match"),
        ("K39", "extra", lambda d: open(d + "/planted.sh", "w").write("x\n"), "does not list"),
        ("K40", "link", lambda d: os.symlink("/etc/passwd", d + "/install/l"), "holds a link"),
        ("K43", "fifo", lambda d: os.mkfifo(d + "/install/p"), "another special file"),
        ("K45", "git-plus-extra", lambda d: (os.makedirs(d + "/.git/hooks"), open(d + "/.git/config", "w").write("x\n"),
                                             open(d + "/install/extra.sh", "w").write("x\n")), "does not list"),
        ("K41", "nosums", lambda d: os.unlink(d + "/SHA256SUMS"), "has no SHA256SUMS")]:
    d = kitcopy(tag)
    if change:
        change(d)
    typed = "0" * 64 if tag == "wrong" else KSUMS
    c, o = run(["/bin/bash", d + "/garage-review-setup.sh", "--dry-run", "--name", "Sam", "--sums", typed], H,
               extra={"TMPDIR": STMP})
    want(n + " review setup checks its staged copy: " + tag + " -> STOP, no plan, no stage left",
         c == 1 and msg in o and "DRY RUN" not in o and os.listdir(STMP) == [], (o, os.listdir(STMP)))
c, o = run(RS + ["--dry-run", "--name", "Sam", "--sums", "abc"], H)
want("K42 a --sums that is not 64 hex is refused", c == 2 and "--sums must" in o, o)
d = kitcopy("git")
os.makedirs(d + "/.git/hooks")
open(d + "/.git/config", "w").write("[core]\n")
os.symlink("/etc/passwd", d + "/.git/hooks/post-checkout")
c, o = run(["/bin/bash", d + "/garage-review-setup.sh", "--dry-run", "--name", "Sam", "--sums", KSUMS], H, extra={"TMPDIR": STMP})
want("K44 a git clone (.git with a link in it) passes the check: .git is left out of the stage (Press 4142 F1)",
     c == 0 and "1 kit checked" in o and os.listdir(STMP) == [], o)
H = newhome("r9")
run(SETUP + ["--name", "Sam"], H)
c, o = 0, open(H + "/garage/SETUP-NOTES.txt").read()
want("K46 setup's next steps give step 3 with --sums KIT_HASH (Press 4142 F2)", "--sums KIT_HASH" in o, o)
want("K49 the next steps name garage-backup, run in your own terminal", "garage-backup keygen" in o and
     "never an office's window" in o, o)

# ---- r5: garage-backup and the seat deny lines (Work Order 156)
H = newhome("r5")
c, o = run(SETUP + ["--name", "Sam"], H)
gb = H + "/garage/bin/garage-backup"
want("K47 garage-backup installed, 0755, equal to the kit's copy", c == 0 and os.path.isfile(gb) and
     stat.S_IMODE(os.stat(gb).st_mode) == 0o755 and open(gb, "rb").read() == open(KIT + "/garage-backup", "rb").read(), o)
import json as _json
ok48 = True
for s in ("chief", "navi", "review"):
    p = H + "/garage/seats/%s/.claude/settings.json" % s
    try:
        d48 = _json.load(open(p))["permissions"]["deny"]
    except Exception as e:
        ok48, d48 = False, str(e)
    ok48 = ok48 and d48 == ["Bash(*garage-backup*keygen*)", "Bash(*garage-backup*check-phrase*)",
                            "Bash(*garage-backup*restore*)"]                       # v1.7.1: check-phrase added
want("K48 each seat folder denies Bash naming garage-backup keygen, check-phrase or restore (the 4176 kit guard rule)", ok48, d48)
wl = H + "/garage/bin/garage-backup-words.txt"                                       # v1.7.1 (Work Order 273)
want("K53 the phrase word list is installed, 0644, equal to the kit's copy", os.path.isfile(wl) and
     stat.S_IMODE(os.stat(wl).st_mode) == 0o644 and open(wl, "rb").read() == open(KIT + "/garage-backup-words.txt", "rb").read())
pat = [x[5:-1].replace("*", ".*") for x in d48] if ok48 else []
import re as _re
cmds = ["garage-backup keygen", "~/garage/bin/garage-backup test-restore /d/run-1", "garage-backup restore /d/run-1 --into /tmp/x",
        "script -qc 'garage-backup keygen' /dev/null", "unbuffer ~/garage/bin/garage-backup keygen",
        "garage-backup check-phrase /d/run-1", "script -qc '~/garage/bin/garage-backup check-phrase /d/run-1' /dev/null"]
want("K50 the deny patterns cover the plain, full-path and wrapped forms (script -qc, unbuffer); run --to is not denied",
     all(any(_re.fullmatch(p, c50) for p in pat) for c50 in cmds) and
     not any(_re.fullmatch(p, "garage-backup run --to /media/d") for p in pat), pat)
r = subprocess.run([sys.executable, "-I", "-B", KIT + "/test_garage-backup.py",
                    KIT + "/garage-backup"], capture_output=True, text=True, timeout=900)
want("K51 garage-backup suite passes against the kit's copy", r.stdout.strip().endswith("35/35"), r.stdout[-300:])
src = open(KIT + "/garage-setup.sh").read()
want("K52 setup stops if garage-backup or its word list is missing from the kit", 'garage-backup is missing from the kit folder' in src
     and 'garage-backup-words.txt is missing from the kit folder' in src)

# ---- garage-add-item's own suite
r = subprocess.run([sys.executable, "-I", "-B", KIT + "/test_garage-add-item.py", KIT],
                   capture_output=True, text=True, timeout=120)
want("K36 garage-add-item suite passes against the kit's copy", r.stdout.strip().endswith("20/20"), r.stdout[-300:])

shutil.rmtree(T, ignore_errors=True)
print("%d/%d" % (sum(results), len(results)))
