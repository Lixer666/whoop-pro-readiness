import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

ROOT = "/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer"
SMALI_DIR = os.path.join(ROOT, "apk_build", "smali_src")
MANIFEST_PATH = os.path.join(ROOT, "apk_build", "AndroidManifest.xml")
APK_PATH = os.path.join(ROOT, "WhoopPro_v1.0.apk")
PKG_PREFIX = "Lcom/whoop/fitness/analyzer/"


def check_smali():
    methods = {}  # class_desc -> set(method_sig)
    fields = {}   # class_desc -> set(field_sig)
    files_data = []

    for fname in sorted(os.listdir(SMALI_DIR)):
        if not fname.endswith(".smali"):
            continue
        fpath = os.path.join(SMALI_DIR, fname)
        with open(fpath) as f:
            lines = f.readlines()
        cls_desc = None
        for line in lines:
            s = line.strip()
            if s.startswith(".class "):
                cls_desc = s.split()[-1]
                methods.setdefault(cls_desc, set())
                fields.setdefault(cls_desc, set())
            elif s.startswith(".method ") and cls_desc:
                sig = s.split()[-1]
                methods[cls_desc].add(sig)
            elif s.startswith(".field ") and cls_desc:
                # e.g. .field private static sFoundDbPath:Ljava/lang/String;
                sig = s.split("=")[0].strip().split()[-1]
                fields[cls_desc].add(sig)
        files_data.append((fname, lines))

    errors = []
    invoke_re = re.compile(r"invoke-(?:direct|virtual|static|interface|super)\s+\{[^}]*\},\s+(Lcom/whoop/fitness/analyzer/[^;]+;)->([^\s]+)")
    field_re = re.compile(r"(?:iget|iput|sget|sput)(?:-\w+)?\s+[^,]+,\s+(?:[^,]+,\s+)?(Lcom/whoop/fitness/analyzer/[^;]+;)->([^\s]+)")

    for fname, lines in files_data:
        for idx, line in enumerate(lines, 1):
            m = invoke_re.search(line)
            if m:
                c, sig = m.group(1), m.group(2)
                # Allow inherited Android SDK methods on Activity/Context
                inherited_ok = (c == 'Lcom/whoop/fitness/analyzer/MainActivity;' and sig in ('getPackageName()Ljava/lang/String;', 'startActivity(Landroid/content/Intent;)V'))
                if not inherited_ok and (c not in methods or sig not in methods[c]):
                    errors.append(f"{fname}:{idx} Missing method {c}->{sig}")
            f = field_re.search(line)
            if f:
                c, sig = f.group(1), f.group(2)
                if c not in fields or sig not in fields[c]:
                    errors.append(f"{fname}:{idx} Missing field {c}->{sig}")

    # Check AndroidManifest.xml components
    tree = ET.parse(MANIFEST_PATH)
    root = tree.getroot()
    pkg = root.attrib.get("package", "com.whoop.fitness.analyzer")
    ns = "{http://schemas.android.com/apk/res/android}"
    for tag in ("activity", "receiver"):
        for el in root.findall(f".//{tag}"):
            name = el.attrib.get(f"{ns}name", "")
            if name.startswith("."):
                fqcn = pkg + name
            elif "." not in name:
                fqcn = pkg + "." + name
            else:
                fqcn = name
            desc = "L" + fqcn.replace(".", "/") + ";"
            if desc not in methods:
                errors.append(f"AndroidManifest.xml: {tag} {name} ({desc}) not found in smali_src")

    if errors:
        print("FAILED: Static Smali / Manifest verification errors:")
        for e in errors:
            print("  -", e)
        return False
    print(f"OK: Static Smali verification passed ({len(files_data)} classes, {sum(len(v) for v in methods.values())} methods).")
    return True


def check_adb():
    out = subprocess.check_output(["adb", "devices"], text=True, stderr=subprocess.STDOUT)
    devices = [l for l in out.splitlines()[1:] if l.strip().endswith("device")]
    if not devices:
        print("FAILED: No authorized adb device connected! (Allow USB debugging on phone)")
        return False

    print(f"Found adb device: {devices[0]}. Installing & testing...")
    subprocess.check_call(["adb", "install", "-r", APK_PATH])
    subprocess.check_call(["adb", "logcat", "-c"])
    subprocess.check_call(["adb", "shell", "am", "start", "-n", "com.whoop.fitness.analyzer/.MainActivity"])
    time.sleep(5)
    subprocess.check_call(["adb", "shell", "am", "broadcast", "-a", "com.whoop.fitness.analyzer.REFRESH_WIDGET", "-n", "com.whoop.fitness.analyzer/.WhoopWidgetProvider"])
    time.sleep(2)
    logs = subprocess.check_output(["adb", "logcat", "-d", "-s", "AndroidRuntime:E", "WhoopWidgetProvider:E", "System.err:W"], text=True, errors="ignore")
    for err in ("FATAL EXCEPTION", "NoSuchMethodError", "VerifyError", "WhoopWidgetProvider"):
        if err in logs:
            print(f"FAILED: Found {err} in adb logcat!\n{logs}")
            return False
    print("OK: adb runtime launch & widget broadcast check passed. Clean logcat!")
    return True


if __name__ == "__main__":
    ok1 = check_smali()
    ok2 = check_adb()
    if ok1 and ok2:
        print("PASSED")
        sys.exit(0)
    else:
        print("FAILED")
        sys.exit(1)
