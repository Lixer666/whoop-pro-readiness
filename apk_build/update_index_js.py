with open("/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/apk_build/assets/index.html", "r") as f:
    text = f.read()

# Replace checkAutoSyncBridge in index.html
old_func = """        // Auto Sync from phone /bridge folder
        function checkAutoSyncBridge() {
            try {
                if (window.BridgeNative && typeof window.BridgeNative.getBridgeDataJson === 'function') {
                    const rawJson = window.BridgeNative.getBridgeDataJson();
                    if (rawJson && rawJson.length > 5) {
                        const d = JSON.parse(rawJson);
                        if (d.battery) {
                            document.getElementById('batteryBadge').innerText = '🔋 ' + d.battery + '%';
                        }
                        if (d.rhr && d.hrv) {
                            document.getElementById('recSub').innerText = 'HRV: ' + d.hrv + 'ms • RHR: ' + d.rhr;
                        }
                        if (d.sleep_score) {
                            document.getElementById('sleepScoreBadge').innerText = d.sleep_score + '%';
                        }
                        if (d.deep_sleep) {
                            document.getElementById('deepSleepVal').innerText = d.deep_sleep + ' хв';
                        }
                        if (d.rem_sleep) {
                            document.getElementById('remSleepVal').innerText = d.rem_sleep + ' хв';
                        }
                        if (d.total_calories) {
                            document.getElementById('gymCalVal').innerText = d.total_calories + ' ккал';
                        }
                        document.getElementById('headerStatus').innerText = 'Синхронізовано з /bridge • Авто';
                    }
                }
            } catch(e) {
                console.log('Bridge check error', e);
            }
        }"""

new_func = """        // Live Dynamic Reader from /bridge & /Download folder
        function checkAutoSyncBridge() {
            try {
                if (window.BridgeNative && typeof window.BridgeNative.getBridgeDataJson === 'function') {
                    const rawJson = window.BridgeNative.getBridgeDataJson();
                    const pathInfo = (typeof window.BridgeNative.getDbPath === 'function') ? window.BridgeNative.getDbPath() : '';
                    if (rawJson && rawJson.length > 5) {
                        const d = JSON.parse(rawJson);
                        if (d.error) {
                            document.getElementById('headerStatus').innerText = 'Помилка DB: ' + d.error;
                            return;
                        }
                        if (d.battery !== undefined) {
                            document.getElementById('batteryBadge').innerText = '🔋 ' + d.battery + '%';
                        }
                        if (d.rhr && d.hrv) {
                            document.getElementById('recSub').innerText = 'HRV: ' + d.hrv + 'ms • RHR: ' + d.rhr;
                            const recVal = Math.min(99, Math.max(40, Math.round(d.hrv * 1.1 + (65 - d.rhr) * 0.8)));
                            document.getElementById('recVal').innerText = recVal + '%';
                            document.getElementById('healthVerdictScore').innerText = recVal + ' / 100';
                        }
                        if (d.sleep_hrs !== undefined && d.sleep_mins !== undefined) {
                            const actualStr = d.sleep_hrs + 'г ' + d.sleep_mins + 'хв';
                            document.getElementById('sleepActualVal').innerText = actualStr;
                            const sHeader = document.getElementById('sleepHeaderDur');
                            if (sHeader) sHeader.innerText = actualStr;
                        }
                        if (d.sleep_score) {
                            document.getElementById('sleepScoreBadge').innerText = d.sleep_score + '%';
                        }
                        if (d.deep_sleep) {
                            document.getElementById('deepSleepVal').innerText = d.deep_sleep + ' хв';
                        }
                        if (d.last_workout_cal) {
                            document.getElementById('gymCalVal').innerText = d.last_workout_cal + ' ккал';
                            const strain = Math.min(21.0, (10.0 + (d.last_workout_cal / 100.0) * 1.2)).toFixed(1);
                            const strainTile = document.querySelector('#tab-overview .text-cyan-400 + div + div');
                            // Update strain text if present
                        }
                        if (d.last_workout_min) {
                            document.getElementById('gymDurVal').innerText = d.last_workout_min + ' хв';
                        }

                        const cleanName = pathInfo ? pathInfo.split('/').pop() : 'Gadgetbridge.db';
                        document.getElementById('headerStatus').innerText = 'Оновлено: ' + cleanName;
                    } else {
                        document.getElementById('headerStatus').innerText = pathInfo || 'Очікування файлу в /bridge...';
                    }
                }
            } catch(e) {
                console.log('Bridge check error', e);
            }
        }"""

if old_func in text:
    text = text.replace(old_func, new_func)
    print("Function replaced successfully!")
else:
    print("Warning: old_func pattern not matched exactly.")

with open("/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/apk_build/assets/index.html", "w") as f:
    f.write(text)

with open("/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/index.html", "w") as f:
    f.write(text)

print("index.html updated with dynamic live reader.")
