import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import zipfile
import xml.etree.ElementTree as ET

ROOT = "/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer"
SMALI_DIR = os.path.join(ROOT, "apk_build", "smali_src")
MANIFEST_PATH = os.path.join(ROOT, "apk_build", "AndroidManifest.xml")
WIDGET_XML = os.path.join(ROOT, "apk_build", "res", "layout", "widget_whoop_large.xml")
WIDGET_JAVA = os.path.join(ROOT, "java_src", "com", "whoop", "fitness", "analyzer", "WhoopWidgetProvider.java")
CLASSES_DIR = os.path.join(ROOT, "apk_build", "java_classes")
ANDROID_JAR = "/usr/lib/android-sdk/platforms/android-34/android.jar"
APK_PATH = os.path.join(ROOT, "WhoopPro_v1.0.apk")


def check_apk_and_dex():
    if not os.path.exists(APK_PATH):
        print(f"FAILED: APK not found at {APK_PATH}")
        return False

    subprocess.check_call(["apksigner", "verify", APK_PATH])

    with open(MANIFEST_PATH) as f:
        m_txt = f.read()
    if "com.whoop.fitness.analyzer.REFRESH_WIDGET" not in m_txt:
        print("FAILED: REFRESH_WIDGET missing from AndroidManifest.xml")
        return False
    if 'android:versionName="1.3.4"' not in m_txt:
        print("FAILED: versionName=1.3.4 missing from AndroidManifest.xml")
        return False

    with zipfile.ZipFile(APK_PATH, "r") as zf:
        if "classes.dex" not in zf.namelist():
            print("FAILED: classes.dex missing from APK")
            return False
        dex_bytes = zf.read("classes.dex")

    required_classes = [
        b"Lcom/whoop/fitness/analyzer/MainActivity;",
        b"Lcom/whoop/fitness/analyzer/WhoopWidgetProvider;",
        b"Lcom/whoop/fitness/analyzer/InstallResultReceiver;",
        b"Lcom/whoop/fitness/analyzer/MetricsEngine;",
        b"Lcom/whoop/fitness/analyzer/StorageHelper;",
        b"Lcom/whoop/fitness/analyzer/BridgeInterface;",
        b"Lcom/whoop/fitness/analyzer/UpdateInstaller;",
    ]
    missing = [c.decode() for c in required_classes if c not in dex_bytes]
    if missing:
        print(f"FAILED: Classes missing in APK classes.dex: {missing}")
        return False

    print(f"OK [1/3]: APK verified (apksigner OK), Manifest v1.3.4 + REFRESH_WIDGET OK, all 7 classes present in classes.dex ({len(dex_bytes)} bytes).")
    return True


def check_widget_ids():
    with open(WIDGET_XML) as f:
        xml_txt = f.read()
    xml_ids = set(re.findall(r'android:id="@\+id/([^"]+)"', xml_txt))

    with open(WIDGET_JAVA) as f:
        java_txt = f.read()
    used_ids = set(re.findall(r'resId\([^,]+,\s*"([^"]+)",\s*"id"\)', java_txt))
    used_layouts = set(re.findall(r'resId\([^,]+,\s*"([^"]+)",\s*"layout"\)', java_txt))

    missing_ids = used_ids - xml_ids
    if missing_ids:
        print(f"FAILED: Widget IDs in WhoopWidgetProvider.java missing from widget_whoop_large.xml: {missing_ids}")
        return False
    if "widget_whoop_large" not in used_layouts:
        print("FAILED: widget_whoop_large layout not referenced")
        return False

    print(f"OK [2/3]: Widget ID parity passed ({len(used_ids)} IDs matched in widget_whoop_large.xml).")
    return True


def check_jvm_parity():
    sys.path.insert(0, ROOT)
    import research_engine as re_mod

    db_path = "/home/lixer/.gemini/antigravity/brain/ab17f224-5523-4627-8122-ee4d50c842ac/.user_uploaded/media_1796936361371_9475fc32.db"
    _, daily = re_mod.load_and_audit(db_path)
    py_res = re_mod.compute_7_metrics(daily)
    last_py = py_res[-1]

    # Build JSON matching StorageHelper.getBridgeDbJson()
    sleeps_json = []
    for d in daily:
        sleeps_json.append({
            "date": d["date"],
            "sleep_h": round(d["sleep_h"], 2),
            "bed_h": round(d["bed_hour"], 2),
            "score": d["score"],
            "deep": d["deep_min"],
            "rem": d["rem_min"],
            "rhr": d["rhr"] or 0,
            "hrv": d["hrv"] or 0,
            "spo2": d["spo2_avg"] or 98,
            "hr_dip": round(d["hr_dip_pct"], 1) if d["hr_dip_pct"] is not None else 13.0,
            "steps": d["steps"],
            "day_stress": round(d["day_stress"], 1) if d["day_stress"] is not None else 30.0,
        })
    workouts_json = []
    for d in daily:
        if d["workout"]:
            w = d["workout"]
            workouts_json.append({
                "date": d["date"],
                "cal": w["cal"],
                "min": round(w["min"], 1),
                "avg_hr": round(w["avg_hr"], 1),
                "sawtooth": round(w["sawtooth"], 1),
                "drift": round(w["drift"], 1),
                "stress_pre": round(d["stress_pre"], 1) if d["stress_pre"] is not None else -1.0,
            })

    payload = json.dumps({
        "file_last_modified": int((time.time() - 120) * 1000),
        "sleeps_30d": sleeps_json,
        "workouts_30d": workouts_json,
    })

    with tempfile.TemporaryDirectory() as tmpd:
        runner_java = os.path.join(tmpd, "ParityRunner.java")
        with open(runner_java, "w") as f:
            f.write("""
import com.whoop.fitness.analyzer.MetricsEngine;
import java.nio.file.*;
public class ParityRunner {
    public static void main(String[] args) throws Exception {
        String raw = new String(Files.readAllBytes(Paths.get(args[0])), "UTF-8");
        String res = MetricsEngine.computeSnapshot(raw);
        if (res.isEmpty()) { System.err.println("SLEEPS=" + new org.json.JSONObject(raw).optJSONArray("sleeps_30d").length()); }
        System.out.println(res);
    }
}
""")
        payload_path = os.path.join(tmpd, "payload.json")
        with open(payload_path, "w") as f:
            f.write(payload)
        os.makedirs(os.path.join(tmpd, "org", "json"), exist_ok=True)
        with open(os.path.join(tmpd, "org", "json", "JSONArray.java"), "w") as jf:
            jf.write(r"""package org.json;
import java.util.*;
public class JSONArray {
    public final List<Object> list = new ArrayList<>();
    public JSONArray() {}
    public JSONArray(String s) { this(JSONObject.parseVal(s, new int[]{0})); }
    @SuppressWarnings("unchecked")
    public JSONArray(Object o) { if (o instanceof JSONArray) list.addAll(((JSONArray)o).list); }
    public int length() { return list.size(); }
    public JSONObject getJSONObject(int i) { return (JSONObject) list.get(i); }
}""")
        with open(os.path.join(tmpd, "org", "json", "JSONObject.java"), "w") as jf:
            jf.write(r"""package org.json;
import java.util.*;
public class JSONObject {
    public final Map<String, Object> map = new LinkedHashMap<>();
    public JSONObject() {}
    public JSONObject(String s) { this(parseVal(s, new int[]{0})); }
    @SuppressWarnings("unchecked")
    public JSONObject(Object o) { if (o instanceof JSONObject) map.putAll(((JSONObject)o).map); }
    public boolean has(String k) { return map.containsKey(k); }
    public JSONObject put(String k, Object v) { map.put(k, v); return this; }
    public JSONObject put(String k, int v) { map.put(k, v); return this; }
    public JSONObject put(String k, long v) { map.put(k, v); return this; }
    public String optString(String k, String d) { Object v = map.get(k); return v == null ? d : String.valueOf(v); }
    public int optInt(String k, int d) { Object v = map.get(k); return v instanceof Number ? ((Number)v).intValue() : d; }
    public long optLong(String k, long d) { Object v = map.get(k); return v instanceof Number ? ((Number)v).longValue() : d; }
    public double optDouble(String k) { return optDouble(k, Double.NaN); }
    public double optDouble(String k, double d) { Object v = map.get(k); return v instanceof Number ? ((Number)v).doubleValue() : d; }
    public JSONArray optJSONArray(String k) { Object v = map.get(k); return v instanceof JSONArray ? (JSONArray)v : null; }
    public String toString() {
        StringBuilder sb = new StringBuilder("{");
        int i = 0;
        for (Map.Entry<String, Object> e : map.entrySet()) {
            if (i++ > 0) sb.append(",");
            sb.append('"').append(e.getKey()).append('"').append(":");
            Object v = e.getValue();
            if (v instanceof String) sb.append('"').append(((String)v).replace("\"", "'")).append('"');
            else sb.append(v);
        }
        return sb.append("}").toString();
    }
    static void skipWs(String s, int[] p) { while (p[0] < s.length() && Character.isWhitespace(s.charAt(p[0]))) p[0]++; }
    static String parseStr(String s, int[] p) {
        p[0]++; StringBuilder sb = new StringBuilder();
        while (p[0] < s.length()) {
            char c = s.charAt(p[0]++);
            if (c == '"') break;
            if (c == 92 && p[0] < s.length()) c = s.charAt(p[0]++);
            sb.append(c);
        }
        return sb.toString();
    }
    public static Object parseVal(String s, int[] p) {
        skipWs(s, p); char c = s.charAt(p[0]);
        if (c == '{') {
            p[0]++; JSONObject obj = new JSONObject(); skipWs(s, p);
            if (s.charAt(p[0]) == '}') { p[0]++; return obj; }
            while (true) {
                skipWs(s, p); String k = parseStr(s, p); skipWs(s, p); p[0]++;
                obj.map.put(k, parseVal(s, p)); skipWs(s, p);
                if (s.charAt(p[0]) == ',') { p[0]++; continue; }
                p[0]++; break;
            }
            return obj;
        }
        if (c == '[') {
            p[0]++; JSONArray arr = new JSONArray(); skipWs(s, p);
            if (s.charAt(p[0]) == ']') { p[0]++; return arr; }
            while (true) {
                arr.list.add(parseVal(s, p)); skipWs(s, p);
                if (s.charAt(p[0]) == ',') { p[0]++; continue; }
                p[0]++; break;
            }
            return arr;
        }
        if (c == '"') return parseStr(s, p);
        int st = p[0];
        while (p[0] < s.length() && ",}]".indexOf(s.charAt(p[0])) == -1 && !Character.isWhitespace(s.charAt(p[0]))) p[0]++;
        String tok = s.substring(st, p[0]);
        if (tok.equals("null")) return null;
        if (tok.isEmpty()) throw new RuntimeException("Empty token at " + p[0]);
        if (tok.equals("true")) return Boolean.TRUE;
        if (tok.equals("false")) return Boolean.FALSE;
        return tok.contains(".") ? (Object) Double.valueOf(tok) : (Object) Long.valueOf(tok);
    }
}""")
        subprocess.check_call(["javac", "-cp", CLASSES_DIR, "-d", tmpd,
            os.path.join(tmpd, "org", "json", "JSONArray.java"),
            os.path.join(tmpd, "org", "json", "JSONObject.java"),
            runner_java])
        out = subprocess.check_output(["java", "-cp", f"{tmpd}:{CLASSES_DIR}", "ParityRunner", payload_path], text=True).strip()

    java_snap = json.loads(out)
    j_readiness = int(java_snap["readiness_str"].replace("%", ""))
    j_sleep = int(re.search(r"(\d+)%", java_snap["sleep_str"]).group(1))
    j_rec = int(re.search(r"(\d+)%", java_snap["rec_str"]).group(1))
    j_health = int(re.search(r"(\d+)%", java_snap["health_str"]).group(1))
    j_risk = int(re.search(r"(\d+)%", java_snap["risk_str"]).group(1))
    j_anab = int(java_snap["anab_pct"])

    diffs = {
        "Readiness": abs(j_readiness - last_py["comp"]),
        "Sleep": abs(j_sleep - last_py["m1_sleep"]),
        "Recovery": abs(j_rec - last_py["m4_rec"]),
        "Health": abs(j_health - last_py["m5_health"]),
        "Risk": abs(j_risk - last_py["m6_anom_risk"]),
        "Anabolic": abs(j_anab - last_py["m7_anab"]),
    }
    bad = {k: v for k, v in diffs.items() if v > 1.0}
    if bad:
        print(f"FAILED: JVM vs Python parity mismatch (>1.0): {bad}")
        return False

    print(f"OK [3/3]: JVM MetricsEngine parity passed (max diff <= 1.0): Readiness={j_readiness}% (py {last_py['comp']}), Sleep={j_sleep}%, Rec={j_rec}%, Health={j_health}%, Risk={j_risk}%, Anab={j_anab}%.")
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
    logs = subprocess.check_output(["adb", "logcat", "-d", "-s", "AndroidRuntime:E", "WhoopWidget:I", "WhoopWidget:E", "System.err:W"], text=True, errors="ignore")
    if "refresh_ok" not in logs:
        print(f"FAILED: WhoopWidget did not log refresh_ok!\n{logs}")
        return False
    for err in ("FATAL EXCEPTION", "NoSuchMethodError", "VerifyError"):
        if err in logs:
            print(f"FAILED: Found {err} in adb logcat!\n{logs}")
            return False
    print("OK: adb runtime launch & widget broadcast check passed. Clean logcat!")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-adb", action="store_true", help="Run local APK/DEX, Widget ID, and JVM parity checks without adb")
    args = parser.parse_args()

    ok = check_apk_and_dex() and check_widget_ids() and check_jvm_parity()
    if not args.no_adb:
        ok = ok and check_adb()

    if ok:
        print("PASSED")
        sys.exit(0)
    else:
        print("FAILED")
        sys.exit(1)
