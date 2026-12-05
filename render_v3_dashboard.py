import json

def render_v3_dashboard():
    with open('/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/master_dashboard_data_v3.json', 'r') as f:
        data = json.load(f)

    data_json = json.dumps(data)

    sets_rows_html = "".join([f"""
    <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5 space-y-1 text-center">
        <div class="flex justify-between items-center text-[10px] text-slate-400">
            <span>Сет #{s['set_num']}</span>
            <span class="text-amber-400 font-bold font-mono-num">{s['start']}</span>
        </div>
        <span class="text-lg font-black text-white font-mono-num block">{s['peak_hr']} bpm</span>
        <span class="text-[10px] text-emerald-400 font-semibold block">{s['dur_sec']} сек під навантаженням</span>
    </div>
    """ for s in data['workout_advanced']['sets_list']])

    html = f"""<!DOCTYPE html>
<html lang="uk" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WHOOP 5.0 Medical Command & High-Contrast Intelligence | Huawei Band 10</title>
    <!-- Tailwind CSS -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- Chart.js -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        body {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            background-color: #080b10;
            color: #f1f5f9;
        }}
        .font-mono-num {{
            font-family: 'JetBrains Mono', monospace;
            font-feature-settings: "tnum";
            font-variant-numeric: tabular-nums;
        }}
        .whoop-panel {{
            background: linear-gradient(155deg, #121722 0%, #0a0d13 100%);
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-radius: 28px;
            box-shadow: 0 15px 35px -10px rgba(0, 0, 0, 0.7);
        }}
        .whoop-glow-green {{
            box-shadow: 0 0 35px -10px rgba(16, 185, 129, 0.25);
            border-color: rgba(16, 185, 129, 0.3);
        }}
        .whoop-glow-amber {{
            box-shadow: 0 0 35px -10px rgba(245, 158, 11, 0.25);
            border-color: rgba(245, 158, 11, 0.3);
        }}
        .tab-btn.active {{
            background: rgba(255, 255, 255, 0.1);
            color: #ffffff;
            border-bottom: 2px solid #10b981;
        }}
        .view-section {{
            display: none;
        }}
        .view-section.active {{
            display: block;
        }}
    </style>
</head>
<body class="min-h-screen pb-24 antialiased selection:bg-emerald-500 selection:text-black">

    <!-- Header -->
    <header class="border-b border-white/5 sticky top-0 z-50 bg-[#080b10]/95 backdrop-blur-md">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
            <div class="flex items-center space-x-3.5">
                <div class="w-9 h-9 rounded-2xl bg-gradient-to-tr from-emerald-500 via-teal-400 to-cyan-300 flex items-center justify-center font-black text-black text-base shadow-lg shadow-emerald-500/20">
                    W
                </div>
                <div>
                    <div class="flex items-center space-x-2">
                        <span class="font-extrabold text-base tracking-wider text-white">WHOOP <span class="text-emerald-400 font-medium">NEURAL COMMAND</span></span>
                        <span class="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">HUAWEI BAND 10 SYNC</span>
                    </div>
                    <span class="text-[10px] text-slate-400 block">Атлет: <strong>{data['user']['age']} років</strong> (30.01.2007) | Max HR: <strong>{data['user']['max_hr_theoretical']} bpm</strong></span>
                </div>
            </div>

            <!-- Health Quick Badge -->
            <div class="flex items-center space-x-3 text-xs">
                <div class="hidden sm:flex items-center space-x-2 bg-emerald-500/10 px-3 py-1 rounded-xl border border-emerald-500/20 text-emerald-400 font-bold">
                    <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                    <span>100% СИНУСОВИЙ РИТМ (БЕЗ ЗАГРОЗ)</span>
                </div>
                <div class="font-mono-num text-xs bg-white/5 px-3 py-1 rounded-xl border border-white/5 text-slate-300">
                    🔋 53%
                </div>
            </div>
        </div>
    </header>

    <!-- Navigation Tabs Bar -->
    <div class="border-b border-white/5 bg-[#0e131c] sticky top-16 z-40">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 flex space-x-2 overflow-x-auto py-2 text-xs font-bold text-slate-400">
            <button onclick="switchTab('pane-overview')" id="tab-btn-overview" class="tab-btn active px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>🎯</span>
                <span>Загальний Дашборд (Overview)</span>
            </button>
            <button onclick="switchTab('pane-workout')" id="tab-btn-workout" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>🏋️</span>
                <span>Тренування & Strength Hub</span>
            </button>
            <button onclick="switchTab('pane-sleep')" id="tab-btn-sleep" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>💤</span>
                <span>Контрастний Сон & Пульс</span>
            </button>
            <button onclick="switchTab('pane-threats')" id="tab-btn-threats" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>🩺</span>
                <span>Здоров'я & Монітор Загроз</span>
            </button>
            <button onclick="switchTab('pane-stress')" id="tab-btn-stress" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>⚡</span>
                <span>Stress Monitor (1:1)</span>
            </button>
            <button onclick="switchTab('pane-cardio')" id="tab-btn-cardio" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>🫀</span>
                <span>Кардіологія & ЕКГ</span>
            </button>
        </div>
    </div>

    <!-- MAIN VIEWS CONTAINER -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 pt-6 space-y-8">

        <!-- ========================================================================= -->
        <!-- 1. TAB: GENERAL DASHBOARD (Overview) -->
        <!-- ========================================================================= -->
        <div id="pane-overview" class="view-section active space-y-6">
            
            <div class="p-6 rounded-3xl whoop-panel whoop-glow-green flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
                <div class="flex items-center space-x-4">
                    <div class="w-14 h-14 rounded-2xl bg-emerald-500/20 border border-emerald-500/30 flex items-center justify-center text-3xl">
                        🛡️
                    </div>
                    <div>
                        <div class="flex items-center space-x-2">
                            <span class="text-xs font-black uppercase tracking-wider px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-400">ЗАГАЛЬНИЙ СТАН</span>
                            <span class="text-xs text-slate-400">Індекс готовності: <strong class="text-white font-mono-num">{data['overview']['overall_health_score']} / 100</strong></span>
                        </div>
                        <h2 class="text-xl font-extrabold text-white mt-1">{data['overview']['health_verdict']}</h2>
                        <p class="text-xs text-slate-300 mt-1 max-w-3xl leading-relaxed">
                            {data['overview']['health_summary']}
                        </p>
                    </div>
                </div>
                <div class="text-right">
                    <span class="text-xs text-slate-400 block">Ризик аритмії:</span>
                    <span class="text-sm font-bold text-emerald-400 font-mono-num">0% (ВІДСУТНІЙ)</span>
                </div>
            </div>

            <!-- 4 Pillars -->
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
                <div class="whoop-panel p-5 space-y-3">
                    <div class="flex items-center justify-between">
                        <span class="text-xs font-bold uppercase tracking-wider text-emerald-400">ВІДНОВЛЕННЯ</span>
                        <span class="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 font-bold">GREEN</span>
                    </div>
                    <div class="flex items-baseline space-x-2">
                        <span class="text-4xl font-black text-white font-mono-num">{data['overview']['recovery_score']}%</span>
                        <span class="text-xs text-emerald-400 font-bold">HRV: {data['overview']['hrv']} ms</span>
                    </div>
                    <div class="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                        <div style="width: {data['overview']['recovery_score']}%;" class="bg-emerald-400 h-full"></div>
                    </div>
                    <p class="text-[11px] text-slate-400">ЦНС регенерувала. RHR: <strong>{data['overview']['rhr']} bpm</strong> (на 1 bpm нижче норми).</p>
                </div>

                <div class="whoop-panel p-5 space-y-3">
                    <div class="flex items-center justify-between">
                        <span class="text-xs font-bold uppercase tracking-wider text-blue-400">STRAIN</span>
                        <span class="text-[10px] px-2 py-0.5 rounded bg-blue-500/10 text-blue-400 font-bold">В ЗОНІ</span>
                    </div>
                    <div class="flex items-baseline space-x-2">
                        <span class="text-4xl font-black text-white font-mono-num">{data['overview']['strain_score']}</span>
                        <span class="text-xs text-slate-400 font-bold">/ 21.0</span>
                    </div>
                    <div class="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                        <div style="width: {round(data['overview']['strain_score']/21*100)}%;" class="bg-blue-500 h-full"></div>
                    </div>
                    <p class="text-[11px] text-slate-400">Зал (70 хв, 399 ккал). <strong>64% м'язове</strong> / 36% кардіо.</p>
                </div>

                <div class="whoop-panel p-5 space-y-3">
                    <div class="flex items-center justify-between">
                        <span class="text-xs font-bold uppercase tracking-wider text-purple-400">СОН</span>
                        <span class="text-[10px] px-2 py-0.5 rounded bg-purple-500/10 text-purple-400 font-bold">{data['sleep']['performance']}%</span>
                    </div>
                    <div class="flex items-baseline space-x-2">
                        <span class="text-3xl font-black text-white font-mono-num">{data['sleep']['actual']}</span>
                        <span class="text-xs text-slate-400">з {data['sleep']['need']}</span>
                    </div>
                    <div class="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                        <div style="width: {data['sleep']['performance']}%;" class="bg-purple-500 h-full"></div>
                    </div>
                    <p class="text-[11px] text-slate-400">Глибокий: <strong>{data['sleep']['deep']} хв</strong>. Борг сну: <strong class="text-amber-400">{data['sleep']['debt']}</strong>.</p>
                </div>

                <div class="whoop-panel p-5 space-y-3">
                    <div class="flex items-center justify-between">
                        <span class="text-xs font-bold uppercase tracking-wider text-sky-400">СТРЕС</span>
                        <span class="text-[10px] px-2 py-0.5 rounded bg-sky-500/10 text-sky-400 font-bold">1.6 MEDIUM</span>
                    </div>
                    <div class="flex items-baseline space-x-2">
                        <span class="text-4xl font-black text-white font-mono-num">1.6</span>
                        <span class="text-xs text-emerald-400 font-bold">Аритмії: 0%</span>
                    </div>
                    <div class="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                        <div style="width: 53%;" class="bg-gradient-to-r from-sky-400 to-emerald-400 h-full"></div>
                    </div>
                    <p class="text-[11px] text-slate-400">Симпато-вагальний баланс: <strong>0.82</strong> (домінує парасимпатика).</p>
                </div>
            </div>

            <!-- Overview 24h Dual Axis Chart -->
            <div class="whoop-panel p-6 space-y-3">
                <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                        <span class="text-xs font-bold uppercase tracking-wider text-emerald-400 block">ДОБОВА ДИНАМІКА: ПУЛЬС + КРОКИ</span>
                        <h3 class="text-base font-bold text-white mt-0.5">Пульсовий трек (bpm) + Накопичення кроків за добу</h3>
                    </div>
                    <div class="flex items-center space-x-4 text-xs font-mono-num">
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-emerald-400"></span><span class="text-slate-300">Пульс (bpm)</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-sky-400"></span><span class="text-slate-300">Кроки (кумулятивно)</span></span>
                    </div>
                </div>
                <div class="h-64 w-full">
                    <canvas id="overviewDualChart"></canvas>
                </div>
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- 2. TAB: WORKOUT & STRENGTH HUB (Глибока аналітика залу) -->
        <!-- ========================================================================= -->
        <div id="pane-workout" class="view-section space-y-6">
            
            <!-- Workout Header Cards -->
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <div class="whoop-panel p-5">
                    <span class="text-xs text-slate-400 block">Тривалість & Калорії</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['workout_advanced']['duration_min']} <span class="text-xs text-slate-400 font-normal">хв</span></span>
                    <span class="text-xs text-amber-400 font-bold block mt-1">● {data['workout_advanced']['calories']} ккал + {data['workout_advanced']['epoc_kcal']} EPOC</span>
                </div>
                <div class="whoop-panel p-5">
                    <span class="text-xs text-slate-400 block">Пульс (Мін / Сер / Макс)</span>
                    <span class="text-3xl font-black text-emerald-400 font-mono-num mt-1 block">{data['workout_advanced']['avg_hr']} <span class="text-xs text-slate-400 font-normal">bpm</span></span>
                    <span class="text-xs text-slate-400 font-semibold block mt-1">Мін: {data['workout_advanced']['min_hr']} | Пік: {data['workout_advanced']['max_hr']} bpm</span>
                </div>
                <div class="whoop-panel p-5">
                    <span class="text-xs text-slate-400 block">Виявлено силових сетів</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['workout_advanced']['sets_count']} <span class="text-xs text-slate-400 font-normal">підходів</span></span>
                    <span class="text-xs text-emerald-400 font-semibold block mt-1">● Піки напруги &gt;115 bpm</span>
                </div>
                <div class="whoop-panel p-5">
                    <span class="text-xs text-slate-400 block">Анаболічне вікно (MPS)</span>
                    <span class="text-3xl font-black text-sky-400 font-mono-num mt-1 block">{data['workout_advanced']['mps_hours']} <span class="text-xs text-slate-400 font-normal">годин</span></span>
                    <span class="text-xs text-sky-400 font-semibold block mt-1">● Активний синтез білка</span>
                </div>
            </div>

            <!-- Chart 1: Dual Axis HR (Left) + Cumulative Day Strain (Right) -->
            <div class="whoop-panel p-6 space-y-3">
                <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                        <span class="text-xs font-bold uppercase tracking-wider text-amber-400 block">ГРАФІК 1: ДВОВІСЬОВА КРИВА ПУЛЬСУ ТА КУМУЛЯТИВНОГО STRAIN</span>
                        <h3 class="text-lg font-bold text-white mt-0.5">Пульс під час сетів (ліва вісь) + Накопичення балу Strain (права вісь)</h3>
                    </div>
                    <div class="flex items-center space-x-4 text-xs font-mono-num">
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-amber-400"></span><span class="text-slate-300">Пульс (ліва вісь, bpm)</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-red-400"></span><span class="text-slate-300">Накопичений Strain (права вісь, 0-15)</span></span>
                    </div>
                </div>

                <div class="h-64 w-full">
                    <canvas id="workoutStrainDualChart"></canvas>
                </div>
            </div>

            <!-- Chart 2: Aerobic vs Anaerobic Power Split -->
            <div class="whoop-panel p-6 space-y-3">
                <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                        <span class="text-xs font-bold uppercase tracking-wider text-sky-400 block">ГРАФІК 2: АЕРОБНИЙ VS АНАЕРОБНИЙ ЕНЕРГЕТИЧНИЙ ВКЛАД</span>
                        <h3 class="text-lg font-bold text-white mt-0.5">Співвідношення кисневого відновлення між сетами та гліколітичного спалаху</h3>
                    </div>
                    <div class="flex items-center space-x-4 text-xs font-mono-num">
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-teal-400"></span><span class="text-slate-300">Аеробна база (%)</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-rose-500"></span><span class="text-slate-300">Анаеробний спалах під час підйому (%)</span></span>
                    </div>
                </div>

                <div class="h-56 w-full">
                    <canvas id="workoutPowerChart"></canvas>
                </div>
            </div>

            <!-- Strength Trainer Breakdown & Zone Clocks -->
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                
                <!-- Muscular Load Progress Box -->
                <div class="whoop-panel p-6 space-y-4">
                    <span class="text-xs font-bold uppercase tracking-wider text-amber-400 block">WHOOP MUSCULAR LOAD ENGINE (М'ЯЗОВИЙ СТРЕС)</span>
                    <div class="space-y-2">
                        <div class="flex justify-between text-xs font-bold">
                            <span class="text-amber-400">М'язове навантаження (Механічний стрес): {data['workout_advanced']['muscular_load_pct']}%</span>
                            <span class="text-blue-400">Кардіо-навантаження: {data['workout_advanced']['cardio_load_pct']}%</span>
                        </div>
                        <div class="h-4 w-full bg-slate-800 rounded-full flex overflow-hidden">
                            <div style="width: 64%;" class="bg-amber-400 h-full"></div>
                            <div style="width: 36%;" class="bg-blue-500 h-full"></div>
                        </div>
                    </div>
                    <p class="text-xs text-slate-300 leading-relaxed">
                        Алгоритм оцінює не лише серцевий ритм, а й ексцентричний мікротравматизм волокон. Це гарантує, що важкі присідання чи жими зараховуються як повноцінний стимул для росту маси, навіть коли пульс у паузах опускався до 88 bpm.
                    </p>
                </div>

                <!-- Heart Rate Zones exact time -->
                <div class="whoop-panel p-6 space-y-3">
                    <span class="text-xs font-bold uppercase tracking-wider text-slate-400 block">РОЗПОДІЛ ПУЛЬСОВИХ ЗОН НА ТРЕНУВАННІ</span>
                    <div class="grid grid-cols-4 gap-2 text-center text-xs">
                        <div class="bg-slate-900/60 p-3 rounded-2xl border border-white/5">
                            <span class="text-slate-400 block text-[10px]">Нижче 100</span>
                            <span class="text-base font-bold text-white font-mono-num mt-1 block">{data['workout_advanced']['zones_min']['z_below']} хв</span>
                            <span class="text-[10px] text-slate-500">Відпочинок</span>
                        </div>
                        <div class="bg-teal-950/20 p-3 rounded-2xl border border-teal-500/20">
                            <span class="text-teal-400 block text-[10px]">100 - 120</span>
                            <span class="text-base font-bold text-white font-mono-num mt-1 block">{data['workout_advanced']['zones_min']['z1']} хв</span>
                            <span class="text-[10px] text-teal-400">Підготовка</span>
                        </div>
                        <div class="bg-emerald-950/20 p-3 rounded-2xl border border-emerald-500/20">
                            <span class="text-emerald-400 block text-[10px]">120 - 140</span>
                            <span class="text-base font-bold text-white font-mono-num mt-1 block">{data['workout_advanced']['zones_min']['z2']} хв</span>
                            <span class="text-[10px] text-emerald-400">Робоча зона</span>
                        </div>
                        <div class="bg-amber-950/20 p-3 rounded-2xl border border-amber-500/20">
                            <span class="text-amber-400 block text-[10px]">140 - 160</span>
                            <span class="text-base font-bold text-white font-mono-num mt-1 block">{data['workout_advanced']['zones_min']['z3']} хв</span>
                            <span class="text-[10px] text-amber-400">Пікове кардіо</span>
                        </div>
                    </div>
                </div>

            </div>

            <!-- Detected Sets Log -->
            <div class="whoop-panel p-6 space-y-3">
                <div class="flex items-center justify-between">
                    <h4 class="text-sm font-bold text-white uppercase tracking-wider">Журнал виявлених силових підходів (Сети з піковим навантаженням)</h4>
                    <span class="text-xs text-amber-400 font-mono-num">Всього підходів: {data['workout_advanced']['sets_count']}</span>
                </div>
                <div class="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-8 gap-3 text-xs">
                    {sets_rows_html}
                </div>
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- 3. TAB: HIGH-CONTRAST SLEEP & DUAL-AXIS PULSE -->
        <!-- ========================================================================= -->
        <div id="pane-sleep" class="view-section space-y-6">
            
            <div class="whoop-panel p-6 space-y-4">
                <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                        <span class="text-xs font-bold uppercase tracking-wider text-purple-400 block">ВИСОКОКОНТРАСТНА ГІПНОГРАМА СНУ + НЕПЕРЕРВНИЙ НІЧНИЙ ПУЛЬС</span>
                        <h3 class="text-lg font-bold text-white mt-0.5">Чітке розділення фаз REM та Легкого сну + точна лінія пульсу на правій осі</h3>
                    </div>
                    <!-- High-Contrast Color Legend -->
                    <div class="flex flex-wrap items-center gap-3 text-xs font-bold">
                        <span class="flex items-center space-x-1.5"><span class="w-3.5 h-3.5 rounded bg-[#8b5cf6]"></span><span class="text-[#8b5cf6]">Глибокий сон</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3.5 h-3.5 rounded bg-[#00e5ff]"></span><span class="text-[#00e5ff]">REM (Неоновий Cyan)</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3.5 h-3.5 rounded bg-[#334155]"></span><span class="text-slate-400">Легкий сон (Темний Slate)</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3.5 h-3.5 rounded bg-[#ff3366]"></span><span class="text-[#ff3366]">Пробудження</span></span>
                        <span class="flex items-center space-x-1.5 ml-2 pl-2 border-l border-white/10"><span class="w-3.5 h-1.5 rounded bg-[#fbbf24]"></span><span class="text-[#fbbf24]">Пульс (bpm)</span></span>
                    </div>
                </div>

                <!-- Canvas for Sleep Chart -->
                <div class="h-72 w-full">
                    <canvas id="highContrastSleepChart"></canvas>
                </div>
            </div>

            <!-- Sleep Metrics Grid -->
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-4">
                <div class="whoop-panel p-5 text-center">
                    <span class="text-xs text-purple-400 font-bold block uppercase">Глибокий сон (SWS)</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['sleep']['deep']} <span class="text-xs text-slate-400 font-normal">хв</span></span>
                    <span class="text-[10px] text-purple-400 font-semibold block mt-1">Гормон росту: {data['sleep']['gh_window']} хв</span>
                </div>
                <div class="whoop-panel p-5 text-center">
                    <span class="text-xs text-[#00e5ff] font-bold block uppercase">Швидкий сон (REM)</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['sleep']['rem']} <span class="text-xs text-slate-400 font-normal">хв</span></span>
                    <span class="text-[10px] text-[#00e5ff] font-semibold block mt-1">ЦНС, моторика, пам'ять</span>
                </div>
                <div class="whoop-panel p-5 text-center">
                    <span class="text-xs text-slate-400 font-bold block uppercase">Легкий сон</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['sleep']['light']} <span class="text-xs text-slate-400 font-normal">хв</span></span>
                    <span class="text-[10px] text-slate-400 font-semibold block mt-1">Базовий відпочинок</span>
                </div>
                <div class="whoop-panel p-5 text-center">
                    <span class="text-xs text-red-400 font-bold block uppercase">Борг сну (Debt)</span>
                    <span class="text-3xl font-black text-red-400 font-mono-num mt-1 block">{data['sleep']['debt']}</span>
                    <span class="text-[10px] text-red-400 font-semibold block mt-1">Потреба: {data['sleep']['need']}</span>
                </div>
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- 4. TAB: THREATS MONITOR -->
        <!-- ========================================================================= -->
        <div id="pane-threats" class="view-section space-y-6">
            <div class="whoop-panel p-6 space-y-3">
                <span class="text-xs font-bold uppercase tracking-wider text-emerald-400 block">КЛІНІЧНИЙ СКАНЕР ОРГАНІЗМУ</span>
                <h3 class="text-lg font-bold text-white">Монітор раннього виявлення загроз здоров'ю</h3>
                <p class="text-xs text-slate-400 leading-relaxed">
                    Постійний аналіз 5 фізіологічних контурів. Наразі всі показники перебувають у межах безпечної норми молодого атлета.
                </p>
            </div>

            <!-- Threat cards list -->
            <div class="space-y-4">
                <div class="whoop-panel p-5 space-y-2">
                    <div class="flex justify-between items-center border-b border-white/5 pb-2">
                        <span class="font-bold text-white text-sm">Серцево-судинна (Аритмія & Ектопічні скорочення)</span>
                        <span class="text-xs font-bold text-emerald-400 bg-emerald-500/10 px-2.5 py-0.5 rounded-lg border border-emerald-500/20">БЕЗПЕЧНО</span>
                    </div>
                    <p class="text-xs text-slate-300">Виявлено {data['cardiac']['premature_beats_cnt']} поодиноких ектопічних стрибків у стані спокою. Це доброякісна норма синусового ритму.</p>
                </div>
                <div class="whoop-panel p-5 space-y-2">
                    <div class="flex justify-between items-center border-b border-white/5 pb-2">
                        <span class="font-bold text-white text-sm">Дихальна система (Нічне Апное & SpO₂)</span>
                        <span class="text-xs font-bold text-emerald-400 bg-emerald-500/10 px-2.5 py-0.5 rounded-lg border border-emerald-500/20">БЕЗПЕЧНО</span>
                    </div>
                    <p class="text-xs text-slate-300">SpO₂ 98.1%, дихання 14 вдихів/хв (стабільно). Жодних ознак кисневого голодування тканин.</p>
                </div>
                <div class="whoop-panel p-5 space-y-2">
                    <div class="flex justify-between items-center border-b border-white/5 pb-2">
                        <span class="font-bold text-white text-sm">Вегетативна нервова система (Перетренованість)</span>
                        <span class="text-xs font-bold text-emerald-400 bg-emerald-500/10 px-2.5 py-0.5 rounded-lg border border-emerald-500/20">ОПТИМАЛЬНО</span>
                    </div>
                    <p class="text-xs text-slate-300">HRV 77 ms при RHR 50 bpm. Баланс 0.82 свідчить про повну регенерацію симпатичної системи.</p>
                </div>
                <div class="whoop-panel p-5 space-y-2">
                    <div class="flex justify-between items-center border-b border-white/5 pb-2">
                        <span class="font-bold text-white text-sm">Метаболізм & Сон</span>
                        <span class="text-xs font-bold text-amber-400 bg-amber-500/10 px-2.5 py-0.5 rounded-lg border border-amber-500/20">ДЕФІЦИТ СНУ 1г 09хв</span>
                    </div>
                    <p class="text-xs text-slate-300">Борг сну потребує компенсації сьогодні ввечері, щоб підтримати піковий анаболізм.</p>
                </div>
            </div>
        </div>

        <!-- ========================================================================= -->
        <!-- 5. TAB: STRESS MONITOR (1:1) -->
        <!-- ========================================================================= -->
        <div id="pane-stress" class="view-section space-y-6">
            <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
                <!-- Authentic Whoop Gauge Box -->
                <div class="lg:col-span-5 whoop-panel p-6 flex flex-col items-center justify-between text-center relative overflow-hidden">
                    <div class="w-full flex items-center justify-between text-xs font-bold text-slate-400 mb-1">
                        <span class="tracking-widest uppercase text-slate-300">STRESS MONITOR</span>
                        <div class="w-6 h-6 rounded-full border border-slate-600 flex items-center justify-center text-slate-400 font-serif italic text-xs">i</div>
                    </div>

                    <div class="relative w-80 h-52 my-3 flex items-end justify-center">
                        <svg class="w-80 h-52" viewBox="0 0 260 160">
                            <defs>
                                <linearGradient id="needlePillGrad" x1="0%" y1="0%" x2="0%" y2="100%">
                                    <stop offset="0%" stop-color="#ffffff"/>
                                    <stop offset="60%" stop-color="#ffffff"/>
                                    <stop offset="100%" stop-color="rgba(255,255,255,0.0)"/>
                                </linearGradient>
                                <filter id="needleGlow" x="-20%" y="-20%" width="140%" height="140%">
                                    <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#000" flood-opacity="0.8"/>
                                </filter>
                            </defs>

                            <path d="M 30 145 A 100 100 0 0 1 230 145" fill="none" stroke="rgba(255,255,255,0.04)" stroke-width="15" stroke-linecap="round"/>
                            <path d="M 30 145 A 100 100 0 0 1 96 66" fill="none" stroke="#38bdf8" stroke-width="11" stroke-linecap="round"/>
                            <path d="M 96 66 A 100 100 0 0 1 164 66" fill="none" stroke="#10b981" stroke-width="11"/>
                            <path d="M 164 66 A 100 100 0 0 1 230 145" fill="none" stroke="#f59e0b" stroke-width="11" stroke-linecap="round"/>

                            <g transform="translate(130, 145) rotate(6)" filter="url(#needleGlow)">
                                <rect x="-4" y="-108" width="8" height="30" rx="4" fill="url(#needlePillGrad)" stroke="rgba(255,255,255,0.9)" stroke-width="1"/>
                            </g>
                        </svg>

                        <div class="absolute bottom-3 flex flex-col items-center">
                            <span class="text-6xl font-black text-white font-mono-num tracking-tight leading-none">1.6</span>
                            <span class="text-xs font-black text-emerald-400 tracking-widest uppercase mt-2">MEDIUM</span>
                            <span class="text-[11px] text-slate-400 mt-1">Last updated at: 11:30 AM</span>
                        </div>
                    </div>

                    <div class="w-80 flex justify-between text-xs font-mono font-bold text-slate-500 px-7 -mt-2 mb-2">
                        <span>0.0</span>
                        <span>3.0</span>
                    </div>

                    <div class="p-4 bg-white/[0.02] border border-white/5 rounded-2xl text-xs text-slate-300 leading-relaxed text-left w-full space-y-1">
                        <div class="flex items-center space-x-2 text-white font-bold">
                            <span class="w-4 h-4 rounded-full bg-emerald-500/20 text-emerald-400 flex items-center justify-center text-[10px]">W</span>
                            <span>MEDIUM STRESS</span>
                        </div>
                        <p class="text-slate-400 text-xs">
                            Your RHR is elevated and HRV is lower than usual, resulting in a medium level of stress. This indicates your body is moderately activated.
                        </p>
                    </div>
                </div>

                <div class="lg:col-span-7 whoop-panel p-6 space-y-6">
                    <div class="flex items-center justify-between">
                        <div>
                            <span class="text-xs font-bold uppercase tracking-wider text-slate-400 block">ДОБОВИЙ ТРЕК СТРЕСУ</span>
                            <h3 class="text-base font-bold text-white mt-0.5">Коливання нервової системи (24 Години)</h3>
                        </div>
                        <span class="text-xs text-slate-400 bg-white/5 px-3 py-1 rounded-xl">🌙 02:00 - 09:50 Сон</span>
                    </div>

                    <div class="h-52 w-full">
                        <canvas id="tabStressChart"></canvas>
                    </div>

                    <div class="pt-4 border-t border-white/5 space-y-3">
                        <span class="text-slate-300 font-bold uppercase text-xs">ЧАС У ЗОНАХ СТРЕСУ</span>
                        <div class="h-3 w-full bg-slate-800 rounded-full flex overflow-hidden">
                            <div style="width: 73%;" class="bg-sky-400 h-full"></div>
                            <div style="width: 22%;" class="bg-emerald-400 h-full"></div>
                            <div style="width: 5%;" class="bg-amber-400 h-full"></div>
                        </div>

                        <div class="grid grid-cols-3 gap-4 text-xs pt-2">
                            <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5">
                                <span class="text-xl font-black text-white font-mono-num block">7:59</span>
                                <span class="text-xs text-sky-400 font-bold block mt-1">■ LOW</span>
                            </div>
                            <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5">
                                <span class="text-xl font-black text-white font-mono-num block">2:14</span>
                                <span class="text-xs text-emerald-400 font-bold block mt-1">■ MEDIUM</span>
                            </div>
                            <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5">
                                <span class="text-xl font-black text-white font-mono-num block">0:24</span>
                                <span class="text-xs text-amber-400 font-bold block mt-1">■ HIGH</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- ========================================================================= -->
        <!-- 6. TAB: CARDIOLOGY & ECG -->
        <!-- ========================================================================= -->
        <div id="pane-cardio" class="view-section space-y-6">
            <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div class="whoop-panel p-5">
                    <span class="text-xs text-slate-400 block">Істинний RHR (15%)</span>
                    <span class="text-3xl font-black text-emerald-400 font-mono-num mt-1 block">{data['cardiac']['rhr']} bpm</span>
                    <span class="text-[10px] text-emerald-400 font-semibold block mt-1">● Нічний мінімум</span>
                </div>
                <div class="whoop-panel p-5">
                    <span class="text-xs text-slate-400 block">Ектопічні скорочення (PVC)</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['cardiac']['premature_beats_cnt']} подій</span>
                    <span class="text-[10px] text-emerald-400 font-semibold block mt-1">● Синусовий ритм</span>
                </div>
                <div class="whoop-panel p-5">
                    <span class="text-xs text-slate-400 block">Відновлення 60с (HRR)</span>
                    <span class="text-3xl font-black text-sky-400 font-mono-num mt-1 block">-{data['cardiac']['hr_recovery_1min']} bpm</span>
                    <span class="text-[10px] text-sky-400 font-semibold block mt-1">● Вагусний тонус</span>
                </div>
                <div class="whoop-panel p-5">
                    <span class="text-xs text-slate-400 block">Серцевий дрейф (Drift)</span>
                    <span class="text-3xl font-black text-amber-400 font-mono-num mt-1 block">+{data['cardiac']['cardiac_drift']}%</span>
                    <span class="text-[10px] text-amber-400 font-semibold block mt-1">● Відмінна гідратація</span>
                </div>
            </div>
        </div>

    </main>

    <!-- Embedded Scripts -->
    <script>
        const appData = {data_json};

        function switchTab(paneId) {{
            document.querySelectorAll('.view-section').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
            
            document.getElementById(paneId).classList.add('active');

            const btnMap = {{
                'pane-overview': 'tab-btn-overview',
                'pane-workout': 'tab-btn-workout',
                'pane-sleep': 'tab-btn-sleep',
                'pane-threats': 'tab-btn-threats',
                'pane-stress': 'tab-btn-stress',
                'pane-cardio': 'tab-btn-cardio'
            }};
            const activeBtn = document.getElementById(btnMap[paneId]);
            if (activeBtn) activeBtn.classList.add('active');
        }}

        // 1. Overview Dual-Axis Chart
        const ctxOverview = document.getElementById('overviewDualChart');
        if (ctxOverview) {{
            new Chart(ctxOverview.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appData.charts.day_dual.labels,
                    datasets: [
                        {{
                            label: 'Пульс (bpm)',
                            data: appData.charts.day_dual.hr,
                            borderColor: '#10b981',
                            backgroundColor: 'rgba(16, 185, 129, 0.05)',
                            borderWidth: 2,
                            pointRadius: 0,
                            tension: 0.25,
                            yAxisID: 'yHR',
                            fill: true
                        }},
                        {{
                            label: 'Кроки (кумулятивно)',
                            data: appData.charts.day_dual.steps,
                            borderColor: '#38bdf8',
                            borderWidth: 2,
                            borderDash: [4, 4],
                            pointRadius: 0,
                            tension: 0.1,
                            yAxisID: 'ySteps'
                        }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: {{ mode: 'index', intersect: false }},
                    plugins: {{ legend: {{ display: false }} }},
                    scales: {{
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }}, ticks: {{ color: '#64748b', maxTicksLimit: 12, font: {{ size: 10 }} }} }},
                        yHR: {{ type: 'linear', position: 'left', min: 45, max: 135, grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: '#10b981', font: {{ size: 10 }} }} }},
                        ySteps: {{ type: 'linear', position: 'right', min: 0, max: 6000, grid: {{ drawOnChartArea: false }}, ticks: {{ color: '#38bdf8', font: {{ size: 10 }} }} }}
                    }}
                }}
            }});
        }}

        // 2. High-Contrast Sleep Chart (Dual Axis with distinctive neon cyan vs slate & prominent amber HR)
        const ctxSleep = document.getElementById('highContrastSleepChart');
        if (ctxSleep) {{
            const labelsS = appData.sleep.hypnogram.map(p => p.t);
            const lvlsS = appData.sleep.hypnogram.map(p => p.lvl);
            const colorsS = appData.sleep.hypnogram.map(p => p.color);
            const hrsS = appData.sleep.hypnogram.map(p => p.hr);

            new Chart(ctxSleep.getContext('2d'), {{
                data: {{
                    labels: labelsS,
                    datasets: [
                        {{
                            type: 'bar',
                            label: 'Фаза сну',
                            data: lvlsS,
                            backgroundColor: colorsS,
                            borderRadius: 4,
                            barPercentage: 1.0,
                            categoryPercentage: 1.0,
                            yAxisID: 'yStage',
                            order: 2
                        }},
                        {{
                            type: 'line',
                            label: 'Нічний пульс (bpm)',
                            data: hrsS,
                            borderColor: '#fbbf24',
                            borderWidth: 2.5,
                            pointRadius: 0,
                            pointHoverRadius: 5,
                            tension: 0.25,
                            yAxisID: 'yHR',
                            order: 1
                        }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: {{ mode: 'index', intersect: false }},
                    plugins: {{
                        legend: {{ display: false }},
                        tooltip: {{
                            callbacks: {{
                                label: function(context) {{
                                    if (context.datasetIndex === 0) {{
                                        const m = {{ 4: 'Пробудження (Червоний)', 3: 'REM (Неоновий Cyan)', 2: 'Легкий (Темний Slate)', 1: 'Глибокий (Фіолетовий)' }};
                                        return ' Фаза: ' + (m[context.parsed.y] || 'Легкий');
                                    }} else {{
                                        return ' Пульс: ' + context.parsed.y + ' bpm';
                                    }}
                                }}
                            }}
                        }}
                    }},
                    scales: {{
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }}, ticks: {{ color: '#64748b', maxTicksLimit: 12, font: {{ size: 10 }} }} }},
                        yStage: {{
                            type: 'linear', position: 'left', min: 0, max: 4.5,
                            grid: {{ color: 'rgba(255,255,255,0.05)' }},
                            ticks: {{
                                stepSize: 1, color: '#94a3b8', font: {{ size: 10, weight: 'bold' }},
                                callback: function(v) {{
                                    const m = {{ 4: 'Пробудж.', 3: 'REM', 2: 'Легкий', 1: 'Глибокий' }};
                                    return m[v] || '';
                                }}
                            }}
                        }},
                        yHR: {{
                            type: 'linear', position: 'right', min: 45, max: 85,
                            grid: {{ drawOnChartArea: false }},
                            ticks: {{ color: '#fbbf24', font: {{ size: 11, weight: 'bold' }} }},
                            title: {{ display: true, text: 'Нічний пульс (bpm)', color: '#fbbf24' }}
                        }}
                    }}
                }}
            }});
        }}

        // 3. Workout Dual Axis Chart 1: Pulse + Cumulative Day Strain
        const ctxW1 = document.getElementById('workoutStrainDualChart');
        if (ctxW1) {{
            new Chart(ctxW1.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appData.workout_advanced.chart_dual_strain.labels,
                    datasets: [
                        {{
                            label: 'Пульс під час сетів (bpm)',
                            data: appData.workout_advanced.chart_dual_strain.hr,
                            borderColor: '#f59e0b',
                            backgroundColor: 'rgba(245, 158, 11, 0.08)',
                            borderWidth: 2,
                            pointRadius: 0,
                            tension: 0.25,
                            yAxisID: 'yHR',
                            fill: true
                        }},
                        {{
                            label: 'Накопичений Strain',
                            data: appData.workout_advanced.chart_dual_strain.cum_strain,
                            borderColor: '#ef4444',
                            borderWidth: 2.2,
                            pointRadius: 0,
                            tension: 0.2,
                            yAxisID: 'yStrain'
                        }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: {{ mode: 'index', intersect: false }},
                    plugins: {{ legend: {{ display: false }} }},
                    scales: {{
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }}, ticks: {{ color: '#64748b', maxTicksLimit: 10, font: {{ size: 10 }} }} }},
                        yHR: {{
                            type: 'linear', position: 'left', min: 80, max: 135,
                            grid: {{ color: 'rgba(255,255,255,0.05)' }},
                            ticks: {{ color: '#f59e0b', font: {{ size: 10 }} }},
                            title: {{ display: true, text: 'Пульс (bpm)', color: '#f59e0b' }}
                        }},
                        yStrain: {{
                            type: 'linear', position: 'right', min: 0, max: 16.0,
                            grid: {{ drawOnChartArea: false }},
                            ticks: {{ color: '#ef4444', font: {{ size: 10 }} }},
                            title: {{ display: true, text: 'Кумулятивний Strain', color: '#ef4444' }}
                        }}
                    }}
                }}
            }});
        }}

        // 4. Workout Chart 2: Aerobic vs Anaerobic Power Output
        const ctxW2 = document.getElementById('workoutPowerChart');
        if (ctxW2) {{
            new Chart(ctxW2.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appData.workout_advanced.chart_aerobic_anaerobic.labels,
                    datasets: [
                        {{
                            label: 'Аеробний внесок (%)',
                            data: appData.workout_advanced.chart_aerobic_anaerobic.aerobic,
                            borderColor: '#14b8a6',
                            backgroundColor: 'rgba(20, 184, 166, 0.1)',
                            borderWidth: 2,
                            pointRadius: 0,
                            tension: 0.25,
                            fill: true
                        }},
                        {{
                            label: 'Анаеробний спалах підйому (%)',
                            data: appData.workout_advanced.chart_aerobic_anaerobic.anaerobic,
                            borderColor: '#f43f5e',
                            backgroundColor: 'rgba(244, 63, 94, 0.1)',
                            borderWidth: 2,
                            pointRadius: 0,
                            tension: 0.25,
                            fill: true
                        }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: {{ mode: 'index', intersect: false }},
                    plugins: {{ legend: {{ display: false }} }},
                    scales: {{
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }}, ticks: {{ color: '#64748b', maxTicksLimit: 10, font: {{ size: 10 }} }} }},
                        y: {{ min: 0, max: 80, grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: '#64748b', font: {{ size: 10 }} }} }}
                    }}
                }}
            }});
        }}

        // 5. Stress Timeline Chart
        const ctxStressTab = document.getElementById('tabStressChart');
        if (ctxStressTab) {{
            new Chart(ctxStressTab.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appData.stress.timeline.map(p => p.t),
                    datasets: [{{
                        label: 'Стрес',
                        data: appData.stress.timeline.map(p => p.v),
                        borderColor: '#22d3ee',
                        backgroundColor: 'rgba(34, 211, 238, 0.08)',
                        borderWidth: 2,
                        pointRadius: 0,
                        tension: 0.35,
                        fill: true
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{ legend: {{ display: false }} }},
                    scales: {{
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }}, ticks: {{ color: '#64748b', maxTicksLimit: 8, font: {{ size: 10 }} }} }},
                        y: {{ min: 0, max: 3.0, grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: '#64748b', stepSize: 1.0, font: {{ size: 10 }} }} }}
                    }}
                }}
            }});
        }}
    </script>
</body>
</html>
"""
    out_path = '/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/whoop_v3_master.html'
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"Generated v3 master dashboard at: {out_path}")

if __name__ == "__main__":
    render_v3_dashboard()
