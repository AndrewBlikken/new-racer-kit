#!/usr/bin/python3 -I
"""Tests for garage-backup v0.2 (the recovery phrase; Work Order 273). Each test runs the tool in a throwaway HOME, in a
pseudo-terminal as a person would; nothing outside the temp dir. Run:
  python3 -I -B test_garage-backup-v0.2.py <v0.2 tool> <words file> [<v0.1 tool, for the old-backup test>]"""
import glob, hashlib, io, os, pty, re, select, shutil, signal, subprocess, sys, tarfile, tempfile, termios, time

TOOL, WORDS = sys.argv[1], sys.argv[2]
OLD = sys.argv[3] if len(sys.argv) > 3 else None
WL = open(WORDS).read()
WSET = set(WL.split())
results = []


def t(name):
    def deco(f):
        results.append((name, f))
        return f
    return deco


class Box:
    def __init__(self):
        self.root = tempfile.mkdtemp(prefix="gb2t-")
        self.home, self.dest = self.root + "/home", self.root + "/drive"
        os.makedirs(self.home + "/garage/items")
        os.makedirs(self.home + "/garage/bin")
        os.makedirs(self.dest)
        shutil.copy(WORDS, self.home + "/garage/bin/garage-backup-words.txt")
        self.w("garage/root.md", "my rules\n")
        self.w("garage/items/router.md", "router page\n")
        self.w(".claude/settings.json", "{}\n")
        self.w(".claude/channels/discord/.env", "DISCORD_BOT_TOKEN=FAKE-TOKEN-XYZ\n")
        self.phrase, self.rd = None, None

    def w(self, rel, text):
        p = os.path.join(self.home, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(text)

    def env(self, extra=None):
        e = {"HOME": self.home, "PATH": "/usr/bin:/bin", "LANG": "C"}
        e.update(extra or {})
        return e

    def run(self, *args, tool=None):
        return subprocess.run([sys.executable, "-I", tool or TOOL] + list(args), capture_output=True, text=True,
                              env=self.env(), timeout=180, stdin=subprocess.DEVNULL)

    def tty(self, *args, answers=(), env_extra=None, tool=None, paste_key=None, interrupt=False):
        """A pseudo-terminal. Each answer is typed when a '(hidden): ' prompt shows with echo off. '@' = the words the
        tool showed. paste_key: a v0.1 key block, typed at the v0.1 paste prompt. interrupt (r2): SIGINT, as Ctrl-C,
        at the first hidden prompt."""
        m, sl = pty.openpty()
        p = subprocess.Popen([sys.executable, "-I", tool or TOOL] + list(args), stdin=sl, stdout=sl, stderr=sl,
                             env=self.env(env_extra), close_fds=True, start_new_session=True)
        os.close(sl)
        out, seen, todo, end = b"", 0, list(answers), time.time() + 180
        shown = None
        while time.time() < end:
            r, _, _ = select.select([m], [], [], 0.2)
            if r:
                try:
                    chunk = os.read(m, 65536)
                except OSError:
                    break
                if not chunk:
                    break
                out += chunk
            s = out.decode(errors="replace")
            if shown is None:
                mm = re.search(r"^    ([a-z]+(?: [a-z]+){7})\r?$", s, re.M)
                if mm:
                    shown = mm.group(1)
            n = s.count("(hidden): ")
            if interrupt and n:
                time.sleep(0.3)
                p.send_signal(signal.SIGINT)
                interrupt = False
            if todo and n > seen:
                try:
                    echo = termios.tcgetattr(m)[3] & termios.ECHO
                except termios.error:
                    echo = 0
                if not echo:
                    a = todo.pop(0)
                    os.write(m, ((shown or "") if a == "@" else a).encode() + b"\n")
                    seen = n
            if paste_key and "Nothing shows as you paste" in s:
                time.sleep(0.3)
                os.write(m, paste_key.encode() + b"\n\x04")
                paste_key = None
            if not r and p.poll() is not None:
                break
        p.wait(timeout=30)
        os.close(m)
        self.shown = shown
        return p.returncode, out.decode(errors="replace").replace("\r", "")

    def keygen(self):
        c, o = self.tty("keygen", answers=["@"])
        if c == 0:
            self.phrase = self.shown
        return c, o

    def backup(self, tool=None):
        r = self.run("run", "--to", self.dest, tool=tool)
        runs = sorted(glob.glob(self.dest + "/garage-backup/run-*"))
        self.rd = runs[-1] if runs else None
        return r

    def close(self):
        subprocess.run(["/usr/bin/rm", "-rf", "--one-file-system", "--", self.root])


def ok(cond, why):
    if not cond:
        raise AssertionError(str(why)[-600:])


def ready(b):
    c, o = b.keygen()
    ok(c == 0 and b.phrase, o)
    r = b.backup()
    ok(r.returncode == 0 and b.rd, r.stdout + r.stderr)


KD = "/garage/backup-key"


@t("G01 keygen: eight words from the list, shown once, typed back; public, fingerprint and LOCKED key kept")
def _(b):
    c, o = b.keygen()
    ok(c == 0 and "RESULT: recovery phrase set" in o, o)
    pw = (b.phrase or "").split()
    ok(len(pw) == 8 and all(w in WSET for w in pw), b.phrase)
    ok(o.count(b.phrase) == 1, "words shown more than once")
    kd = b.home + KD
    ok(sorted(os.listdir(kd)) == ["fingerprint.txt", "key-locked.asc", "public-key.asc"], os.listdir(kd))
    ok([oct(os.stat(kd + "/" + f).st_mode & 0o777) for f in ("fingerprint.txt", "key-locked.asc", "public-key.asc")]
       == ["0o644", "0o600", "0o644"], "modes")
    ok("PRIVATE KEY BLOCK" in open(kd + "/key-locked.asc").read() and "PRIVATE" not in open(kd + "/public-key.asc").read(), "kinds")
    ok("\x1b[2J\x1b[3J" in o.split(b.phrase, 1)[1], "screen not cleared after the words")


@t("G02 keygen: typed back wrong 3 times: STOP, nothing written, screen cleared before the STOP")
def _(b):
    c, o = b.tty("keygen", answers=["wrong words", "still wrong", "no"])
    ok(c == 1 and "never matched" in o and not os.path.exists(b.home + KD + "/key-locked.asc"), o)
    ok("\x1b[2J\x1b[3J" in o.split("never matched")[0].split(b.shown or "@@", 1)[-1], "not cleared before STOP")


@t("G20 (r2, Ledger 611) keygen: Ctrl-C at the type-back clears the screen after the words, STOPs, writes nothing")
def _(b):
    c, o = b.tty("keygen", interrupt=True)
    ok(c == 1 and "stopped at the type-back" in o and "Traceback" not in o, o)
    ok(b.shown and "\x1b[2J\x1b[3J" in o.split(b.shown, 1)[1], "screen not cleared after Ctrl-C")
    ok(not os.path.exists(b.home + KD + "/key-locked.asc"), "a key was written")


@t("G03 the locked key does not open with an empty phrase")
def _(b):
    ready(b)
    h = tempfile.mkdtemp(dir=b.root)
    subprocess.run(["/usr/bin/gpg", "--homedir", h, "--batch", "--import", b.home + KD + "/key-locked.asc"], capture_output=True)
    d = subprocess.run(["/usr/bin/gpg", "--homedir", h, "--batch", "--pinentry-mode", "loopback", "--passphrase", "",
                        "--decrypt", b.rd + "/garage.tar.gz.gpg"], capture_output=True)
    subprocess.run(["/usr/bin/gpgconf", "--homedir", h, "--kill", "all"])
    ok(d.returncode != 0, "opened with an empty phrase")


@t("G04 run with a phrase key: key-locked.asc, check.gpg, RESTORE.txt and 'key phrase' in the summary")
def _(b):
    ready(b)
    ok(all(os.path.isfile(b.rd + "/" + f) for f in ("key-locked.asc", "check.gpg", "RESTORE.txt")), os.listdir(b.rd))
    ok("key phrase" in open(b.rd + "/SUMMARY.txt").read(), "summary")


@t("G05 check-phrase, right words: PHRASE OK")
def _(b):
    ready(b)
    c, o = b.tty("check-phrase", b.rd, answers=[b.phrase])
    ok(c == 0 and "PHRASE OK" in o, o)


@t("G06 check-phrase, pasted with bracket-paste markers, a tab and capitals: OK")
def _(b):
    ready(b)
    c, o = b.tty("check-phrase", b.rd, answers=["\x1b[200~" + b.phrase.upper() + "\t\x1b[201~"])
    ok(c == 0 and "PHRASE OK" in o, o)


@t("G07 check-phrase, one word wrong: PHRASE WRONG, no word shown")
def _(b):
    ready(b)
    pw = b.phrase.split()
    wrong = " ".join(pw[:7] + [sorted(WSET - set(pw))[0]])
    c, o = b.tty("check-phrase", b.rd, answers=[wrong])
    ok(c == 1 and "PHRASE WRONG" in o and not any(w in o for w in pw), o)


@t("G08 test-restore, right words: RESTORE PASS")
def _(b):
    ready(b)
    c, o = b.tty("test-restore", b.rd, answers=[b.phrase])
    ok(c == 0 and "RESTORE PASS" in o, o)


@t("G09 test-restore, wrong words: STOP, nothing opened")
def _(b):
    ready(b)
    c, o = b.tty("test-restore", b.rd, answers=["able able able able able able able able"])
    ok(c == 1 and "PHRASE WRONG" in o and "RESTORE" not in o.replace("RESTORE.txt", ""), o)


@t("G10 restore --into a new folder writes every file, checked")
def _(b):
    ready(b)
    into = b.root + "/back"
    c, o = b.tty("restore", b.rd, "--into", into, answers=[b.phrase])
    ok(c == 0 and "RESTORE WROTE" in o and open(into + "/garage/root.md").read() == "my rules\n", o)


@t("G11 RESTORE.txt's steps open the run on 'another computer': plain gpg, the run folder and the words")
def _(b):
    ready(b)
    h = tempfile.mkdtemp(dir=b.root)
    subprocess.run(["/usr/bin/gpg", "--homedir", h, "--batch", "--import", b.rd + "/key-locked.asc"], capture_output=True)
    r, w = os.pipe(); os.write(w, (b.phrase + "\n").encode()); os.close(w)
    d = subprocess.run(["/usr/bin/gpg", "--homedir", h, "--batch", "--pinentry-mode", "loopback", "--passphrase-fd",
                        str(r), "--decrypt", b.rd + "/garage.tar.gz.gpg"], capture_output=True, pass_fds=(r,))
    os.close(r)
    subprocess.run(["/usr/bin/gpgconf", "--homedir", h, "--kill", "all"])
    names = tarfile.open(fileobj=io.BytesIO(d.stdout), mode="r:gz").getnames() if d.returncode == 0 else []
    ok("garage/root.md" in names and not any("channels" in n for n in names), (d.returncode, d.stderr[-200:], names))
    ok("tar -xz -C ../restored" in open(b.rd + "/RESTORE.txt").read(), "RESTORE.txt steps")


@t("G12 a changed key-locked.asc in the run folder is refused")
def _(b):
    ready(b)
    with open(b.rd + "/key-locked.asc", "ab") as f:
        f.write(b"\n")
    c, o = b.tty("check-phrase", b.rd, answers=[b.phrase])
    ok(c == 1 and "changed since" in o, o)


@t("G13 check-phrase and keygen refuse without a terminal")
def _(b):
    ready(b)
    r = b.run("check-phrase", b.rd)
    ok(r.returncode == 1 and "terminal" in r.stdout, r.stdout)
    b2 = Box()
    try:
        r = b2.run("keygen")
        ok(r.returncode == 1 and "terminal" in r.stdout and not os.path.exists(b2.home + KD), r.stdout)
    finally:
        b2.close()


@t("G14 keygen and check-phrase refuse inside a Claude Code session (CLAUDECODE set)")
def _(b):
    c, o = b.tty("keygen", env_extra={"CLAUDECODE": "1"})
    ok(c == 1 and "Claude session" in o and not os.path.exists(b.home + KD), o)


@t("G15 a missing or changed word list STOPs keygen, nothing written")
def _(b):
    os.remove(b.home + "/garage/bin/garage-backup-words.txt")
    c, o = b.tty("keygen")
    ok(c == 1 and "word list" in o and "missing" in o, o)
    open(b.home + "/garage/bin/garage-backup-words.txt", "w").write(WL + "extra\n")
    c, o = b.tty("keygen")
    ok(c == 1 and "not the kit's" in o and not os.path.exists(b.home + KD), o)


@t("G16 a second keygen STOPs and changes nothing")
def _(b):
    ready(b)
    before = open(b.home + KD + "/key-locked.asc").read()
    c, o = b.tty("keygen", answers=["@"])
    ok(c == 1 and "exists already" in o and open(b.home + KD + "/key-locked.asc").read() == before, o)


@t("G17 the words are written to no file (home, drive, temp)")
def _(b):
    ready(b)
    b.tty("check-phrase", b.rd, answers=[b.phrase])
    b.tty("test-restore", b.rd, answers=[b.phrase])
    hits = []
    for top in (b.root, tempfile.gettempdir()):
        for d, ds, fs in os.walk(top):
            for f in fs:
                p = os.path.join(d, f)
                try:
                    if os.path.isfile(p) and not os.path.islink(p) and b.phrase.encode() in open(p, "rb").read():
                        hits.append(p)
                except OSError:
                    pass
    ok(not hits, hits)
    ok(not glob.glob(tempfile.gettempdir() + "/gbk-*"), "keyring left behind")


@t("G18 the secrets stay out: the bot token file and .env are not in the backup")
def _(b):
    ready(b)
    c, o = b.tty("test-restore", b.rd, answers=[b.phrase])
    ok("FAKE-TOKEN" not in o and c == 0, o)
    ok("channels" not in open(b.rd + "/SUMMARY.txt").read(), "summary")


if OLD:
    @t("G19 a v0.1 backup (key block) still opens with v0.2: paste the key block")
    def _(b):
        c, o = b.tty("keygen", tool=OLD)
        m = re.search(r"-----BEGIN PGP PRIVATE KEY BLOCK-----.*?-----END PGP PRIVATE KEY BLOCK-----", o, re.S)
        ok(c == 0 and m, o)
        r = b.backup(tool=OLD)
        ok(r.returncode == 0 and b.rd, r.stdout)
        c, o = b.tty("test-restore", b.rd, paste_key=m.group(0))
        ok(c == 0 and "RESTORE PASS" in o, o)


passed = 0
for name, f in results:
    b = Box()
    try:
        f(b)
        print("PASS " + name)
        passed += 1
    except AssertionError as e:
        print("FAIL %s -- %s" % (name, e))
    except Exception as e:
        print("FAIL %s -- %s: %s" % (name, type(e).__name__, e))
    finally:
        b.close()
print("%d/%d" % (passed, len(results)))
sys.exit(0 if passed == len(results) else 1)
