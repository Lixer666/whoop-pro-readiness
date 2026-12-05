import os
import json
from whoop_analytics import generate_whoop_data

def build_dashboard_html(data: dict) -> str:
    data_json = json.dumps(data)

    html_content = f"""<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WHOOP-Style Recovery & Strain | Huawei Band 10</title>
    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- Chart.js CDN -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        body {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            background-color: #0b0e14;
            color: #f1f5f9;
        }}
        .whoop-card {{
            background: linear-gradient(145deg, #131822, #0f131a);
            border: 1px solid rgba(255, 255, 255, 0.06);
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.5), 0 8px 10px -6px rgba(0, 0, 0, 0.5);
            backdrop-filter: blur(8px);
        }}
        .green-glow {{
            box-shadow: 0 0 35px -5px rgba(16, 185, 129, 0.35);
        }}
        .blue-glow {{
            box-shadow: 0 0 35px -5px rgba(59, 130, 246, 0.35);
        }}
        /* Circular Gauge animations */
        .gauge-circle {{
            transition: stroke-dashoffset 1.2s cubic-bezier(0.4, 0, 0.2, 1);
        }}
        /* Tab active style */
        .tab-btn.active {{
            background: rgba(255, 255, 255, 0.08);
            color: #ffffff;
            border-bottom: 2px solid #10b981;
        }}
    </style>
</head>
<body class="min-h-screen pb-16 antialiased selection:bg-emerald-500 selection:text-white">

    <!-- Top Navigation Bar -->
    <header class="border-b border-white/5 sticky top-0 z-50 bg-[#0b0e14]/90 backdrop-blur-md">
        <div class="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
            <div class="flex items-center space-x-3">
                <div class="w-8 h-8 rounded-full bg-gradient-to-tr from-emerald-500 to-teal-300 flex items-center justify-center font-extrabold text-black text-sm tracking-tighter">
                    W
                </div>
                <div>
                    <span class="font-extrabold text-lg tracking-wider uppercase text-white">WHOOP <span class="text-xs px-2 py-0.5 ml-1 rounded bg-white/10 text-emerald-400 font-semibold tracking-normal border border-emerald-500/20">HUAWEI BAND 10</span></span>
                </div>
            </div>

            <!-- Device status -->
            <div class="flex items-center space-x-4 text-xs font-medium text-slate-400">
                <div class="flex items-center space-x-1.5">
                    <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                    <span>Підключено</span>
                </div>
                <div class="flex items-center space-x-1 bg-white/5 px-2.5 py-1 rounded-full border border-white/5 text-slate-300">
                    <svg class="w-3.5 h-3.5 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>
                    <span>{data['battery_level']}%</span>
                </div>
            </div>
        </div>
    </header>

    <!-- Main Container -->
    <main class="max-w-6xl mx-auto px-4 sm:px-6 pt-6">

        <!-- Hero Section: The Whoop Trinity (Recovery, Strain, Sleep Performance) -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-5 mb-8">
            
            <!-- 1. RECOVERY PILLAR -->
            <div class="whoop-card rounded-2xl p-6 relative overflow-hidden green-glow">
                <div class="flex items-center justify-between mb-4">
                    <div class="flex items-center space-x-2">
                        <span class="text-xs font-bold uppercase tracking-wider text-emerald-400">ВІДНОВЛЕННЯ</span>
                    </div>
                    <span class="text-xs text-slate-400 font-medium">Сьогодні</span>
                </div>

                <div class="flex items-center justify-center my-2">
                    <div class="relative w-40 h-40">
                        <svg class="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                            <circle cx="50" cy="50" r="42" stroke="rgba(255,255,255,0.06)" stroke-width="9" fill="transparent"/>
                            <circle class="gauge-circle" cx="50" cy="50" r="42" stroke="#10b981" stroke-width="9" 
                                    stroke-dasharray="264" stroke-dashoffset="{round(264 * (1 - data['recovery']['score']/100))}" 
                                    stroke-linecap="round" fill="transparent"/>
                        </svg>
                        <div class="absolute inset-0 flex flex-col items-center justify-center">
                            <span class="text-4xl font-extrabold text-white tracking-tight">{data['recovery']['score']}<span class="text-2xl text-emerald-400 font-bold">%</span></span>
                            <span class="text-[11px] font-semibold text-emerald-400 uppercase tracking-widest mt-0.5">ЗЕЛЕНА ЗОНА</span>
                        </div>
                    </div>
                </div>

                <!-- Recovery Key Biomarkers -->
                <div class="grid grid-cols-2 gap-3 mt-4 pt-4 border-t border-white/5 text-center">
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-[11px] text-slate-400 block mb-0.5 font-medium">HRV (Варіабельність)</span>
                        <div class="text-lg font-bold text-white flex items-center justify-center space-x-1">
                            <span>{data['recovery']['hrv']}</span>
                            <span class="text-xs text-slate-400 font-normal">ms</span>
                            <span class="text-[10px] text-emerald-400 font-semibold ml-1">▲ +7</span>
                        </div>
                    </div>
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-[11px] text-slate-400 block mb-0.5 font-medium">Нічний RHR (Пульс)</span>
                        <div class="text-lg font-bold text-white flex items-center justify-center space-x-1">
                            <span>{data['recovery']['rhr']}</span>
                            <span class="text-xs text-slate-400 font-normal">bpm</span>
                            <span class="text-[10px] text-emerald-400 font-semibold ml-1">▼ -1</span>
                        </div>
                    </div>
                </div>

                <div class="mt-4 p-3 bg-emerald-500/10 rounded-xl border border-emerald-500/20 text-xs text-emerald-300 leading-relaxed font-medium">
                    💡 <strong>ЦНС відновлена:</strong> Ідеальний стан для гіпертрофії та прогресивного навантаження (RIR 1-2).
                </div>
            </div>

            <!-- 2. DAY STRAIN PILLAR -->
            <div class="whoop-card rounded-2xl p-6 relative overflow-hidden blue-glow">
                <div class="flex items-center justify-between mb-4">
                    <span class="text-xs font-bold uppercase tracking-wider text-blue-400">ДЕННЕ НАВАНТАЖЕННЯ (STRAIN)</span>
                    <span class="text-xs text-slate-400 font-medium">Шкала 0-21</span>
                </div>

                <div class="flex items-center justify-center my-2">
                    <div class="relative w-40 h-40">
                        <svg class="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                            <circle cx="50" cy="50" r="42" stroke="rgba(255,255,255,0.06)" stroke-width="9" fill="transparent"/>
                            <circle class="gauge-circle" cx="50" cy="50" r="42" stroke="#3b82f6" stroke-width="9" 
                                    stroke-dasharray="264" stroke-dashoffset="{round(264 * (1 - data['strain']['score']/21))}" 
                                    stroke-linecap="round" fill="transparent"/>
                        </svg>
                        <div class="absolute inset-0 flex flex-col items-center justify-center">
                            <span class="text-4xl font-extrabold text-white tracking-tight">{data['strain']['score']}</span>
                            <span class="text-[11px] font-semibold text-blue-400 uppercase tracking-widest mt-0.5">ПОМІРНО-ВИСОКЕ</span>
                        </div>
                    </div>
                </div>

                <div class="grid grid-cols-2 gap-3 mt-4 pt-4 border-t border-white/5 text-center">
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-[11px] text-slate-400 block mb-0.5 font-medium">Спалено енергії</span>
                        <div class="text-lg font-bold text-white flex items-center justify-center space-x-1">
                            <span>{data['strain']['calories']}</span>
                            <span class="text-xs text-slate-400 font-normal">ккал</span>
                        </div>
                    </div>
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-[11px] text-slate-400 block mb-0.5 font-medium">NEAT (Кроки)</span>
                        <div class="text-lg font-bold text-white flex items-center justify-center space-x-1">
                            <span>{data['strain']['steps']}</span>
                            <span class="text-xs text-emerald-400 font-medium ml-1">✓</span>
                        </div>
                    </div>
                </div>

                <div class="mt-4 p-3 bg-blue-500/10 rounded-xl border border-blue-500/20 text-xs text-blue-300 leading-relaxed font-medium">
                    🎯 <strong>Оптимальний баланс:</strong> Навантаження 11.2 повністю відповідає вашому відновленню 92%.
                </div>
            </div>

            <!-- 3. SLEEP PERFORMANCE PILLAR -->
            <div class="whoop-card rounded-2xl p-6 relative overflow-hidden">
                <div class="flex items-center justify-between mb-4">
                    <span class="text-xs font-bold uppercase tracking-wider text-purple-400">ЕФЕКТИВНІСТЬ СНУ</span>
                    <span class="text-xs text-slate-400 font-medium">{data['sleep']['bed_time']} - {data['sleep']['rise_time']}</span>
                </div>

                <div class="flex items-center justify-center my-2">
                    <div class="relative w-40 h-40">
                        <svg class="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                            <circle cx="50" cy="50" r="42" stroke="rgba(255,255,255,0.06)" stroke-width="9" fill="transparent"/>
                            <circle class="gauge-circle" cx="50" cy="50" r="42" stroke="#8b5cf6" stroke-width="9" 
                                    stroke-dasharray="264" stroke-dashoffset="{round(264 * (1 - data['sleep']['score']/100))}" 
                                    stroke-linecap="round" fill="transparent"/>
                        </svg>
                        <div class="absolute inset-0 flex flex-col items-center justify-center">
                            <span class="text-4xl font-extrabold text-white tracking-tight">{data['sleep']['total_hours_formatted'].split()[0]}<span class="text-xl text-purple-400 font-bold">г {data['sleep']['total_hours_formatted'].split()[2]}х</span></span>
                            <span class="text-[11px] font-semibold text-purple-400 uppercase tracking-widest mt-0.5">SCORE {data['sleep']['score']}%</span>
                        </div>
                    </div>
                </div>

                <div class="grid grid-cols-2 gap-3 mt-4 pt-4 border-t border-white/5 text-center">
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-[11px] text-slate-400 block mb-0.5 font-medium">Глибокий сон (Гормон росту)</span>
                        <div class="text-lg font-bold text-white flex items-center justify-center space-x-1">
                            <span>{data['sleep']['stages']['deep_min']}</span>
                            <span class="text-xs text-slate-400 font-normal">хв</span>
                        </div>
                    </div>
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-[11px] text-slate-400 block mb-0.5 font-medium">Швидкість засинання</span>
                        <div class="text-lg font-bold text-white flex items-center justify-center space-x-1">
                            <span>{data['sleep']['latency_min']}</span>
                            <span class="text-xs text-slate-400 font-normal">хв</span>
                        </div>
                    </div>
                </div>

                <div class="mt-4 p-3 bg-purple-500/10 rounded-xl border border-purple-500/20 text-xs text-purple-300 leading-relaxed font-medium">
                    💤 <strong>Ефективність 99%:</strong> Безперервний сон без мікропробуджень забезпечив максимальну анаболічну регенерацію.
                </div>
            </div>

        </div>

        <!-- Section 2: Detailed Workout Telemetry (Силове тренування) -->
        <div class="whoop-card rounded-2xl p-6 mb-8">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between pb-5 border-b border-white/5 gap-3">
                <div>
                    <div class="flex items-center space-x-2">
                        <span class="px-2 py-0.5 rounded text-[11px] font-bold bg-amber-500/20 text-amber-400 border border-amber-500/30">СИЛОВЕ ТРЕНУВАННЯ</span>
                        <h2 class="text-xl font-bold text-white tracking-wide">Зал: Нарощування м'язів (Гіпертрофія)</h2>
                    </div>
                    <p class="text-xs text-slate-400 mt-1">12 листопада | {data['workout']['start']} – {data['workout']['end']} ({data['workout']['duration_min']} хв) | Band 10 Heart Tracking</p>
                </div>
                <div class="flex items-center space-x-3">
                    <div class="text-right">
                        <span class="text-xs text-slate-400 block">Спалено на тренуванні</span>
                        <span class="text-xl font-extrabold text-amber-400">{data['workout']['calories']} <span class="text-xs font-normal text-slate-400">ккал</span></span>
                    </div>
                </div>
            </div>

            <!-- Workout Metric Pills -->
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-4 my-6">
                <div class="bg-white/[0.02] p-3 rounded-xl border border-white/5">
                    <span class="text-xs text-slate-400 block mb-1">Середній пульс</span>
                    <span class="text-2xl font-bold text-white">{data['workout']['avg_hr']} <span class="text-xs text-slate-400 font-normal">bpm</span></span>
                </div>
                <div class="bg-white/[0.02] p-3 rounded-xl border border-white/5">
                    <span class="text-xs text-slate-400 block mb-1">Піковий пульс (Max)</span>
                    <span class="text-2xl font-bold text-red-400">{data['workout']['max_hr']} <span class="text-xs text-slate-400 font-normal">bpm</span></span>
                </div>
                <div class="bg-white/[0.02] p-3 rounded-xl border border-white/5">
                    <span class="text-xs text-slate-400 block mb-1">Пульс у паузах (Min)</span>
                    <span class="text-2xl font-bold text-emerald-400">{data['workout']['min_hr']} <span class="text-xs text-slate-400 font-normal">bpm</span></span>
                </div>
                <div class="bg-white/[0.02] p-3 rounded-xl border border-white/5">
                    <span class="text-xs text-slate-400 block mb-1">Час відновлення</span>
                    <span class="text-2xl font-bold text-blue-400">~24 <span class="text-xs text-slate-400 font-normal">год</span></span>
                </div>
            </div>

            <!-- Heart Rate Chart with ECG Style -->
            <div class="mt-4">
                <div class="flex items-center justify-between mb-2">
                    <span class="text-xs font-bold uppercase tracking-wider text-slate-300">Крива серцевого ритму під час сетів</span>
                    <span class="text-xs text-slate-400">761 точка замірів (Band 10)</span>
                </div>
                <div class="h-64 w-full">
                    <canvas id="workoutHrChart"></canvas>
                </div>
            </div>

            <!-- HR Zone distribution -->
            <div class="mt-6 pt-5 border-t border-white/5">
                <span class="text-xs font-bold uppercase tracking-wider text-slate-400 block mb-3">Розподіл за пульсовими зонами</span>
                <div class="grid grid-cols-5 gap-2 text-center text-xs">
                    <div class="bg-slate-800/40 p-2 rounded-lg border border-white/5">
                        <span class="text-slate-400 block text-[10px]">Зона 1 (&lt;111)</span>
                        <span class="font-bold text-slate-200 mt-1 block">{data['workout']['zones_min']['z1']} хв</span>
                    </div>
                    <div class="bg-emerald-950/30 p-2 rounded-lg border border-emerald-500/20">
                        <span class="text-emerald-400 block text-[10px]">Зона 2 (111-130)</span>
                        <span class="font-bold text-emerald-300 mt-1 block">{data['workout']['zones_min']['z2']} хв</span>
                    </div>
                    <div class="bg-blue-950/30 p-2 rounded-lg border border-blue-500/20">
                        <span class="text-blue-400 block text-[10px]">Зона 3 (130-148)</span>
                        <span class="font-bold text-blue-300 mt-1 block">{data['workout']['zones_min']['z3']} хв</span>
                    </div>
                    <div class="bg-amber-950/30 p-2 rounded-lg border border-amber-500/20">
                        <span class="text-amber-400 block text-[10px]">Зона 4 (148-167)</span>
                        <span class="font-bold text-amber-300 mt-1 block">{data['workout']['zones_min']['z4']} хв</span>
                    </div>
                    <div class="bg-red-950/30 p-2 rounded-lg border border-red-500/20">
                        <span class="text-red-400 block text-[10px]">Зона 5 (167+)</span>
                        <span class="font-bold text-red-300 mt-1 block">{data['workout']['zones_min']['z5']} хв</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- Section 3: Sleep Architecture & Hypnogram -->
        <div class="whoop-card rounded-2xl p-6 mb-8">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between pb-5 border-b border-white/5 gap-3">
                <div>
                    <span class="text-xs font-bold uppercase tracking-wider text-purple-400">АРХІТЕКТУРА СНУ</span>
                    <h2 class="text-xl font-bold text-white tracking-wide mt-1">Гіпнограма та регенерація тканин</h2>
                </div>
                <div class="flex items-center space-x-4 text-xs">
                    <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-purple-500"></span><span class="text-slate-300">Глибокий ({data['sleep']['stages']['deep_min']} хв)</span></span>
                    <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-blue-500"></span><span class="text-slate-300">REM ({data['sleep']['stages']['rem_min']} хв)</span></span>
                    <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-cyan-500"></span><span class="text-slate-300">Легкий ({data['sleep']['stages']['light_min']} хв)</span></span>
                    <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-red-400"></span><span class="text-slate-300">Пробудження ({data['sleep']['stages']['awake_min']} хв)</span></span>
                </div>
            </div>

            <!-- Hypnogram Canvas -->
            <div class="mt-6">
                <div class="h-56 w-full">
                    <canvas id="hypnogramChart"></canvas>
                </div>
            </div>

            <!-- Sleep Vitals Row -->
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-6 pt-5 border-t border-white/5 text-center">
                <div class="bg-white/[0.02] p-3 rounded-xl border border-white/5">
                    <span class="text-xs text-slate-400 block mb-1">Кисень SpO2</span>
                    <span class="text-xl font-bold text-white">{data['sleep']['spo2']}%</span>
                </div>
                <div class="bg-white/[0.02] p-3 rounded-xl border border-white/5">
                    <span class="text-xs text-slate-400 block mb-1">Частота дихання</span>
                    <span class="text-xl font-bold text-white">{data['sleep']['breath_rate']} <span class="text-xs text-slate-400 font-normal">дих/хв</span></span>
                </div>
                <div class="bg-white/[0.02] p-3 rounded-xl border border-white/5">
                    <span class="text-xs text-slate-400 block mb-1">Середній нічний пульс</span>
                    <span class="text-xl font-bold text-emerald-400">{data['recovery']['rhr']} <span class="text-xs text-slate-400 font-normal">bpm</span></span>
                </div>
                <div class="bg-white/[0.02] p-3 rounded-xl border border-white/5">
                    <span class="text-xs text-slate-400 block mb-1">HRV нічний</span>
                    <span class="text-xl font-bold text-emerald-400">{data['recovery']['hrv']} <span class="text-xs text-slate-400 font-normal">ms</span></span>
                </div>
            </div>
        </div>

        <!-- Section 4: Daily Vitals & Stress Overview -->
        <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
            <div class="whoop-card rounded-2xl p-6">
                <span class="text-xs font-bold uppercase tracking-wider text-slate-400 block mb-1">ДЕННИЙ СТРЕС-ПРОФІЛЬ</span>
                <h3 class="text-lg font-bold text-white mb-4">Навантаження на симпатичну нервову систему</h3>
                <div class="flex items-center space-x-4">
                    <div class="w-20 h-20 rounded-2xl bg-emerald-500/10 border border-emerald-500/20 flex flex-col items-center justify-center">
                        <span class="text-2xl font-black text-emerald-400">{data['strain']['avg_stress']}</span>
                        <span class="text-[10px] text-emerald-300 font-semibold uppercase">СПОКІЙ</span>
                    </div>
                    <div class="flex-1 text-xs text-slate-400 leading-relaxed">
                        Середній показник стресу становить <strong>27.1 з 100</strong>. Тіло не перебуває в хронічному дистресі, що зберігає тестостерон та знижує рівень кортизолу.
                    </div>
                </div>
            </div>

            <div class="whoop-card rounded-2xl p-6">
                <span class="text-xs font-bold uppercase tracking-wider text-slate-400 block mb-1">ЦІЛЬОВИЙ ПЛАН НА СЬОГОДНІ</span>
                <h3 class="text-lg font-bold text-white mb-4">Рекомендація алгоритму гіпертрофії</h3>
                <div class="p-3.5 bg-emerald-500/10 rounded-xl border border-emerald-500/20 text-xs text-emerald-300 leading-relaxed">
                    🚀 <strong>Зелене світло:</strong> Ваше тіло готове до важких базових вправ (присідання, жими, тяги). Рекомендована інтенсивність: <strong>RIR 1-2</strong>. Слідкуйте за нормою білка (1.6-2.0 г/кг) та вживанням води.
                </div>
            </div>
        </div>

    </main>

    <!-- Embedded Real Data Script -->
    <script>
        const whoopData = {data_json};

        // 1. Render Workout Heart Rate Chart
        const ctxWorkout = document.getElementById('workoutHrChart').getContext('2d');
        const workoutTimes = whoopData.workout.chart.map(p => p.time);
        const workoutHrs = whoopData.workout.chart.map(p => p.hr);

        new Chart(ctxWorkout, {{
            type: 'line',
            data: {{
                labels: workoutTimes,
                datasets: [{{
                    label: 'Пульс під час тренування (bpm)',
                    data: workoutHrs,
                    borderColor: '#f59e0b',
                    backgroundColor: 'rgba(245, 158, 11, 0.08)',
                    borderWidth: 2,
                    pointRadius: 0,
                    pointHoverRadius: 4,
                    fill: true,
                    tension: 0.3
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{ display: false }},
                    tooltip: {{
                        backgroundColor: '#1e293b',
                        titleColor: '#f8fafc',
                        bodyColor: '#38bdf8',
                        borderColor: 'rgba(255,255,255,0.1)',
                        borderWidth: 1,
                        callbacks: {{
                            label: (context) => ` Пульс: ${{context.parsed.y}} bpm`
                        }}
                    }}
                }},
                scales: {{
                    x: {{
                        grid: {{ color: 'rgba(255, 255, 255, 0.03)' }},
                        ticks: {{ color: '#64748b', maxTicksLimit: 10, font: {{ size: 10 }} }}
                    }},
                    y: {{
                        min: 75,
                        max: 140,
                        grid: {{ color: 'rgba(255, 255, 255, 0.05)' }},
                        ticks: {{ color: '#64748b', font: {{ size: 10 }} }}
                    }}
                }}
            }}
        }});

        // 2. Render Hypnogram (Sleep Stages)
        const ctxSleep = document.getElementById('hypnogramChart').getContext('2d');
        const sleepLabels = whoopData.sleep.hypnogram.map(p => p.time);
        const sleepLevels = whoopData.sleep.hypnogram.map(p => p.level);

        new Chart(ctxSleep, {{
            type: 'line',
            data: {{
                labels: sleepLabels,
                datasets: [{{
                    label: 'Фаза сну',
                    data: sleepLevels,
                    borderColor: '#8b5cf6',
                    backgroundColor: 'rgba(139, 92, 246, 0.12)',
                    borderWidth: 2,
                    stepped: true,
                    fill: true,
                    pointRadius: 0
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {{
                    legend: {{ display: false }},
                    tooltip: {{
                        backgroundColor: '#1e293b',
                        callbacks: {{
                            label: (context) => {{
                                const level = context.parsed.y;
                                const map = {{ 4: 'Пробудження', 3: 'REM (Швидкий)', 2: 'Легкий сон', 1: 'Глибокий сон' }};
                                return ` Фаза: ${{map[level] || 'Легкий'}}`;
                            }}
                        }}
                    }}
                }},
                scales: {{
                    x: {{
                        grid: {{ color: 'rgba(255, 255, 255, 0.03)' }},
                        ticks: {{ color: '#64748b', maxTicksLimit: 12, font: {{ size: 10 }} }}
                    }},
                    y: {{
                        min: 0.5,
                        max: 4.5,
                        ticks: {{
                            stepSize: 1,
                            color: '#94a3b8',
                            font: {{ size: 11, weight: 'bold' }},
                            callback: function(value) {{
                                const map = {{ 4: 'Пробудження', 3: 'REM', 2: 'Легкий', 1: 'Глибокий' }};
                                return map[value] || '';
                            }}
                        }},
                        grid: {{ color: 'rgba(255, 255, 255, 0.05)' }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
"""
    return html_content

def main():
    db_path = "/home/lixer/.gemini/antigravity/brain/ab17f224-5523-4627-8122-ee4d50c842ac/.user_uploaded/media_1794558382268_db1292d8.db"
    out_dir = "/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer"
    data = generate_whoop_data(db_path)
    html = build_dashboard_html(data)
    
    out_file = os.path.join(out_dir, "whoop_dashboard.html")
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Generated dashboard at: {out_file}")

if __name__ == "__main__":
    main()
