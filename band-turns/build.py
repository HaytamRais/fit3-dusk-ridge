"""Builds dist/BandTurns.apk.   python band-turns/build.py     (needs tools/apk, see band-turns/README.md)"""
import glob, os, secrets, shutil, struct, subprocess, sys, zipfile
P = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(P); T = os.path.join(ROOT, "tools", "apk")
JAVA = os.path.join(glob.glob(os.path.join(T, "jdk", "*", "bin"))[0], "")
W = os.path.join(ROOT, "build", "phone"); KEYS = os.path.join(P, "signing"); OUT = os.path.join(ROOT, "dist", "BandTurns.apk")
t = lambda *a: os.path.join(T, *a)


def run(*a):
    r = subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode: sys.exit("%s failed:\n%s%s" % (os.path.basename(a[0]), r.stdout, r.stderr))
    if r.stdout.strip(): print(r.stdout.strip())


shutil.rmtree(W, ignore_errors=True)
for d in ("gen", "cls", "dex", "test"): os.makedirs(os.path.join(W, d))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
src = glob.glob(os.path.join(P, "src", "**", "*.java"), recursive=True)
run(JAVA + "javac", "-encoding", "UTF-8", "-d", os.path.join(W, "test"), *[s for s in src if s.endswith("TurnLogic.java")], *glob.glob(os.path.join(P, "test", "**", "*.java"), recursive=True))
run(JAVA + "java", "-cp", os.path.join(W, "test"), "lab.fit3.turns.TurnTest")
run(t("aapt2.exe"), "compile", "--dir", os.path.join(P, "res"), "-o", os.path.join(W, "res.zip"))
raw = os.path.join(W, "raw.apk")
run(t("aapt2.exe"), "link", "-I", t("android.jar"), "--manifest", os.path.join(P, "AndroidManifest.xml"), "--java", os.path.join(W, "gen"), "-o", raw, os.path.join(W, "res.zip"))
run(JAVA + "javac", "-encoding", "UTF-8", "-nowarn", "-Xlint:-options", "--release", "8", "-cp", t("android.jar"), "-d", os.path.join(W, "cls"), *src, *glob.glob(os.path.join(W, "gen", "**", "*.java"), recursive=True))
run(JAVA + "java", "-cp", t("r8.jar"), "com.android.tools.r8.D8", "--release", "--min-api", "26", "--lib", t("android.jar"), "--lib", os.path.dirname(os.path.dirname(JAVA)), "--output", os.path.join(W, "dex"), *glob.glob(os.path.join(W, "cls", "**", "*.class"), recursive=True))
with zipfile.ZipFile(raw, "a", zipfile.ZIP_DEFLATED) as z: z.write(os.path.join(W, "dex", "classes.dex"), "classes.dex")
ks, pw = os.path.join(KEYS, "app.p12"), os.path.join(KEYS, "password.txt")
if not os.path.exists(ks):                                  # kept, so later versions install over this one
    os.makedirs(KEYS, exist_ok=True)
    with open(pw, "w") as f: f.write(secrets.token_urlsafe(24))
    run(JAVA + "keytool", "-genkeypair", "-keystore", ks, "-storetype", "PKCS12", "-storepass:file", pw, "-alias", "app", "-keyalg", "RSA", "-keysize", "3072", "-validity", "10000", "-dname", "CN=Band Turns")
run(JAVA + "java", "-cp", t("apksig.jar"), os.path.join(P, "tools", "Sign.java"), ks, pw, raw, OUT)
with zipfile.ZipFile(OUT) as z, open(OUT, "rb") as f:
    i = z.getinfo("resources.arsc"); f.seek(i.header_offset + 26); n, e = struct.unpack("<HH", f.read(4))
    if i.compress_type or (i.header_offset + 30 + n + e) % 4: sys.exit("resources.arsc must be stored and aligned, Android would refuse this file")
print("made", os.path.relpath(OUT, ROOT), os.path.getsize(OUT), "bytes")
