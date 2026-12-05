import os
import shutil
import subprocess

SRC_DIR = "/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer"
BUILD_DIR = os.path.join(SRC_DIR, "apk_build")
ASSETS_DIR = os.path.join(BUILD_DIR, "assets")

os.makedirs(ASSETS_DIR, exist_ok=True)

# Copy pure_charts.js to assets
# pure_charts.js already exists in ASSETS_DIR

# Read index.html
with open(os.path.join(SRC_DIR, "index.html"), "r") as f:
    html = f.read()

# Replace battery 53% with dynamic 44%
html = html.replace('>53%<', '>44%<')
html = html.replace('id="batteryLevel">53%<', 'id="batteryLevel">44%<')

# Ensure script imports pure_charts.js
html = html.replace(
    '<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>',
    '<script src="pure_charts.js"></script>'
)
html = html.replace(
    '<script src="Chart.min.js"></script>',
    '<script src="pure_charts.js"></script>'
)

# Add fallback styling for Tailwind utility classes offline in WebView
tailwind_offline_css = """
<style>
/* Essential fallback CSS for WebView */
.grid { display: grid; }
.grid-cols-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.flex { display: flex; }
.flex-col { flex-direction: column; }
.items-center { align-items: center; }
.justify-between { justify-content: space-between; }
.justify-center { justify-content: center; }
.space-x-1 > * + * { margin-left: 0.25rem; }
.space-x-2 > * + * { margin-left: 0.5rem; }
.space-y-2 > * + * { margin-top: 0.5rem; }
.space-y-4 > * + * { margin-top: 1rem; }
.gap-3 { gap: 0.75rem; }
.p-4 { padding: 1rem; }
.px-4 { padding-left: 1rem; padding-right: 1rem; }
.py-4 { padding-top: 1rem; padding-bottom: 1rem; }
.rounded-2xl { border-radius: 1rem; }
.rounded-3xl { border-radius: 1.5rem; }
.text-white { color: #ffffff; }
.text-emerald-400 { color: #34d399; }
.text-slate-400 { color: #94a3b8; }
.text-slate-300 { color: #cbd5e1; }
.text-xs { font-size: 0.75rem; line-height: 1rem; }
.text-sm { font-size: 0.875rem; line-height: 1.25rem; }
.text-3xl { font-size: 1.875rem; line-height: 2.25rem; }
.font-black { font-weight: 900; }
.font-bold { font-weight: 700; }
.font-extrabold { font-weight: 800; }
.w-full { width: 100%; }
.h-48 { height: 12rem; }
.h-56 { height: 14rem; }
.h-64 { height: 16rem; }
canvas { display: block; max-width: 100%; }
</style>
"""

html = html.replace('</head>', tailwind_offline_css + '\n</head>')

# Save to assets/index.html
with open(os.path.join(ASSETS_DIR, "index.html"), "w") as f:
    f.write(html)

# Also update index.html in main dir
with open(os.path.join(SRC_DIR, "index.html"), "w") as f:
    f.write(html)

print("Assets prepared.")

# Compile Java -> classes.dex via javac + d8
JAVA_SRC = os.path.join(SRC_DIR, "java_src")
CLASSES_DIR = os.path.join(BUILD_DIR, "java_classes")
if os.path.exists(CLASSES_DIR):
    shutil.rmtree(CLASSES_DIR)
os.makedirs(CLASSES_DIR, exist_ok=True)
java_files = []
for root_d, _, files in os.walk(JAVA_SRC):
    for fn in files:
        if fn.endswith(".java"):
            java_files.append(os.path.join(root_d, fn))
subprocess.check_call([
    "javac", "-source", "1.8", "-target", "1.8",
    "-bootclasspath", "/usr/lib/android-sdk/platforms/android-34/android.jar",
    "-d", CLASSES_DIR
] + java_files)
class_files = []
for root_d, _, files in os.walk(CLASSES_DIR):
    for fn in files:
        if fn.endswith(".class"):
            class_files.append(os.path.join(root_d, fn))
subprocess.check_call([
    "d8", "--min-api", "26",
    "--lib", "/usr/lib/android-sdk/platforms/android-34/android.jar",
    "--output", BUILD_DIR
] + class_files)
print("Compiled classes.dex from Java!")


# Rebuild APK
unaligned_apk = os.path.join(BUILD_DIR, "app-unaligned.apk")
if os.path.exists(unaligned_apk):
    os.remove(unaligned_apk)

cmd_aapt = [
    "aapt", "package", "-f",
    "-M", os.path.join(BUILD_DIR, "AndroidManifest.xml"),
    "-A", ASSETS_DIR,
    "-S", os.path.join(BUILD_DIR, "res"),
    "-I", "/usr/share/android-framework-res/framework-res.apk",
    "-F", unaligned_apk
]
subprocess.check_call(cmd_aapt)

subprocess.check_call(["aapt", "add", unaligned_apk, "classes.dex"], cwd=BUILD_DIR)

aligned_apk = os.path.join(BUILD_DIR, "app-aligned.apk")
if os.path.exists(aligned_apk):
    os.remove(aligned_apk)

subprocess.check_call(["zipalign", "-v", "-p", "4", unaligned_apk, aligned_apk])

keystore_path = os.path.join(BUILD_DIR, "release.keystore")
final_apk = os.path.join(SRC_DIR, "WhoopPro_v1.0.apk")
if os.path.exists(final_apk):
    os.remove(final_apk)

subprocess.check_call([
    "apksigner", "sign",
    "--ks", keystore_path,
    "--ks-pass", "pass:whoop12345",
    "--key-pass", "pass:whoop12345",
    "--out", final_apk,
    aligned_apk
])

subprocess.check_call(["apksigner", "verify", final_apk])
print(f"NEW APK READY: {final_apk} ({os.path.getsize(final_apk)} bytes)")
