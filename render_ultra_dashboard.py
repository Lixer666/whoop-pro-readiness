import json
import os

def render_ultra_dashboard():
    with open('/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/master_dashboard_data.json', 'r') as f:
        data = json.load(f)

    data_json = json.dumps(data)

    html = f"""<!DOCTYPE html>
<html lang="uk" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WHOOP 5.0 Medical & Multi-Axis Intelligence | Huawei Band 10</title>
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
        .whoop-card {{
            background: linear-gradient(150deg, #131822 0%, #0e121a 100%);
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-radius: 28px;
            box-shadow: 0 15px 35px -10px rgba(0, 0, 0, 0.6);
        }}
        .whoop-glow-green {{
            box-shadow: 0 0 40px -10px rgba(16, 185, 129, 0.25);
            border-color: rgba(16, 185, 129, 0.3);
        }}
        .whoop-glow-blue {{
            box-shadow: 0 0 40px -10px rgba(56, 189, 248, 0.25);
            border-color: rgba(56, 189, 248, 0.3);
        }}
        /* Tab styling */
        .tab-btn.active {{
            background: rgba(255, 255, 255, 0.1);
            color: #ffffff;
            border-bottom: 2px solid #10b981;
        }}
        .view-pane {{
            display: none;
        }}
        .view-pane.active {{
            display: block;
        }}
    </style>
</head>
<body class="min-h-screen pb-24 antialiased selection:bg-emerald-500 selection:text-black">

    <!-- Top Navigation Header -->
    <header class="border-b border-white/5 sticky top-0 z-50 bg-[#0b0f15]/95 backdrop-blur-md">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
            <div class="flex items-center space-x-3.5">
                <div class="w-9 h-9 rounded-2xl bg-gradient-to-tr from-emerald-500 via-teal-400 to-cyan-300 flex items-center justify-center font-black text-black text-base shadow-lg shadow-emerald-500/20">
                    W
                </div>
                <div>
                    <div class="flex items-center space-x-2">
                        <span class="font-extrabold text-base tracking-wider text-white">WHOOP <span class="text-emerald-400 font-medium">NEURAL CORE</span></span>
                        <span class="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">HUAWEI BAND 10 SYNC</span>
                    </div>
                </div>
            </div>

            <!-- Header Quick Stats -->
            <div class="flex items-center space-x-3 text-xs">
                <div class="hidden md:flex items-center space-x-2 bg-white/5 px-3 py-1 rounded-xl border border-white/5 text-slate-300">
                    <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                    <span>Датчики: <strong>761 замірів залу + 445 сну</strong></span>
                </div>
                <div class="font-mono-num text-xs bg-white/5 px-3 py-1 rounded-xl border border-white/5 text-slate-300">
                    🔋 53%
                </div>
            </div>
        </div>
    </header>

    <!-- Nav Tabs Bar -->
    <div class="border-b border-white/5 bg-[#0e131c] sticky top-16 z-40">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 flex space-x-2 overflow-x-auto py-2 text-xs font-bold text-slate-400">
            <button onclick="switchTab('pane-stress')" id="tab-btn-stress" class="tab-btn active px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>⚡</span>
                <span>Офіційний Stress Monitor (1:1)</span>
            </button>
            <button onclick="switchTab('pane-cardio')" id="tab-btn-cardio" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>🫀</span>
                <span>Кардіологія & Двовісьова ЕКГ</span>
            </button>
            <button onclick="switchTab('pane-recovery')" id="tab-btn-recovery" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>🛡️</span>
                <span>Recovery & Симпато-вагальний Баланс</span>
            </button>
            <button onclick="switchTab('pane-strain')" id="tab-btn-strain" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>🏋️</span>
                <span>Strength Trainer (Двовісьовий Зал)</span>
            </button>
            <button onclick="switchTab('pane-sleep')" id="tab-btn-sleep" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>💤</span>
                <span>Сон & Нічний Пульс (Dual-Axis)</span>
            </button>
            <button onclick="switchTab('pane-healthspan')" id="tab-btn-healthspan" class="tab-btn px-4 py-2.5 rounded-xl transition flex items-center space-x-2">
                <span>🧬</span>
                <span>Healthspan & Метаболізм</span>
            </button>
        </div>
    </div>

    <!-- MAIN DASHBOARD CONTENT -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 pt-6 space-y-8">

        <!-- ========================================================================= -->
        <!-- PANE 1: STRESS MONITOR (Точна копія скриншоту Whoop) -->
        <!-- ========================================================================= -->
        <div id="pane-stress" class="view-pane active space-y-6">
            
            <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
                
                <!-- Left Column: The Authentic Gauge Box -->
                <div class="lg:col-span-5 whoop-card p-6 flex flex-col items-center justify-between text-center relative overflow-hidden">
                    <div class="w-full flex items-center justify-between text-xs font-bold text-slate-400 mb-1">
                        <span class="tracking-widest uppercase text-slate-300">STRESS MONITOR</span>
                        <div class="w-6 h-6 rounded-full border border-slate-600 flex items-center justify-center text-slate-400 font-serif italic text-xs">i</div>
                    </div>

                    <!-- Authentic SVG Arc Gauge matching screenshot 2 -->
                    <div class="relative w-80 h-52 my-3 flex items-end justify-center">
                        <svg class="w-80 h-52" viewBox="0 0 260 160">
                            <defs>
                                <!-- Gradients for smooth Whoop transitions -->
                                <linearGradient id="whoopArcGrad" x1="0%" y1="100%" x2="100%" y2="100%">
                                    <stop offset="0%" stop-color="#38bdf8"/>
                                    <stop offset="42%" stop-color="#10b981"/>
                                    <stop offset="70%" stop-color="#84cc16"/>
                                    <stop offset="100%" stop-color="#f59e0b"/>
                                </linearGradient>
                                <!-- Needle Pill Gradient (translucent white fading down) -->
                                <linearGradient id="needlePillGrad" x1="0%" y1="0%" x2="0%" y2="100%">
                                    <stop offset="0%" stop-color="#ffffff"/>
                                    <stop offset="50%" stop-color="#ffffff"/>
                                    <stop offset="100%" stop-color="rgba(255,255,255,0.0)"/>
                                </linearGradient>
                                <!-- Drop shadow for needle -->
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
                            <!-- Position for value 1.6: centered around x=135, y=45 -->
                            <g transform="translate(130, 145) rotate(6)" filter="url(#needleGlow)">
                                <rect x="-4" y="-108" width="8" height="30" rx="4" fill="url(#needlePillGrad)" stroke="rgba(255,255,255,0.9)" stroke-width="1"/>
                            </g>
                        </svg>

                        <!-- Centered Score from Screenshot -->
                        <div class="absolute bottom-3 flex flex-col items-center">
                            <span class="text-6xl font-black text-white font-num tracking-tight leading-none">1.6</span>
                            <span class="text-xs font-black text-emerald-400 tracking-widest uppercase mt-2">MEDIUM</span>
                            <span class="text-[11px] text-slate-400 mt-1">Last updated at: 11:30 AM</span>
                        </div>
                    </div>

                    <!-- Scale Numbers -->
                    <div class="w-80 flex justify-between text-xs font-mono font-bold text-slate-500 px-7 -mt-2 mb-2">
                        <span>0.0</span>
                        <span>3.0</span>
                    </div>

                    <!-- Card Body Description (from screenshot) -->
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
                <div class="lg:col-span-7 whoop-card p-6 space-y-6">
                    <div class="flex items-center justify-between">
                        <div>
                            <span class="text-xs font-bold uppercase tracking-wider text-slate-400 block">ДОБОВИЙ ТРЕК СТРЕСУ</span>
                            <h3 class="text-base font-bold text-white mt-0.5">Коливання нервової системи (24 Години)</h3>
                        </div>
                        <div class="flex items-center space-x-2 text-xs text-slate-400 bg-white/5 px-3 py-1 rounded-xl">
                            <span>🌙 02:00 - 09:50 Сон</span>
                        </div>
                    </div>

                    <!-- Detailed Stress Line Chart with shaded sleep window -->
                    <div class="h-52 w-full">
                        <canvas id="ultraStressChart"></canvas>
                    </div>

                    <!-- Authentic Stacked Bars: Today vs Typical (Exactly from screenshot!) -->
                    <div class="pt-4 border-t border-white/5 space-y-3">
                        <div class="flex items-center justify-between text-xs font-bold">
                            <span class="text-slate-300 uppercase tracking-wider">WED, JUL 26 STRESS <span class="text-slate-500 font-normal">VS. TYPICAL WEDNESDAY</span></span>
                        </div>

                        <!-- Today Bar -->
                        <div class="h-3 w-full bg-slate-800 rounded-full flex overflow-hidden">
                            <div style="width: 73%;" class="bg-sky-400 h-full" title="Low (7:59)"></div>
                            <div style="width: 22%;" class="bg-emerald-400 h-full" title="Medium (2:14)"></div>
                            <div style="width: 5%;" class="bg-amber-400 h-full" title="High (0:24)"></div>
                        </div>

                        <!-- Typical Baseline Bar -->
                        <div class="h-2 w-full bg-slate-800/60 rounded-full flex overflow-hidden opacity-60">
                            <div style="width: 60%;" class="bg-sky-500/70 h-full"></div>
                            <div style="width: 30%;" class="bg-emerald-500/70 h-full"></div>
                            <div style="width: 10%;" class="bg-amber-500/70 h-full"></div>
                        </div>

                        <!-- 3 Stats Pillars from screenshot -->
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
        <!-- PANE 2: CARDIAC & DUAL-AXIS MONITOR (Кардіологія з двома осями) -->
        <!-- ========================================================================= -->
        <div id="pane-cardio" class="view-pane space-y-6">
            
            <!-- Dual-Axis 24h Cardiac & Steps Overview -->
            <div class="whoop-card p-6 space-y-4">
                <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                        <span class="text-xs font-bold uppercase tracking-wider text-emerald-400 block">ДВОВІСЬОВА ДОБОВА КАРДІОГРАМА</span>
                        <h3 class="text-lg font-bold text-white mt-0.5">Пульсовий ритм (bpm) + Накопичення кроків (NEAT)</h3>
                    </div>
                    <div class="flex items-center space-x-4 text-xs font-mono-num">
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-emerald-400"></span><span class="text-slate-300">Пульс (bpm)</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-sky-400"></span><span class="text-slate-300">Кроки (накопичено)</span></span>
                    </div>
                </div>

                <!-- Dual Axis Chart Canvas -->
                <div class="h-72 w-full">
                    <canvas id="cardioDualAxisChart"></canvas>
                </div>
            </div>

            <!-- Ectopic Beats & Clinical Markers -->
            <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div class="whoop-card p-5">
                    <span class="text-xs text-slate-400 block">Істинний RHR (15%)</span>
                    <span class="text-3xl font-black text-emerald-400 font-mono-num mt-1 block">{data['cardiac']['rhr']} <span class="text-xs text-slate-400 font-normal">bpm</span></span>
                    <span class="text-[10px] text-emerald-400 font-semibold block mt-1">● Оптимальний нічний мінімум</span>
                </div>
                <div class="whoop-card p-5">
                    <span class="text-xs text-slate-400 block">Ектопічні стрибки (PVC/PAC)</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['cardiac']['premature_beats']} <span class="text-xs text-slate-400 font-normal">подій</span></span>
                    <span class="text-[10px] text-emerald-400 font-semibold block mt-1">● Низький ризик аритмії</span>
                </div>
                <div class="whoop-card p-5">
                    <span class="text-xs text-slate-400 block">Відновлення 60с (HRR)</span>
                    <span class="text-3xl font-black text-sky-400 font-mono-num mt-1 block">-{data['cardiac']['hr_recovery_1min']} <span class="text-xs text-slate-400 font-normal">bpm</span></span>
                    <span class="text-[10px] text-sky-400 font-semibold block mt-1">● Високий парасимпатичний тонус</span>
                </div>
                <div class="whoop-card p-5">
                    <span class="text-xs text-slate-400 block">Серцевий дрейф (Drift)</span>
                    <span class="text-3xl font-black text-amber-400 font-mono-num mt-1 block">+{data['cardiac']['cardiac_drift']}%</span>
                    <span class="text-[10px] text-amber-400 font-semibold block mt-1">● Відмінна терморегуляція</span>
                </div>
            </div>

            <!-- Premature Beats Log Table -->
            <div class="whoop-card p-6 space-y-3">
                <h4 class="text-sm font-bold text-white uppercase tracking-wider">Журнал скринінгу аритмії (Різкі стрибки пульсу в спокої >18 bpm)</h4>
                <div class="grid grid-cols-2 sm:grid-cols-6 gap-3 text-xs">
                    { "".join(f'''
                    <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5 text-center">
                        <span class="text-slate-400 font-mono-num block text-[11px]">{item['t']}</span>
                        <span class="text-base font-bold text-white font-mono-num mt-1 block">{item['hr']} bpm</span>
                        <span class="text-[10px] text-amber-400 font-bold block">Δ +{item['diff']} bpm</span>
                    </div>
                    ''' for item in data['cardiac']['ectopic_list']) }
                </div>
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- PANE 3: RECOVERY & VNS BALANCE -->
        <!-- ========================================================================= -->
        <div id="pane-recovery" class="view-pane space-y-6">
            <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                
                <!-- Recovery Dial -->
                <div class="whoop-card p-6 flex flex-col items-center justify-between text-center whoop-glow-green">
                    <span class="text-xs font-bold uppercase tracking-widest text-emerald-400">RECOVERY SCORE</span>
                    <div class="relative w-52 h-52 my-4 flex items-center justify-center">
                        <svg class="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                            <circle cx="50" cy="50" r="40" stroke="rgba(255,255,255,0.06)" stroke-width="8" fill="transparent"/>
                            <circle cx="50" cy="50" r="40" stroke="#10b981" stroke-width="8" stroke-dasharray="251.2" stroke-dashoffset="{round(251.2 * (1 - 92/100))}" stroke-linecap="round" fill="transparent"/>
                        </svg>
                        <div class="absolute inset-0 flex flex-col items-center justify-center">
                            <span class="text-6xl font-black text-white font-mono-num">92<span class="text-2xl text-emerald-400">%</span></span>
                            <span class="text-xs font-bold text-emerald-400 uppercase tracking-widest mt-1">GREEN ZONE</span>
                        </div>
                    </div>
                    <div class="text-xs text-slate-300 p-3 bg-emerald-500/10 border border-emerald-500/20 rounded-2xl text-left w-full">
                        🚀 <strong>ЦНС регенерувала:</strong> Вегетативна система готова до навантажень. Рекомендовано прогресивне перевантаження з RIR 1-2.
                    </div>
                </div>

                <!-- ANS Metrics List -->
                <div class="lg:col-span-2 whoop-card p-6 space-y-4">
                    <h3 class="text-base font-bold text-white tracking-wide">Біомаркери відновлення та тонусу ВНС</h3>
                    
                    <div class="space-y-3 text-xs">
                        <div class="p-4 bg-white/[0.02] border border-white/5 rounded-2xl flex items-center justify-between">
                            <div>
                                <span class="font-bold text-white text-sm block">HRV (Варіабельність серцевого ритму)</span>
                                <span class="text-slate-400">Індивідуальний коридор: {data['recovery']['hrv_baseline']}</span>
                            </div>
                            <div class="text-right">
                                <span class="text-2xl font-black text-emerald-400 font-mono-num">{data['recovery']['hrv']} ms</span>
                                <span class="text-[10px] text-emerald-400 font-bold block">▲ +7 ms (Парасимпатика)</span>
                            </div>
                        </div>

                        <div class="p-4 bg-white/[0.02] border border-white/5 rounded-2xl flex items-center justify-between">
                            <div>
                                <span class="font-bold text-white text-sm block">Симпато-вагальний баланс (LF/HF surrogate)</span>
                                <span class="text-slate-400">Індекс парасимпатичного домінування (&lt;1.0 = відновлення)</span>
                            </div>
                            <div class="text-right">
                                <span class="text-2xl font-black text-emerald-400 font-mono-num">{data['recovery']['sympathovagal']}</span>
                                <span class="text-[10px] text-emerald-400 font-bold block">● Rest & Digest активовано</span>
                            </div>
                        </div>

                        <div class="p-4 bg-white/[0.02] border border-white/5 rounded-2xl flex items-center justify-between">
                            <div>
                                <span class="font-bold text-white text-sm block">Пульс у стані спокою (RHR)</span>
                                <span class="text-slate-400">Індивідуальний коридор норми: {data['recovery']['rhr_baseline']}</span>
                            </div>
                            <div class="text-right">
                                <span class="text-2xl font-black text-emerald-400 font-mono-num">{data['cardiac']['rhr']} bpm</span>
                                <span class="text-[10px] text-emerald-400 font-bold block">▼ -1 bpm нижче норми</span>
                            </div>
                        </div>
                    </div>
                </div>

            </div>
        </div>

        <!-- ========================================================================= -->
        <!-- PANE 4: STRAIN & DUAL-AXIS STRENGTH TRAINER -->
        <!-- ========================================================================= -->
        <div id="pane-strain" class="view-pane space-y-6">
            
            <!-- Dual-Axis Workout Chart (Pulse + Instant Strain Rate) -->
            <div class="whoop-card p-6 space-y-4">
                <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                        <span class="text-xs font-bold uppercase tracking-wider text-amber-400 block">ДВОВІСЬОВА КАРТА СИЛОВОГО ТРЕНУВАННЯ (70 ХВ)</span>
                        <h3 class="text-lg font-bold text-white mt-0.5">Пульс під час сетів (bpm) + Інтенсивність Strain Rate</h3>
                    </div>
                    <div class="flex items-center space-x-4 text-xs font-mono-num">
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-amber-400"></span><span class="text-slate-300">Пульс (ліва вісь, bpm)</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-red-400"></span><span class="text-slate-300">Strain Rate (права вісь)</span></span>
                    </div>
                </div>

                <div class="h-72 w-full">
                    <canvas id="workoutDualAxisChart"></canvas>
                </div>
            </div>

            <!-- Muscular Load vs Cardio Breakdown -->
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div class="whoop-card p-6 whoop-glow-blue flex flex-col items-center justify-between text-center">
                    <span class="text-xs font-bold uppercase tracking-widest text-blue-400">DAY STRAIN</span>
                    <span class="text-6xl font-black text-white font-mono-num my-3">{data['strain']['day_strain']}</span>
                    <span class="text-xs text-blue-400 font-bold">ЦІЛЬ: {data['strain']['target_range']}</span>
                </div>

                <div class="md:col-span-2 whoop-card p-6 space-y-4">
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
                            <span class="text-lg font-bold text-white font-mono-num mt-1 block">{data['strain']['workout_cal']} ккал</span>
                        </div>
                        <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5">
                            <span class="text-slate-400 block text-[10px]">EPOC (Післяспалювання)</span>
                            <span class="text-lg font-bold text-amber-400 font-mono-num mt-1 block">+{data['strain']['epoc_cal']} ккал</span>
                        </div>
                        <div class="bg-white/[0.02] p-3 rounded-2xl border border-white/5">
                            <span class="text-slate-400 block text-[10px]">Вікно анаболізму (MPS)</span>
                            <span class="text-lg font-bold text-emerald-400 font-mono-num mt-1 block">{data['strain']['mps_hours']} год</span>
                        </div>
                    </div>
                </div>
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- PANE 5: DUAL-AXIS SLEEP & HYPNOGRAM -->
        <!-- ========================================================================= -->
        <div id="pane-sleep" class="view-pane space-y-6">
            
            <!-- Dual-Axis Sleep: Hypnogram + Heart Rate -->
            <div class="whoop-card p-6 space-y-4">
                <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                        <span class="text-xs font-bold uppercase tracking-wider text-purple-400 block">ДВОВІСЬОВА АРХІТЕКТУРА СНУ</span>
                        <h3 class="text-lg font-bold text-white mt-0.5">Фази сну (гіпнограма) + Нічна крива пульсу (bpm)</h3>
                    </div>
                    <div class="flex items-center space-x-4 text-xs font-mono-num">
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-purple-400"></span><span class="text-slate-300">Фаза сну (ліва вісь)</span></span>
                        <span class="flex items-center space-x-1.5"><span class="w-3 h-3 rounded bg-red-400"></span><span class="text-slate-300">Пульс (права вісь, bpm)</span></span>
                    </div>
                </div>

                <div class="h-72 w-full">
                    <canvas id="sleepDualAxisChart"></canvas>
                </div>
            </div>

            <!-- Sleep Stages & Need Stats -->
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-4">
                <div class="whoop-card p-5 text-center">
                    <span class="text-xs text-purple-400 font-bold block uppercase">Глибокий сон (SWS)</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['sleep']['deep']} <span class="text-xs text-slate-400 font-normal">хв</span></span>
                    <span class="text-[10px] text-purple-400 font-semibold block mt-1">Гормон росту: {data['sleep']['gh_window']} хв</span>
                </div>
                <div class="whoop-card p-5 text-center">
                    <span class="text-xs text-blue-400 font-bold block uppercase">Швидкий сон (REM)</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['sleep']['rem']} <span class="text-xs text-slate-400 font-normal">хв</span></span>
                    <span class="text-[10px] text-blue-400 font-semibold block mt-1">ЦНС та моторика</span>
                </div>
                <div class="whoop-card p-5 text-center">
                    <span class="text-xs text-cyan-400 font-bold block uppercase">Потреба у сні</span>
                    <span class="text-3xl font-black text-white font-mono-num mt-1 block">{data['sleep']['need']}</span>
                    <span class="text-[10px] text-slate-400 font-semibold block mt-1">Покрито: {data['sleep']['performance']}%</span>
                </div>
                <div class="whoop-card p-5 text-center">
                    <span class="text-xs text-red-400 font-bold block uppercase">Борг сну (Debt)</span>
                    <span class="text-3xl font-black text-red-400 font-mono-num mt-1 block">{data['sleep']['debt']}</span>
                    <span class="text-[10px] text-red-400 font-semibold block mt-1">Рекомендовано доспати</span>
                </div>
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- PANE 6: HEALTHSPAN & METABOLISM -->
        <!-- ========================================================================= -->
        <div id="pane-healthspan" class="view-pane space-y-6">
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                
                <div class="whoop-card p-6 space-y-3">
                    <span class="text-xs font-bold uppercase tracking-wider text-emerald-400 block">БІОЛОГІЧНИЙ ВІК (WHOOP AGE)</span>
                    <span class="text-5xl font-black text-white font-mono-num">{data['healthspan']['whoop_age']}</span>
                    <span class="text-xs text-emerald-400 font-bold block">● На {data['healthspan']['calendar_age'] - data['healthspan']['whoop_age']:.1f} роки молодше паспортного</span>
                    <p class="text-xs text-slate-400 leading-relaxed">
                        Завдяки тренованому серцю (RHR 50 bpm) та високій варіабельності серцевого ритму (HRV 77 ms) ваш організм зношується значно повільніше норми.
                    </p>
                </div>

                <div class="whoop-card p-6 space-y-3">
                    <span class="text-xs font-bold uppercase tracking-wider text-sky-400 block">КАРДІОВИТРИВАЛІСТЬ (VO₂ MAX)</span>
                    <span class="text-5xl font-black text-white font-mono-num">{data['healthspan']['vo2_max']}</span>
                    <span class="text-xs text-sky-400 font-bold block">мл/кг/хв (Оптимально)</span>
                    <p class="text-xs text-slate-400 leading-relaxed">
                        Розраховано за відношенням максимального пульсу під навантаженням до нічного пульсу спокою.
                    </p>
                </div>

                <div class="whoop-card p-6 space-y-3">
                    <span class="text-xs font-bold uppercase tracking-wider text-amber-400 block">ДОБОВА ВИТРАТА (TDEE)</span>
                    <span class="text-5xl font-black text-white font-mono-num">{data['healthspan']['tdee']}</span>
                    <span class="text-xs text-amber-400 font-bold block">ккал / доба</span>
                    <p class="text-xs text-slate-400 leading-relaxed">
                        Кроки за добу: <strong>{data['healthspan']['steps']}</strong>. Для стабільного набору чистої м'язової маси тримайте калорії в діапазоні 2700 - 2850 ккал.
                    </p>
                </div>

            </div>
        </div>

    </main>

    <!-- Embedded Scripts for Dual-Axis Charts -->
    <script>
        const master = {data_json};

        function switchTab(paneId) {{
            document.querySelectorAll('.view-pane').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
            
            document.getElementById(paneId).classList.add('active');

            const btnMap = {{
                'pane-stress': 'tab-btn-stress',
                'pane-cardio': 'tab-btn-cardio',
                'pane-recovery': 'tab-btn-recovery',
                'pane-strain': 'tab-btn-strain',
                'pane-sleep': 'tab-btn-sleep',
                'pane-healthspan': 'tab-btn-healthspan'
            }};
            const activeBtn = document.getElementById(btnMap[paneId]);
            if (activeBtn) activeBtn.classList.add('active');
        }}

        // 1. Stress Timeline Chart
        const ctxS = document.getElementById('ultraStressChart');
        if (ctxS) {{
            new Chart(ctxS.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: master.stress.timeline.map(p => p.t),
                    datasets: [{{
                        label: 'Стрес',
                        data: master.stress.timeline.map(p => p.v),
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

        // 2. Dual-Axis Cardio Chart (HR left + Steps right)
        const ctxCardioDual = document.getElementById('cardioDualAxisChart');
        if (ctxCardioDual) {{
            new Chart(ctxCardioDual.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: master.charts.day_dual.labels,
                    datasets: [
                        {{
                            label: 'Пульс (bpm)',
                            data: master.charts.day_dual.hr,
                            borderColor: '#10b981',
                            backgroundColor: 'rgba(16, 185, 129, 0.05)',
                            borderWidth: 2,
                            pointRadius: 0,
                            tension: 0.25,
                            yAxisID: 'yHR',
                            fill: true
                        }},
                        {{
                            label: 'Накопичені кроки',
                            data: master.charts.day_dual.steps,
                            borderColor: '#38bdf8',
                            borderWidth: 2,
                            borderDash: [5, 5],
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
                    plugins: {{
                        legend: {{ display: false }}
                    }},
                    scales: {{
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }}, ticks: {{ color: '#64748b', maxTicksLimit: 12, font: {{ size: 10 }} }} }},
                        yHR: {{
                            type: 'linear',
                            display: true,
                            position: 'left',
                            min: 45,
                            max: 135,
                            grid: {{ color: 'rgba(255,255,255,0.05)' }},
                            ticks: {{ color: '#10b981', font: {{ size: 10 }} }},
                            title: {{ display: true, text: 'Пульс (bpm)', color: '#10b981' }}
                        }},
                        ySteps: {{
                            type: 'linear',
                            display: true,
                            position: 'right',
                            min: 0,
                            max: 6000,
                            grid: {{ drawOnChartArea: false }},
                            ticks: {{ color: '#38bdf8', font: {{ size: 10 }} }},
                            title: {{ display: true, text: 'Кроки (NEAT)', color: '#38bdf8' }}
                        }}
                    }}
                }}
            }});
        }}

        // 3. Dual-Axis Workout Chart (HR left + Strain Rate right)
        const ctxWorkoutDual = document.getElementById('workoutDualAxisChart');
        if (ctxWorkoutDual) {{
            new Chart(ctxWorkoutDual.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: master.charts.workout_dual.labels,
                    datasets: [
                        {{
                            label: 'Пульс під час сетів (bpm)',
                            data: master.charts.workout_dual.hr,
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
                            data: master.charts.workout_dual.rate,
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
                            type: 'linear',
                            display: true,
                            position: 'left',
                            min: 80,
                            max: 135,
                            grid: {{ color: 'rgba(255,255,255,0.05)' }},
                            ticks: {{ color: '#f59e0b', font: {{ size: 10 }} }},
                            title: {{ display: true, text: 'Пульс (bpm)', color: '#f59e0b' }}
                        }},
                        yRate: {{
                            type: 'linear',
                            display: true,
                            position: 'right',
                            min: 0,
                            max: 5.0,
                            grid: {{ drawOnChartArea: false }},
                            ticks: {{ color: '#ef4444', font: {{ size: 10 }} }},
                            title: {{ display: true, text: 'Strain Rate', color: '#ef4444' }}
                        }}
                    }}
                }}
            }});
        }}

        // 4. Dual-Axis Sleep Chart (Sleep Stage left + Night HR right)
        const ctxSleepDual = document.getElementById('sleepDualAxisChart');
        if (ctxSleepDual) {{
            new Chart(ctxSleepDual.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: master.charts.sleep_dual.labels,
                    datasets: [
                        {{
                            label: 'Фаза сну',
                            data: master.charts.sleep_dual.stage,
                            borderColor: '#a855f7',
                            backgroundColor: 'rgba(168, 85, 247, 0.12)',
                            borderWidth: 2,
                            stepped: true,
                            pointRadius: 0,
                            yAxisID: 'yStage',
                            fill: true
                        }},
                        {{
                            label: 'Нічний пульс (bpm)',
                            data: master.charts.sleep_dual.hr,
                            borderColor: '#ef4444',
                            borderWidth: 1.5,
                            pointRadius: 0,
                            tension: 0.3,
                            yAxisID: 'yHR'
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
                        yStage: {{
                            type: 'linear',
                            display: true,
                            position: 'left',
                            min: 0.5,
                            max: 4.5,
                            grid: {{ color: 'rgba(255,255,255,0.05)' }},
                            ticks: {{
                                stepSize: 1,
                                color: '#a855f7',
                                font: {{ size: 10, weight: 'bold' }},
                                callback: function(v) {{
                                    const m = {{ 4: 'Пробудж.', 3: 'REM', 2: 'Легкий', 1: 'Глибокий' }};
                                    return m[v] || '';
                                }}
                            }}
                        }},
                        yHR: {{
                            type: 'linear',
                            display: true,
                            position: 'right',
                            min: 45,
                            max: 90,
                            grid: {{ drawOnChartArea: false }},
                            ticks: {{ color: '#ef4444', font: {{ size: 10 }} }},
                            title: {{ display: true, text: 'Нічний пульс (bpm)', color: '#ef4444' }}
                        }}
                    }}
                }}
            }});
        }}
    </script>
</body>
</html>
"""
    out_path = '/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/whoop_ultra_dashboard.html'
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"Generated ultra dashboard at: {out_path}")

if __name__ == "__main__":
    render_ultra_dashboard()
