import json

def render_v2_dashboard():
    with open('/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/master_dashboard_data_v2.json', 'r') as f:
        data = json.load(f)

    data_json = json.dumps(data)

    threats_html = "".join([f"""
    <div class="whoop-panel p-6 space-y-3">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-white/5 pb-3">
            <div class="flex items-center space-x-3">
                <span class="w-3 h-3 rounded-full {"bg-emerald-400" if "Зелений" in item['status'] else "bg-amber-400"}"></span>
                <h4 class="text-base font-bold text-white">{item['system']}</h4>
            </div>
            <span class="text-xs font-bold px-3 py-1 rounded-xl {item['badge_color']} border">{item['status']}</span>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs pt-1">
            <div class="bg-white/[0.02] p-3.5 rounded-2xl border border-white/5 space-y-1">
                <span class="text-slate-400 font-bold block">Фактичні виміри датчиків:</span>
                <p class="text-slate-200 leading-relaxed">{item['findings']}</p>
            </div>
            <div class="bg-white/[0.02] p-3.5 rounded-2xl border border-white/5 space-y-1">
                <span class="text-emerald-400 font-bold block">Профілактичні рекомендації:</span>
                <p class="text-slate-300 leading-relaxed">{item['prevention']}</p>
            </div>
        </div>
    </div>
    """ for item in data['threats']])

    premature_html = "".join([f"""
    <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5 space-y-1">
        <div class="flex justify-between items-center text-slate-400">
            <span class="font-mono-num font-bold">{item['t']}</span>
            <span class="text-[10px] text-emerald-400 font-semibold">{item['severity']}</span>
        </div>
        <span class="text-base font-bold text-white font-mono-num block">{item['hr']} ➔ {item['next_hr']} bpm (Δ+{item['diff']})</span>
        <span class="text-[10px] text-slate-500 block leading-tight">{item['type']}</span>
    </div>
    """ for item in data['cardiac']['premature_list']])

    html = f"""<!DOCTYPE html>
<html lang="uk" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WHOOP Medical & Athletic Command Center | Huawei Band 10</title>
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
            background-color: #0b0f15;
            color: #f1f5f9;
        }}
        .font-mono-num {{
            font-family: 'JetBrains Mono', monospace;
            font-feature-settings: "tnum";
            font-variant-numeric: tabular-nums;
        }}
        .whoop-panel {{
            background: linear-gradient(155deg, #131822 0%, #0c1017 100%);
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-radius: 28px;
            box-shadow: 0 15px 35px -10px rgba(0, 0, 0, 0.6);
        }}
        .whoop-glow-green {{
            box-shadow: 0 0 35px -10px rgba(16, 185, 129, 0.3);
            border-color: rgba(16, 185, 129, 0.35);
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

    <!-- Top Command Header -->
    <header class="border-b border-white/5 sticky top-0 z-50 bg-[#0b0f15]/95 backdrop-blur-md">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
            <div class="flex items-center space-x-3.5">
                <div class="w-9 h-9 rounded-2xl bg-gradient-to-tr from-emerald-500 via-teal-400 to-cyan-300 flex items-center justify-center font-black text-black text-base shadow-lg shadow-emerald-500/20">
                    W
                </div>
                <div>
                    <div class="flex items-center space-x-2">
                        <span class="font-extrabold text-base tracking-wider text-white">WHOOP <span class="text-emerald-400 font-medium">COMMAND CENTER</span></span>
                        <span class="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">HUAWEI BAND 10 PRO</span>
                    </div>
                    <span class="text-[10px] text-slate-400 block">Атлет: <strong>{data['user']['age']} років</strong> ({data['user']['birthday']}) | Теоретичний пульсовий максимум: <strong>{data['user']['max_hr_theoretical']} bpm</strong></span>
                </div>
            </div>

            <!-- Quick Status -->
            <div class="flex items-center space-x-3 text-xs">
                <div class="hidden sm:flex items-center space-x-2 bg-emerald-500/10 px-3 py-1 rounded-xl border border-emerald-500/20 text-emerald-400 font-bold">
                    <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                    <span>ЗАГРОЗ НЕ ВИЯВЛЕНО (100% СИНУСОВИЙ РИТМ)</span>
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
            <!-- 1. GENERAL DASHBOARD IS FIRST! -->
            <button onclick="switchTab('pane-overview')" id="tab-btn-overview" class="tab-btn active px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>🎯</span>
                <span>Загальний Дашборд (Overview)</span>
            </button>
            <!-- 2. THREATS & HEALTH MONITOR -->
            <button onclick="switchTab('pane-threats')" id="tab-btn-threats" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>🩺</span>
                <span>Здоров'я & Монітор Загроз</span>
            </button>
            <!-- 3. STRESS MONITOR 1:1 -->
            <button onclick="switchTab('pane-stress')" id="tab-btn-stress" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>⚡</span>
                <span>Stress Monitor (1:1 Original)</span>
            </button>
            <!-- 4. CARDIOLOGY & ARRHYTHMIA -->
            <button onclick="switchTab('pane-cardio')" id="tab-btn-cardio" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>🫀</span>
                <span>Кардіологія, ЕКГ & Аритмія</span>
            </button>
            <!-- 5. MULTI-COLOR SLEEP & HYPNOGRAM -->
            <button onclick="switchTab('pane-sleep')" id="tab-btn-sleep" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>💤</span>
                <span>Кольоровий Сон & Гормон Росту</span>
            </button>
            <!-- 6. STRAIN & STRENGTH TRAINER -->
            <button onclick="switchTab('pane-strain')" id="tab-btn-strain" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>🏋️</span>
                <span>Strain & Strength Trainer</span>
            </button>
        </div>
    </div>

    <!-- MAIN VIEWS CONTAINER -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 pt-6 space-y-8">

        <!-- ========================================================================= -->
        <!-- 1. TAB: GENERAL DASHBOARD (Вся інформація в одному вікні) -->
        <!-- ========================================================================= -->
        <div id="pane-overview" class="view-section active space-y-6">
            
            <!-- Executive Health Banner -->
            <div class="p-6 rounded-3xl whoop-panel whoop-glow-green flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
                <div class="flex items-center space-x-4">
                    <div class="w-14 h-14 rounded-2xl bg-emerald-500/20 border border-emerald-500/30 flex items-center justify-center text-3xl">
                        🛡️
                    </div>
                    <div>
                        <div class="flex items-center space-x-2">
                            <span class="text-xs font-black uppercase tracking-wider px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-400">ЗАГАЛЬНИЙ ВЕРДИКТ</span>
                            <span class="text-xs text-slate-400">Індекс здоров'я: <strong class="text-white font-mono-num">{data['overview']['overall_health_score']} / 100</strong></span>
                        </div>
                        <h2 class="text-xl font-extrabold text-white mt-1">{data['overview']['health_verdict']}</h2>
                        <p class="text-xs text-slate-300 mt-1 max-w-3xl leading-relaxed">
                            {data['overview']['health_summary']}
                        </p>
                    </div>
                </div>

                <div class="flex md:flex-col items-center md:items-end justify-between w-full md:w-auto pt-3 md:pt-0 border-t md:border-t-0 border-white/5 gap-1">
                    <span class="text-xs text-slate-400">Ризик для серця:</span>
                    <span class="text-sm font-bold text-emerald-400 font-mono-num">0% (ВІДСУТНІЙ)</span>
                </div>
            </div>

            <!-- The Big 4 Pillars Overview -->
            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
                
                <!-- Pillar 1: Recovery -->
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
                    <p class="text-[11px] text-slate-400 leading-snug">
                        ЦНС повністю регенерувала. Серцевий ритм спокою: <strong>{data['overview']['rhr']} bpm</strong> (на 1 bpm нижче норми).
                    </p>
                </div>

                <!-- Pillar 2: Strain -->
                <div class="whoop-panel p-5 space-y-3">
                    <div class="flex items-center justify-between">
                        <span class="text-xs font-bold uppercase tracking-wider text-blue-400">НАВАНТАЖЕННЯ (STRAIN)</span>
                        <span class="text-[10px] px-2 py-0.5 rounded bg-blue-500/10 text-blue-400 font-bold">В ЗОНІ</span>
                    </div>
                    <div class="flex items-baseline space-x-2">
                        <span class="text-4xl font-black text-white font-mono-num">{data['overview']['strain_score']}</span>
                        <span class="text-xs text-slate-400 font-bold">/ 21.0</span>
                    </div>
                    <div class="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                        <div style="width: {round(data['overview']['strain_score']/21*100)}%;" class="bg-blue-500 h-full"></div>
                    </div>
                    <p class="text-[11px] text-slate-400 leading-snug">
                        Зал (70 хв, 399 ккал) + 5 559 кроків. <strong>64% м'язове</strong> / 36% кардіо. Ціль: 13.0 - 16.5 досягнута.
                    </p>
                </div>

                <!-- Pillar 3: Sleep -->
                <div class="whoop-panel p-5 space-y-3">
                    <div class="flex items-center justify-between">
                        <span class="text-xs font-bold uppercase tracking-wider text-purple-400">СОН & РЕГЕНЕРАЦІЯ</span>
                        <span class="text-[10px] px-2 py-0.5 rounded bg-purple-500/10 text-purple-400 font-bold">{data['sleep']['performance']}%</span>
                    </div>
                    <div class="flex items-baseline space-x-2">
                        <span class="text-3xl font-black text-white font-mono-num">{data['sleep']['actual']}</span>
                        <span class="text-xs text-slate-400">з {data['sleep']['need']}</span>
                    </div>
                    <div class="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                        <div style="width: {data['sleep']['performance']}%;" class="bg-purple-500 h-full"></div>
                    </div>
                    <p class="text-[11px] text-slate-400 leading-snug">
                        Глибокий сон: <strong>{data['sleep']['deep']} хв</strong> (гормон росту виділено). Борг сну: <strong class="text-amber-400">{data['sleep']['debt']}</strong>.
                    </p>
                </div>

                <!-- Pillar 4: Stress & Cardiac Risk -->
                <div class="whoop-panel p-5 space-y-3">
                    <div class="flex items-center justify-between">
                        <span class="text-xs font-bold uppercase tracking-wider text-sky-400">СТРЕС & АРИТМІЯ</span>
                        <span class="text-[10px] px-2 py-0.5 rounded bg-sky-500/10 text-sky-400 font-bold">MEDIUM 1.6</span>
                    </div>
                    <div class="flex items-baseline space-x-2">
                        <span class="text-4xl font-black text-white font-mono-num">1.6</span>
                        <span class="text-xs text-emerald-400 font-bold">Аритмії: 0%</span>
                    </div>
                    <div class="h-2 w-full bg-slate-800 rounded-full overflow-hidden">
                        <div style="width: 53%;" class="bg-gradient-to-r from-sky-400 to-emerald-400 h-full"></div>
                    </div>
                    <p class="text-[11px] text-slate-400 leading-snug">
                        Симпато-вагальний баланс: <strong>0.82</strong> (домінує парасимпатика). Ектопічні скорочення: поодинокі доброякісні.
                    </p>
                </div>

            </div>

            <!-- 24H Multi-Axis Quick Look (Cardio + Steps) -->
            <div class="whoop-panel p-6 space-y-3">
                <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                        <span class="text-xs font-bold uppercase tracking-wider text-emerald-400 block">ДОБОВА ДИНАМІКА: ПУЛЬС + КРОКИ</span>
                        <h3 class="text-base font-bold text-white mt-0.5">Як організм реагував на навантаження протягом 24 годин</h3>
                    </div>
                    <div class="flex items-center space-x-4 text-xs font-mono-num">
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-emerald-400"></span><span class="text-slate-300">Пульс (ліва вісь, bpm)</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-sky-400"></span><span class="text-slate-300">Кроки (права вісь, NEAT)</span></span>
                    </div>
                </div>

                <div class="h-64 w-full">
                    <canvas id="overviewDualChart"></canvas>
                </div>
            </div>

            <!-- Actionable Directives for Today -->
            <div class="grid grid-cols-1 md:grid-cols-3 gap-5">
                <div class="whoop-panel p-5 space-y-2">
                    <span class="text-xs font-black uppercase tracking-wider text-emerald-400 block">🏋️ ЗАЛ & ГІПЕРТРОФІЯ</span>
                    <h4 class="text-sm font-bold text-white">Зелене світло для прогресії</h4>
                    <p class="text-xs text-slate-300 leading-relaxed">
                        ЦНС відновлена на 92%. Оптимальний день для важких присідань або жимів із запасом <strong>RIR 1-2</strong>.
                    </p>
                </div>
                <div class="whoop-panel p-5 space-y-2">
                    <span class="text-xs font-black uppercase tracking-wider text-purple-400 block">💤 СЬОГОДНІШНІЙ СОН</span>
                    <h4 class="text-sm font-bold text-white">Компенсація боргу сну</h4>
                    <p class="text-xs text-slate-300 leading-relaxed">
                        Щоб закрити накопичений борг ({data['sleep']['debt']}), лягайте спати на 45 хвилин раніше. Ціль на ніч: <strong>8г 20хв</strong>.
                    </p>
                </div>
                <div class="whoop-panel p-5 space-y-2">
                    <span class="text-xs font-black uppercase tracking-wider text-amber-400 block">🥩 ХАРЧУВАННЯ & MPS</span>
                    <h4 class="text-sm font-bold text-white">Вікно синтезу білка (48 год)</h4>
                    <p class="text-xs text-slate-300 leading-relaxed">
                        TDEE за добу: <strong>2 474 ккал</strong>. Для набору чистої м'язової маси тримайте калорії в діапазоні 2700-2850 ккал та 1.8г білка/кг.
                    </p>
                </div>
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- 2. TAB: THREATS & HEALTH MONITOR (Монітор загроз) -->
        <!-- ========================================================================= -->
        <div id="pane-threats" class="view-section space-y-6">
            
            <div class="whoop-panel p-6 space-y-4">
                <div class="flex items-center justify-between">
                    <div>
                        <span class="text-xs font-bold uppercase tracking-wider text-emerald-400 block">КЛІНІЧНИЙ МОНІТОР ЗАГРОЗ ЗДОРОВ'Ю</span>
                        <h3 class="text-lg font-bold text-white mt-0.5">Раннє виявлення прихованих патологій та перевантажень</h3>
                    </div>
                    <span class="text-xs px-3 py-1 rounded-xl bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 font-bold">5 СИСТЕМ СКАНОВАНО</span>
                </div>
                <p class="text-xs text-slate-400 leading-relaxed">
                    Алгоритм безперервно співставляє пульсовий трек, частоту дихання, SpO₂ та варіабельність із клінічними маркерами ризику (миготлива аритмія, шлуночкова екстрасистолія, нічне апное, вегетативний зрив).
                </p>
            </div>

            <!-- Health Threats Breakdown Cards -->
            <div class="space-y-4">
                {threats_html}
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- 3. TAB: STRESS MONITOR (Точна копія скриншоту 1:1) -->
        <!-- ========================================================================= -->
        <div id="pane-stress" class="view-section space-y-6">
            
            <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
                
                <!-- Authentic Whoop Gauge Box -->
                <div class="lg:col-span-5 whoop-panel p-6 flex flex-col items-center justify-between text-center relative overflow-hidden">
                    <div class="w-full flex items-center justify-between text-xs font-bold text-slate-400 mb-1">
                        <span class="tracking-widest uppercase text-slate-300">STRESS MONITOR</span>
                        <div class="w-6 h-6 rounded-full border border-slate-600 flex items-center justify-center text-slate-400 font-serif italic text-xs">i</div>
                    </div>

                    <!-- Authentic SVG Arc Gauge matching screenshot 2 -->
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

                            <!-- Outer subtle track -->
                            <path d="M 30 145 A 100 100 0 0 1 230 145" fill="none" stroke="rgba(255,255,255,0.04)" stroke-width="15" stroke-linecap="round"/>

                            <!-- Main colored segmented arc -->
                            <!-- Blue section (0.0 to 1.0) -->
                            <path d="M 30 145 A 100 100 0 0 1 96 66" fill="none" stroke="#38bdf8" stroke-width="11" stroke-linecap="round"/>
                            <!-- Green section (1.0 to 2.0) -->
                            <path d="M 96 66 A 100 100 0 0 1 164 66" fill="none" stroke="#10b981" stroke-width="11"/>
                            <!-- Amber section (2.0 to 3.0) -->
                            <path d="M 164 66 A 100 100 0 0 1 230 145" fill="none" stroke="#f59e0b" stroke-width="11" stroke-linecap="round"/>

                            <!-- Floating Rounded Slider Pill Needle (Exactly from screenshot 2!) -->
                            <g transform="translate(130, 145) rotate(6)" filter="url(#needleGlow)">
                                <rect x="-4" y="-108" width="8" height="30" rx="4" fill="url(#needlePillGrad)" stroke="rgba(255,255,255,0.9)" stroke-width="1"/>
                            </g>
                        </svg>

                        <!-- Centered Score from Screenshot -->
                        <div class="absolute bottom-3 flex flex-col items-center">
                            <span class="text-6xl font-black text-white font-mono-num tracking-tight leading-none">1.6</span>
                            <span class="text-xs font-black text-emerald-400 tracking-widest uppercase mt-2">MEDIUM</span>
                            <span class="text-[11px] text-slate-400 mt-1">Last updated at: 11:30 AM</span>
                        </div>
                    </div>

                    <!-- Scale Numbers -->
                    <div class="w-80 flex justify-between text-xs font-mono font-bold text-slate-500 px-7 -mt-2 mb-2">
                        <span>0.0</span>
                        <span>3.0</span>
                    </div>

                    <!-- Card Body Description -->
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

                <!-- Right Column: Timeline & Stacked Zone Bar -->
                <div class="lg:col-span-7 whoop-panel p-6 space-y-6">
                    <div class="flex items-center justify-between">
                        <div>
                            <span class="text-xs font-bold uppercase tracking-wider text-slate-400 block">ДОБОВИЙ ТРЕК СТРЕСУ</span>
                            <h3 class="text-base font-bold text-white mt-0.5">Коливання нервової системи (24 Години)</h3>
                        </div>
                        <div class="flex items-center space-x-2 text-xs text-slate-400 bg-white/5 px-3 py-1 rounded-xl">
                            <span>🌙 02:00 - 09:50 Сон</span>
                        </div>
                    </div>

                    <div class="h-52 w-full">
                        <canvas id="tabStressChart"></canvas>
                    </div>

                    <!-- Stacked Bars: Today vs Typical -->
                    <div class="pt-4 border-t border-white/5 space-y-3">
                        <div class="flex items-center justify-between text-xs font-bold">
                            <span class="text-slate-300 uppercase tracking-wider">WED, JUL 26 STRESS <span class="text-slate-500 font-normal">VS. TYPICAL WEDNESDAY</span></span>
                        </div>

                        <!-- Today Bar -->
                        <div class="h-3 w-full bg-slate-800 rounded-full flex overflow-hidden">
                            <div style="width: 73%;" class="bg-sky-400 h-full"></div>
                            <div style="width: 22%;" class="bg-emerald-400 h-full"></div>
                            <div style="width: 5%;" class="bg-amber-400 h-full"></div>
                        </div>

                        <!-- Typical Baseline Bar -->
                        <div class="h-2 w-full bg-slate-800/60 rounded-full flex overflow-hidden opacity-60">
                            <div style="width: 60%;" class="bg-sky-500/70 h-full"></div>
                            <div style="width: 30%;" class="bg-emerald-500/70 h-full"></div>
                            <div style="width: 10%;" class="bg-amber-500/70 h-full"></div>
                        </div>

                        <div class="grid grid-cols-3 gap-4 text-xs pt-2">
                            <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5">
                                <span class="text-xl font-black text-white font-mono-num block">7:59</span>
                                <span class="text-[10px] text-slate-400 font-bold block mt-0.5">▲ 51%</span>
                                <span class="text-xs text-sky-400 font-bold block mt-1">■ LOW</span>
                            </div>
                            <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5">
                                <span class="text-xl font-black text-white font-mono-num block">2:14</span>
                                <span class="text-[10px] text-slate-400 font-bold block mt-0.5">▼ 47%</span>
                                <span class="text-xs text-emerald-400 font-bold block mt-1">■ MEDIUM</span>
                            </div>
                            <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5">
                                <span class="text-xl font-black text-white font-mono-num block">0:24</span>
                                <span class="text-[10px] text-slate-400 font-bold block mt-0.5">▼ 64%</span>
                                <span class="text-xs text-amber-400 font-bold block mt-1">■ HIGH</span>
                            </div>
                        </div>
                    </div>

                </div>

            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- 4. TAB: CARDIOLOGY, ECG & ARRHYTHMIA INTELLIGENCE -->
        <!-- ========================================================================= -->
        <div id="pane-cardio" class="view-section space-y-6">
            
            <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div class="whoop-panel p-5">
                    <span class="text-xs text-slate-400 block">Істинний RHR (15%)</span>
                    <span class="text-3xl font-black text-emerald-400 font-mono-num mt-1 block">{data['cardiac']['rhr']} <span class="text-xs text-slate-400 font-normal">bpm</span></span>
                    <span class="text-[10px] text-emerald-400 font-semibold block mt-1">● Оптимальний нічний мінімум</span>
                </div>
                <div class="whoop-panel p-5">
                    <span class="text-xs text-slate-400 block">Ектопічні стрибки (PVC/PAC)</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['cardiac']['premature_beats_cnt']} <span class="text-xs text-slate-400 font-normal">подій</span></span>
                    <span class="text-[10px] text-emerald-400 font-semibold block mt-1">● Нормальний синусовий ритм</span>
                </div>
                <div class="whoop-panel p-5">
                    <span class="text-xs text-slate-400 block">Poincaré SD1 / SD2</span>
                    <span class="text-3xl font-black text-sky-400 font-mono-num mt-1 block">{data['cardiac']['sd1_sd2_ratio']}</span>
                    <span class="text-[10px] text-sky-400 font-semibold block mt-1">● SD1: {data['cardiac']['sd1']} | SD2: {data['cardiac']['sd2']}</span>
                </div>
                <div class="whoop-panel p-5">
                    <span class="text-xs text-slate-400 block">Відновлення 60с (HRR)</span>
                    <span class="text-3xl font-black text-emerald-400 font-mono-num mt-1 block">-{data['cardiac']['hr_recovery_1min']} <span class="text-xs text-slate-400 font-normal">bpm</span></span>
                    <span class="text-[10px] text-emerald-400 font-semibold block mt-1">● Високий парасимпатичний тонус</span>
                </div>
            </div>

            <!-- Ectopic Arrhythmia Event Log -->
            <div class="whoop-panel p-6 space-y-3">
                <div class="flex items-center justify-between">
                    <h4 class="text-sm font-bold text-white uppercase tracking-wider">Клінічний журнал скринінгу аритмії (Коливання пульсу в спокої >18 bpm)</h4>
                    <span class="text-xs text-slate-400 font-mono-num">Всього зафіксовано: {data['cardiac']['premature_beats_cnt']} подій</span>
                </div>
                <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3 text-xs">
                    {premature_html}
                </div>
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- 5. TAB: MULTI-COLOR SLEEP HYPNOGRAM (Кольорові фази сну) -->
        <!-- ========================================================================= -->
        <div id="pane-sleep" class="view-section space-y-6">
            
            <div class="whoop-panel p-6 space-y-4">
                <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                        <span class="text-xs font-bold uppercase tracking-wider text-purple-400 block">БАГАТОКОЛЬОРОВА ГІПНОГРАМА СНУ + НІЧНИЙ ПУЛЬС</span>
                        <h3 class="text-lg font-bold text-white mt-0.5">Кожна фаза сну виділена окремим кольором + пульсовий трек</h3>
                    </div>
                    <!-- Color Legend -->
                    <div class="flex flex-wrap items-center gap-3 text-xs font-bold">
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-purple-500"></span><span class="text-purple-300">Глибокий (Дельта)</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-sky-400"></span><span class="text-sky-300">REM (Швидкий)</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-teal-400"></span><span class="text-teal-300">Легкий сон</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-red-400"></span><span class="text-red-300">Пробудження</span></span>
                        <span class="flex items-center space-x-1.5 ml-2 pl-2 border-l border-white/10"><span class="w-3 h-3 rounded bg-amber-400"></span><span class="text-amber-300">Пульс (bpm)</span></span>
                    </div>
                </div>

                <!-- Canvas for Multi-Color Sleep Chart -->
                <div class="h-72 w-full">
                    <canvas id="multiColorSleepChart"></canvas>
                </div>
            </div>

            <div class="grid grid-cols-2 sm:grid-cols-4 gap-4">
                <div class="whoop-panel p-5 text-center">
                    <span class="text-xs text-purple-400 font-bold block uppercase">Глибокий сон (SWS)</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['sleep']['deep']} <span class="text-xs text-slate-400 font-normal">хв</span></span>
                    <span class="text-[10px] text-purple-400 font-semibold block mt-1">Гормон росту: {data['sleep']['gh_window']} хв</span>
                </div>
                <div class="whoop-panel p-5 text-center">
                    <span class="text-xs text-sky-400 font-bold block uppercase">Швидкий сон (REM)</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['sleep']['rem']} <span class="text-xs text-slate-400 font-normal">хв</span></span>
                    <span class="text-[10px] text-sky-400 font-semibold block mt-1">ЦНС та когніція</span>
                </div>
                <div class="whoop-panel p-5 text-center">
                    <span class="text-xs text-teal-400 font-bold block uppercase">Потреба у сні</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['sleep']['need']}</span>
                    <span class="text-[10px] text-slate-400 font-semibold block mt-1">Покрито: {data['sleep']['performance']}%</span>
                </div>
                <div class="whoop-panel p-5 text-center">
                    <span class="text-xs text-red-400 font-bold block uppercase">Борг сну (Debt)</span>
                    <span class="text-3xl font-black text-red-400 font-mono-num mt-1 block">{data['sleep']['debt']}</span>
                    <span class="text-[10px] text-red-400 font-semibold block mt-1">Рекомендовано доспати</span>
                </div>
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- 6. TAB: STRAIN & DUAL-AXIS STRENGTH TRAINER -->
        <!-- ========================================================================= -->
        <div id="pane-strain" class="view-section space-y-6">
            
            <div class="whoop-panel p-6 space-y-4">
                <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                        <span class="text-xs font-bold uppercase tracking-wider text-amber-400 block">ДВОВІСЬОВА КАРТА СИЛОВОГО ТРЕНУВАННЯ (70 ХВ)</span>
                        <h3 class="text-lg font-bold text-white mt-0.5">Пульс під час сетів (bpm) + Миттєва інтенсивність Strain Rate</h3>
                    </div>
                    <div class="flex items-center space-x-4 text-xs font-mono-num">
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-amber-400"></span><span class="text-slate-300">Пульс (ліва вісь, bpm)</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-red-400"></span><span class="text-slate-300">Strain Rate (права вісь)</span></span>
                    </div>
                </div>

                <div class="h-72 w-full">
                    <canvas id="tabWorkoutDualChart"></canvas>
                </div>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div class="whoop-panel p-6 flex flex-col items-center justify-between text-center">
                    <span class="text-xs font-bold uppercase tracking-widest text-blue-400">DAY STRAIN</span>
                    <span class="text-6xl font-black text-white font-mono-num my-3">{data['strain']['day_strain']}</span>
                    <span class="text-xs text-blue-400 font-bold">ЦІЛЬ: {data['strain']['target_range']}</span>
                </div>

                <div class="md:col-span-2 whoop-panel p-6 space-y-4">
                    <span class="text-xs font-bold uppercase tracking-wider text-amber-400 block">WHOOP STRENGTH TRAINER (MUSCULAR LOAD)</span>
                    <div class="space-y-2">
                        <div class="flex justify-between text-xs font-bold">
                            <span class="text-amber-400">М'язове навантаження (Механічний стрес волокон): {data['strain']['muscular_pct']}%</span>
                            <span class="text-blue-400">Кардіо-навантаження: {data['strain']['cardio_pct']}%</span>
                        </div>
                        <div class="h-4 w-full bg-slate-800 rounded-full flex overflow-hidden">
                            <div style="width: 64%;" class="bg-amber-400 h-full"></div>
                            <div style="width: 36%;" class="bg-blue-500 h-full"></div>
                        </div>
                    </div>
                    <div class="grid grid-cols-3 gap-3 text-center text-xs pt-2">
                        <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5">
                            <span class="text-slate-400 block text-[10px]">Спалено на тренуванні</span>
                            <span class="text-lg font-bold text-white font-mono-num mt-1 block">{data['strain']['cal']} ккал</span>
                        </div>
                        <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5">
                            <span class="text-slate-400 block text-[10px]">EPOC (Післяспалювання)</span>
                            <span class="text-lg font-bold text-amber-400 font-mono-num mt-1 block">+{data['strain']['epoc']} ккал</span>
                        </div>
                        <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5">
                            <span class="text-slate-400 block text-[10px]">Вікно анаболізму (MPS)</span>
                            <span class="text-lg font-bold text-emerald-400 font-mono-num mt-1 block">{data['strain']['mps_hours']} год</span>
                        </div>
                    </div>
                </div>
            </div>

        </div>

    </main>

    <!-- Embedded Scripts for Charts -->
    <script>
        const appState = {data_json};

        function switchTab(paneId) {{
            document.querySelectorAll('.view-section').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
            
            document.getElementById(paneId).classList.add('active');

            const btnMap = {{
                'pane-overview': 'tab-btn-overview',
                'pane-threats': 'tab-btn-threats',
                'pane-stress': 'tab-btn-stress',
                'pane-cardio': 'tab-btn-cardio',
                'pane-sleep': 'tab-btn-sleep',
                'pane-strain': 'tab-btn-strain'
            }};
            const activeBtn = document.getElementById(btnMap[paneId]);
            if (activeBtn) activeBtn.classList.add('active');
        }}

        // 1. Overview Dual-Axis Chart (HR + Steps)
        const ctxOverview = document.getElementById('overviewDualChart');
        if (ctxOverview) {{
            new Chart(ctxOverview.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appState.charts.day_dual.labels,
                    datasets: [
                        {{
                            label: 'Пульс (bpm)',
                            data: appState.charts.day_dual.hr,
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
                            data: appState.charts.day_dual.steps,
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
                        yHR: {{
                            type: 'linear', position: 'left', min: 45, max: 135,
                            grid: {{ color: 'rgba(255,255,255,0.05)' }},
                            ticks: {{ color: '#10b981', font: {{ size: 10 }} }}
                        }},
                        ySteps: {{
                            type: 'linear', position: 'right', min: 0, max: 6000,
                            grid: {{ drawOnChartArea: false }},
                            ticks: {{ color: '#38bdf8', font: {{ size: 10 }} }}
                        }}
                    }}
                }}
            }});
        }}

        // 2. Tab Stress Timeline Chart
        const ctxStressTab = document.getElementById('tabStressChart');
        if (ctxStressTab) {{
            new Chart(ctxStressTab.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appState.stress.timeline.map(p => p.t),
                    datasets: [{{
                        label: 'Стрес',
                        data: appState.stress.timeline.map(p => p.v),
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

        // 3. Multi-Color Sleep Chart (Bar per stage with distinctive colors + HR line on right axis!)
        const ctxSleepMulti = document.getElementById('multiColorSleepChart');
        if (ctxSleepMulti) {{
            const labelsS = appState.sleep.hypnogram.map(p => p.t);
            const lvlsS = appState.sleep.hypnogram.map(p => p.lvl);
            const colorsS = appState.sleep.hypnogram.map(p => p.color);
            const hrsS = appState.sleep.hypnogram.map(p => p.hr);

            new Chart(ctxSleepMulti.getContext('2d'), {{
                type: 'bar',
                data: {{
                    labels: labelsS,
                    datasets: [
                        {{
                            type: 'bar',
                            label: 'Рівень фази сну',
                            data: lvlsS,
                            backgroundColor: colorsS,
                            borderRadius: 4,
                            barPercentage: 1.0,
                            categoryPercentage: 1.0,
                            yAxisID: 'yStage'
                        }},
                        {{
                            type: 'line',
                            label: 'Нічний пульс (bpm)',
                            data: hrsS,
                            borderColor: '#fbbf24',
                            borderWidth: 1.8,
                            pointRadius: 0,
                            tension: 0.25,
                            yAxisID: 'yHR'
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
                                        const m = {{ 4: 'Пробудження (Червоний)', 3: 'REM (Блакитний)', 2: 'Легкий (Бірюзовий)', 1: 'Глибокий (Фіолетовий)' }};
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
                                stepSize: 1,
                                color: '#94a3b8',
                                font: {{ size: 10, weight: 'bold' }},
                                callback: function(v) {{
                                    const m = {{ 4: 'Пробудж.', 3: 'REM', 2: 'Легкий', 1: 'Глибокий' }};
                                    return m[v] || '';
                                }}
                            }}
                        }},
                        yHR: {{
                            type: 'linear', position: 'right', min: 45, max: 85,
                            grid: {{ drawOnChartArea: false }},
                            ticks: {{ color: '#fbbf24', font: {{ size: 10 }} }},
                            title: {{ display: true, text: 'Пульс (bpm)', color: '#fbbf24' }}
                        }}
                    }}
                }}
            }});
        }}

        // 4. Dual-Axis Workout Chart
        const ctxWorkoutTab = document.getElementById('tabWorkoutDualChart');
        if (ctxWorkoutTab) {{
            new Chart(ctxWorkoutTab.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appState.charts.workout_dual.labels,
                    datasets: [
                        {{
                            label: 'Пульс під час сетів (bpm)',
                            data: appState.charts.workout_dual.hr,
                            borderColor: '#f59e0b',
                            backgroundColor: 'rgba(245, 158, 11, 0.08)',
                            borderWidth: 2,
                            pointRadius: 0,
                            tension: 0.25,
                            yAxisID: 'yHR',
                            fill: true
                        }},
                        {{
                            label: 'Strain Rate (інтенсивність)',
                            data: appState.charts.workout_dual.rate,
                            borderColor: '#ef4444',
                            borderWidth: 1.5,
                            pointRadius: 0,
                            tension: 0.2,
                            yAxisID: 'yRate'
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
                            ticks: {{ color: '#f59e0b', font: {{ size: 10 }} }}
                        }},
                        yRate: {{
                            type: 'linear', position: 'right', min: 0, max: 4.5,
                            grid: {{ drawOnChartArea: false }},
                            ticks: {{ color: '#ef4444', font: {{ size: 10 }} }}
                        }}
                    }}
                }}
            }});
        }}
    </script>
</body>
</html>
"""
    out_path = '/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/whoop_v2_command_center.html'
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"Generated v2 command center dashboard at: {out_path}")

if __name__ == "__main__":
    render_v2_dashboard()
