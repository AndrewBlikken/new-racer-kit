#!/usr/bin/python3 -I
"""Tests for garage-backup v0.2 (kit v1.7.1): the v0.1 suite ported to the recovery phrase (keygen and the key are the words).
Run: python3 -I test_garage-backup.py [path-to-tool]"""
import glob, os, pty, re, select, shutil, subprocess, sys, tempfile, termios, time

TOOL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "garage-backup")
results = []


def t(name):
    def deco(f):
        results.append((name, f))
        return f
    return deco


class Box:
    def __init__(self):
        self.root = tempfile.mkdtemp(prefix="gbt-")
        self.home = os.path.join(self.root, "home")
        self.dest = os.path.join(self.root, "drive")
        os.makedirs(self.home + "/garage/items")
        os.makedirs(self.home + "/.claude/channels/discord")
        os.makedirs(self.dest)
        self.w("garage/root.md", "my rules\n")
        self.w("garage/items/router.md", "router page\n")
        self.w(".claude/settings.json", "{}\n")
        self.w(".claude/CLAUDE.md", "seat file\n")
        self.w(".claude/channels/discord/.env", "DISCORD_BOT_TOKEN=FAKE-TOKEN-XYZ\n")
        self.w(".claude/.credentials.json", "{\"fake\": \"CRED-XYZ\"}\n")
        self.w("other.txt", "not taken\n")
        os.makedirs(self.home + "/garage/bin", exist_ok=True)   # v0.2: the word list, as garage-setup.sh puts it
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(TOOL)), "garage-backup-words.txt"),
                    self.home + "/garage/bin/garage-backup-words.txt")

    def w(self, rel, text):
        p = os.path.join(self.home, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(text)

    def run(self, *args, stdin=None):
        env = {"HOME": self.home, "PATH": "/usr/bin:/bin", "LANG": "C"}
        return subprocess.run([sys.executable, "-I", TOOL] + list(args), input=stdin, capture_output=True, text=True,
                              env=env, timeout=120)

    def tty(self, *args, key=None, env_extra=None, on_prompt=None):
        """Run in a pseudo-terminal, as a person would. The key is typed only once the tool has turned echo off."""
        env = {"HOME": self.home, "PATH": "/usr/bin:/bin", "LANG": "C"}
        env.update(env_extra or {})
        m, sl = pty.openpty()
        p = subprocess.Popen([sys.executable, "-I", TOOL] + list(args), stdin=sl, stdout=sl, stderr=sl, env=env,
                             close_fds=True)
        os.close(sl)
        out, sent, end, prompt_at = b"", False, time.time() + 120, None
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
            if key is not None and not sent and b"(hidden): " in out:      # v0.2: the words at a getpass prompt
                try:
                    echo = termios.tcgetattr(m)[3] & termios.ECHO
                except termios.error:
                    echo = 1
                prompt_at = prompt_at or time.time()
                if not echo or time.time() - prompt_at > 5:
                    if on_prompt:
                        on_prompt()
                    os.write(m, key.strip().encode() + b"\n")
                    sent = True
            if key is not None and not sent and b"Nothing shows as you paste" in out:
                if prompt_at is None and on_prompt:
                    on_prompt()                      # the keyring exists now: the tool is waiting for the key
                prompt_at = prompt_at or time.time()
                try:
                    echo = termios.tcgetattr(m)[3] & termios.ECHO
                except termios.error:
                    echo = 1
                # type once echo is off; if it is still on after 5 s, type anyway, so an echoing tool shows the key
                # (and B24 fails) instead of hanging
                if not echo or time.time() - prompt_at > 5:
                    os.write(m, key.encode() + (b"" if key.endswith("\n") else b"\n"))
                    os.write(m, b"\x04")
                    sent = True
            if not r and p.poll() is not None:
                break
        p.wait(timeout=30)
        os.close(m)
        return subprocess.CompletedProcess(args, p.returncode, out.decode(errors="replace").replace("\r", ""), "")

    def keygen(self):
        """v0.2: keygen shows eight words and asks for them back; self.key is the words (what test-restore asks for)."""
        env = {"HOME": self.home, "PATH": "/usr/bin:/bin", "LANG": "C"}
        m, sl = pty.openpty()
        p = subprocess.Popen([sys.executable, "-I", TOOL, "keygen"], stdin=sl, stdout=sl, stderr=sl, env=env,
                             close_fds=True)
        os.close(sl)
        out, words, sent, end = b"", None, False, time.time() + 120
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
            if words is None:
                mm = re.search(r"^    ([a-z]+(?: [a-z]+){7})\r?$", s, re.M)
                words = mm.group(1) if mm else None
            if words and not sent and "(hidden): " in s:
                os.write(m, words.encode() + b"\n")
                sent = True
            if not r and p.poll() is not None:
                break
        p.wait(timeout=30)
        os.close(m)
        self.key = words if p.returncode == 0 else None
        return subprocess.CompletedProcess(["keygen"], p.returncode, out.decode(errors="replace").replace("\r", ""), "")

    def backup(self):
        r = self.run("run", "--to", self.dest)
        runs = sorted(glob.glob(self.dest + "/garage-backup/run-*"))
        self.rd = runs[-1] if runs else None
        return r

    def close(self):
        subprocess.run(["/usr/bin/rm", "-rf", "--one-file-system", "--", self.root])


def ok(cond, why):
    if not cond:
        raise AssertionError(why)


@t("B01 usage with no args STOPs")
def _(b):
    r = b.run()
    ok(r.returncode == 1 and "STOP: use:" in r.stdout, r.stdout)


@t("B02 run before keygen STOPs")
def _(b):
    r = b.run("run", "--to", b.dest)
    ok(r.returncode == 1 and "no backup key" in r.stdout, r.stdout)


@t("B03 keygen keeps only the public half and prints the private once")
def _(b):
    r = b.keygen()
    ok(r.returncode == 0 and b.key, r.stdout + r.stderr)
    kd = b.home + "/garage/backup-key"
    ok(sorted(os.listdir(kd)) == ["fingerprint.txt", "key-locked.asc", "public-key.asc"], os.listdir(kd))   # v0.2
    ok("PRIVATE" not in open(kd + "/public-key.asc").read(), "private in key dir")
    ok(not glob.glob(tempfile.gettempdir() + "/gbk-keygen-*"), "keyring left behind")


@t("B04 second keygen STOPs and changes nothing")
def _(b):
    b.keygen()
    before = open(b.home + "/garage/backup-key/public-key.asc").read()
    r = b.tty("keygen")
    ok(r.returncode == 1 and "exists already" in r.stdout and "PRIVATE" not in r.stdout, r.stdout)
    ok(open(b.home + "/garage/backup-key/public-key.asc").read() == before, "key changed")


@t("B05 run then test-restore PASSes")
def _(b):
    b.keygen()
    r = b.backup()
    ok(r.returncode == 0 and b.rd, r.stdout + r.stderr)
    r = b.tty("test-restore", b.rd, key=b.key)
    ok(r.returncode == 0 and "RESTORE PASS" in r.stdout, r.stdout + r.stderr)


@t("B06 the backup never holds a token, the credentials file, or files outside the sources")
def _(b):
    b.keygen()
    b.backup()
    raw = open(b.rd + "/garage.tar.gz.gpg", "rb").read()
    ok(b"FAKE-TOKEN" not in raw and b"CRED-XYZ" not in raw, "plaintext in archive")
    r = b.tty("test-restore", b.rd, key=b.key)
    ok("RESTORE PASS" in r.stdout, r.stdout)
    ok("other.txt" not in r.stdout, r.stdout)


@t("B07 summary counts the right files")
def _(b):
    b.keygen()
    b.backup()
    s = open(b.rd + "/SUMMARY.txt").read()
    # garage/root.md, garage/items/router.md, garage/backup-key/{public-key.asc,fingerprint.txt},
    # .claude/settings.json, .claude/CLAUDE.md, v0.2: garage/backup-key/key-locked.asc, garage/bin/garage-backup-words.txt
    ok("files 8\n" in s and "regular 8\n" in s, s)


@t("B08 a changed archive is refused before any key is asked")
def _(b):
    b.keygen()
    b.backup()
    with open(b.rd + "/garage.tar.gz.gpg", "ab") as f:
        f.write(b"x")
    r = b.tty("test-restore", b.rd, key=b.key)
    ok(r.returncode == 1 and "not the one this run wrote" in r.stdout and "Paste" not in r.stdout, r.stdout)


@t("B09 the wrong key FAILs to open")
def _(b):
    b.keygen()
    b.backup()
    other = Box()
    try:
        other.keygen()
        r = b.tty("test-restore", b.rd, key=other.key)
        ok(r.returncode == 1 and "do not open" in r.stdout, r.stdout)   # v0.2: PHRASE WRONG
    finally:
        other.close()


@t("B10 a public key in place of the private one does not open")
def _(b):
    b.keygen()
    b.backup()
    pub = open(b.home + "/garage/backup-key/public-key.asc").read()
    r = b.tty("test-restore", b.rd, key=pub)
    ok(r.returncode == 1 and "RESTORE PASS" not in r.stdout, r.stdout)


@t("B11 --to inside ~/garage or ~/.claude STOPs")
def _(b):
    b.keygen()
    for p in (b.home + "/garage/items", b.home + "/.claude"):
        r = b.run("run", "--to", p)
        ok(r.returncode == 1 and "can't be inside" in r.stdout, r.stdout)


@t("B12 --to a link or a missing folder STOPs")
def _(b):
    b.keygen()
    os.symlink(b.dest, b.root + "/link")
    for p in (b.root + "/link", b.root + "/nope"):
        r = b.run("run", "--to", p)
        ok(r.returncode == 1 and "must be a folder" in r.stdout, r.stdout)


@t("B13 a private key put in public-key.asc STOPs the run")
def _(b):
    b.keygen()
    os.chmod(b.home + "/garage/backup-key/public-key.asc", 0o600)
    locked = open(b.home + "/garage/backup-key/key-locked.asc").read()   # v0.2: a private key block, as v0.1 B13 planted
    open(b.home + "/garage/backup-key/public-key.asc", "w").write(locked)
    r = b.backup()
    ok(r.returncode == 1 and "PRIVATE key" in r.stdout, r.stdout)


@t("B14 links are stored as links, never followed")
def _(b):
    b.keygen()
    b.w("secret-outside.txt", "OUTSIDE-SECRET\n")
    os.symlink(b.home + "/secret-outside.txt", b.home + "/garage/link-out")
    b.backup()
    r = b.tty("test-restore", b.rd, key=b.key)
    ok("RESTORE PASS" in r.stdout and "1 links" in r.stdout, r.stdout)
    ok("regular 8\n" in open(b.rd + "/SUMMARY.txt").read(), "link followed")


@t("B15 key, token and media names are skipped")
def _(b):
    b.keygen()
    for n in ("garage/x.token", "garage/.env", "garage/id_ed25519", "garage/photo.jpg", "garage/a.kdbx",
              "garage/.git/config", "garage/my-secret.txt"):
        b.w(n, "SKIPME\n")
    b.backup()
    ok("regular 8\n" in open(b.rd + "/SUMMARY.txt").read(), open(b.rd + "/SUMMARY.txt").read())


@t("B16 refuses to run as root (source check)")
def _(b):
    src = open(TOOL).read()
    m = src.split("def main")[1]
    ok("os.geteuid() == 0" in m and m.index("geteuid") < m.index("try:"), "no root check before work")


@t("B17 no network and no sudo in the tool")
def _(b):
    src = open(TOOL).read()
    for bad in ("import socket", "urllib", "http.client", "requests", "\"sudo\"", "'sudo'", "keyserver", "--recv"):
        ok(bad not in src, bad)


@t("B18 a run folder with a changed SUMMARY count FAILs")
def _(b):
    b.keygen()
    b.backup()
    p = b.rd + "/SUMMARY.txt"
    os.chmod(p, 0o600)
    s = open(p).read().replace("files 8", "files 9")
    open(p, "w").write(s)
    r = b.tty("test-restore", b.rd, key=b.key)
    ok(r.returncode == 1 and "RESTORE FAIL" in r.stdout, r.stdout)


@t("B19 test-restore writes nothing and leaves no keyring")
def _(b):
    b.keygen()
    b.backup()
    before = sorted(os.listdir(b.rd))
    b.tty("test-restore", b.rd, key=b.key)
    ok(sorted(os.listdir(b.rd)) == before, os.listdir(b.rd))
    ok(not glob.glob(tempfile.gettempdir() + "/gbk-*"), glob.glob(tempfile.gettempdir() + "/gbk-*"))


@t("B20 backup files are private to the owner")
def _(b):
    b.keygen()
    b.backup()
    for p in (b.dest + "/garage-backup", b.rd, b.rd + "/garage.tar.gz.gpg", b.rd + "/SUMMARY.txt"):
        ok(os.stat(p).st_mode & 0o077 == 0, "%s %o" % (p, os.stat(p).st_mode))


@t("B21 a linked folder is stored as a link, never walked into")
def _(b):
    b.keygen()
    b.w("outside/private.txt", "OUTSIDE\n")
    os.symlink(b.home + "/outside", b.home + "/garage/linkdir")
    b.backup()
    ok("regular 8\n" in open(b.rd + "/SUMMARY.txt").read(), open(b.rd + "/SUMMARY.txt").read())
    r = b.tty("test-restore", b.rd, key=b.key)
    ok("RESTORE PASS" in r.stdout and "1 links" in r.stdout, r.stdout)


@t("B22 keygen with no terminal (a seat's Bash) STOPs and shows no key")
def _(b):
    r = b.run("keygen")
    ok(r.returncode == 1 and "only in a terminal" in r.stdout and "PRIVATE KEY BLOCK" not in r.stdout, r.stdout)
    ok(not os.path.exists(b.home + "/garage/backup-key"), "key dir made")


@t("B23 test-restore with no terminal STOPs before asking for a key")
def _(b):
    b.keygen()
    b.backup()
    r = b.run("test-restore", b.rd, stdin=b.key)
    ok(r.returncode == 1 and "only in a terminal" in r.stdout and "Paste" not in r.stdout, r.stdout)


@t("B24 the pasted key is not echoed to the screen")
def _(b):
    b.keygen()
    b.backup()
    r = b.tty("test-restore", b.rd, key=b.key)
    ok("RESTORE PASS" in r.stdout and "BEGIN PGP PRIVATE KEY BLOCK" not in r.stdout, r.stdout[-600:])


@t("B25 skip names match in any case")
def _(b):
    b.keygen()
    for n in ("garage/.ENV", "garage/ID_RSA", "garage/MySecret.txt", "garage/Photo.JPG", "garage/X.Token"):
        b.w(n, "SKIPME\n")
    b.backup()
    ok("regular 8\n" in open(b.rd + "/SUMMARY.txt").read(), open(b.rd + "/SUMMARY.txt").read())


@t("B26 the restore keyring goes in XDG_RUNTIME_DIR when it is ours, and is removed")
def _(b):
    b.keygen()
    b.backup()
    rt = os.path.join(b.root, "runtime")
    os.mkdir(rt, 0o700)
    seen = []
    r = b.tty("test-restore", b.rd, key=b.key, env_extra={"XDG_RUNTIME_DIR": rt},
              on_prompt=lambda: seen.extend(os.listdir(rt)))
    ok("RESTORE PASS" in r.stdout, r.stdout[-400:])
    ok(len(seen) == 1 and seen[0].startswith("gbk-phrase-"), "keyring not in XDG_RUNTIME_DIR while waiting: %s" % seen)
    ok(os.listdir(rt) == [], os.listdir(rt))


@t("B27 a STOP tells the person to send only the STOP line")
def _(b):
    r = b.run("run", "--to", b.dest)
    ok("send only the STOP line, never a screen that shows a key block" in r.stdout, r.stdout)


@t("B28 keygen inside a Claude seat (CLAUDECODE set) STOPs even with a terminal")
def _(b):
    r = b.tty("keygen", env_extra={"CLAUDECODE": "1"})
    ok(r.returncode == 1 and "this is one of your offices (a Claude session)" in r.stdout and "PRIVATE KEY BLOCK" not in r.stdout, r.stdout)
    ok(not os.path.exists(b.home + "/garage/backup-key"), "key dir made")


@t("B29 restore writes every file into a new folder, equal to the original")
def _(b):
    b.keygen()
    b.backup()
    out = b.root + "/back"
    r = b.tty("restore", b.rd, "--into", out, key=b.key)
    ok(r.returncode == 0 and "RESTORE WROTE 8 files" in r.stdout, r.stdout[-500:])
    ok(open(out + "/garage/root.md").read() == "my rules\n" and open(out + "/garage/items/router.md").read() == "router page\n",
       os.listdir(out))
    ok("BEGIN PGP PRIVATE KEY BLOCK" not in r.stdout, "key echoed")


@t("B30 restore never writes into an existing folder")
def _(b):
    b.keygen()
    b.backup()
    os.mkdir(b.root + "/back")
    r = b.tty("restore", b.rd, "--into", b.root + "/back", key=b.key)
    ok(r.returncode == 1 and "must be a NEW folder" in r.stdout and os.listdir(b.root + "/back") == [], r.stdout)


@t("B31 restore never writes into ~/garage or ~/.claude")
def _(b):
    b.keygen()
    b.backup()
    for p in (b.home + "/garage/restored", b.home + "/.claude/restored"):
        r = b.tty("restore", b.rd, "--into", p, key=b.key)
        ok(r.returncode == 1 and "can't be inside" in r.stdout and not os.path.exists(p), r.stdout)


@t("B32 restore with no terminal STOPs and makes no folder")
def _(b):
    b.keygen()
    b.backup()
    r = b.run("restore", b.rd, "--into", b.root + "/back", stdin=b.key)
    ok(r.returncode == 1 and "only in a terminal" in r.stdout and not os.path.exists(b.root + "/back"), r.stdout)


@t("B33 restore lists links and never makes them")
def _(b):
    b.keygen()
    b.w("outside/private.txt", "OUTSIDE\n")
    os.symlink(b.home + "/outside", b.home + "/garage/linkdir")
    b.backup()
    out = b.root + "/back"
    r = b.tty("restore", b.rd, "--into", out, key=b.key)
    ok(r.returncode == 0 and "not made (a link): garage/linkdir" in r.stdout and not os.path.lexists(out + "/garage/linkdir"),
       r.stdout[-400:])


@t("B34 a changed archive is not opened by restore, and no folder is made")
def _(b):
    b.keygen()
    b.backup()
    with open(b.rd + "/garage.tar.gz.gpg", "ab") as f:
        f.write(b"x")
    r = b.tty("restore", b.rd, "--into", b.root + "/back", key=b.key)
    ok(r.returncode == 1 and "not the one this run wrote" in r.stdout and not os.path.exists(b.root + "/back"), r.stdout)


@t("B35 a backup holding a '../' name (sealed to your own key) writes nothing")
def _(b):
    import io as _io, tarfile as _tar, hashlib as _h
    b.keygen()
    b.backup()
    evil = b"EVIL\n"
    man = ("%s  ../escaped.txt\n" % _h.sha256(evil).hexdigest()).encode()
    buf = _io.BytesIO()
    with _tar.open(fileobj=buf, mode="w:gz") as t:
        for name, data in (("../escaped.txt", evil), (".garage-backup/MANIFEST.sha256", man)):
            ti = _tar.TarInfo(name)
            ti.size = len(data)
            t.addfile(ti, _io.BytesIO(data))
    gh = tempfile.mkdtemp(prefix="gbt-gpg-")
    try:
        g = ["/usr/bin/gpg", "--homedir", gh, "--batch"]
        subprocess.run(g + ["--import", b.home + "/garage/backup-key/public-key.asc"], capture_output=True)
        fpr = open(b.home + "/garage/backup-key/fingerprint.txt").read().split()[0]
        enc = subprocess.run(g + ["--trust-model", "always", "--encrypt", "-r", fpr], input=buf.getvalue(),
                             capture_output=True).stdout
    finally:
        subprocess.run(["/usr/bin/gpgconf", "--homedir", gh, "--kill", "all"], capture_output=True)
        shutil.rmtree(gh, ignore_errors=True)
    os.chmod(b.rd + "/garage.tar.gz.gpg", 0o600)
    open(b.rd + "/garage.tar.gz.gpg", "wb").write(enc)
    os.chmod(b.rd + "/SUMMARY.txt", 0o600)
    keep = [l for l in open(b.rd + "/SUMMARY.txt").read().splitlines() if l.split(" ")[0] in ("run", "key", "key_locked", "check")]
    open(b.rd + "/SUMMARY.txt", "w").write("\n".join(keep) + "\nfiles 1\narchive sha256 %s\n" % _h.sha256(enc).hexdigest())   # v0.2: keeps the phrase lines
    out = b.root + "/sub/back"
    os.mkdir(b.root + "/sub")
    r = b.tty("restore", b.rd, "--into", out, key=b.key)
    ok(r.returncode == 1 and "not a plain relative path" in r.stdout, r.stdout[-400:])
    ok(not os.path.exists(out) and not os.path.exists(b.root + "/sub/escaped.txt"), os.listdir(b.root + "/sub"))


def main():
    passed = 0
    for name, f in results:
        b = Box()
        try:
            f(b)
            passed += 1
            print("PASS", name)
        except Exception as e:
            print("FAIL", name, "--", str(e)[:300])
        finally:
            b.close()
    print("%d/%d" % (passed, len(results)))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
