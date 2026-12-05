import os
import json
import shutil
import subprocess

SRC_DIR = "/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer"
BUILD_DIR = os.path.join(SRC_DIR, "apk_build")
ASSETS_DIR = os.path.join(BUILD_DIR, "assets")

os.makedirs(ASSETS_DIR, exist_ok=True)

# Copy Chart.min.js
shutil.copyfile(os.path.join(SRC_DIR, "app_assets/Chart.min.js"), os.path.join(ASSETS_DIR, "Chart.min.js"))

# Read index.html and embed Chart.min.js locally
with open(os.path.join(SRC_DIR, "index.html"), "r") as f:
    html_content = f.read()

# Replace CDN Chart.js with local Chart.min.js
html_content = html_content.replace(
    '<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>',
    '<script src="Chart.min.js"></script>'
)

with open(os.path.join(ASSETS_DIR, "index.html"), "w") as f:
    f.write(html_content)

print(f"Copied index.html ({len(html_content)} bytes) and Chart.min.js to assets/")

# Step 1: Package with aapt
unaligned_apk = os.path.join(BUILD_DIR, "app-unaligned.apk")
if os.path.exists(unaligned_apk):
    os.remove(unaligned_apk)

cmd_aapt = [
    "aapt", "package", "-f",
    "-M", os.path.join(BUILD_DIR, "AndroidManifest.xml"),
    "-A", ASSETS_DIR,
    "-I", "/usr/share/android-framework-res/framework-res.apk",
    "-F", unaligned_apk
]
subprocess.check_call(cmd_aapt)
print("aapt package created successfully.")

# Step 2: Add classes.dex
subprocess.check_call(["aapt", "add", unaligned_apk, "classes.dex"], cwd=BUILD_DIR)
print("classes.dex added.")

# Step 3: Zipalign
aligned_apk = os.path.join(BUILD_DIR, "app-aligned.apk")
if os.path.exists(aligned_apk):
    os.remove(aligned_apk)

subprocess.check_call(["zipalign", "-v", "-p", "4", unaligned_apk, aligned_apk])
print("zipalign completed.")

# Step 4: Sign APK
keystore_path = os.path.join(BUILD_DIR, "release.keystore")
if not os.path.exists(keystore_path):
    subprocess.check_call([
        "keytool", "-genkey", "-v",
        "-keystore", keystore_path,
        "-alias", "whoop_key",
        "-keyalg", "RSA",
        "-keysize", "2048",
        "-validity", "10000",
        "-storepass", "whoop12345",
        "-keypass", "whoop12345",
        "-dname", "CN=WhoopPro, OU=Health, O=Athletics, L=Kyiv, ST=Kyiv, C=UA"
    ])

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

# Step 5: Verify
subprocess.check_call(["apksigner", "verify", final_apk])
apk_size_mb = os.path.getsize(final_apk) / (1024 * 1024)
print(f"SUCCESS! Signed APK built at: {final_apk} ({apk_size_mb:.2f} MB)")
