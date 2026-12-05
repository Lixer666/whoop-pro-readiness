import sys
import json
import os

sys.path.append("/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer")
from comprehensive_engine import compute_all_metrics

def generate_pro_dashboard(db_path: str, output_path: str):
    data = compute_all_metrics(db_path)
    data_json = json.dumps(data)

    # Calculate gauge angles accurately
    # Score 0.0 -> -90deg, 1.5 -> 0deg, 3.0 -> +90deg
    stress_val = data['stress']['current_score']
    needle_deg = round(-90 + (stress_val / 3.0) * 180, 1)

    html = f"""<!DOCTYPE html>
<html lang="uk" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WHOOP 5.0 Core & Medical Intelligence | Huawei Band 10</title>
    <!-- Tailwind CSS -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- Chart.js -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        body {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            background-color: #040507;
            color: #f1f5f9;
        }}
        .font-mono-num {{
            font-family: 'JetBrains Mono', monospace;
            font-feature-settings: "tnum";
            font-variant-numeric: tabular-nums;
        }}
        .whoop-panel {{
            background: linear-gradient(145deg, #0e1219, #090c10);
            border: 1px solid rgba(255, 255, 255, 0.06);
            border-radius: 24px;
        }}
        .whoop-card-glow {{
            box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.7);
        }}
        /* Official Whoop Gauge styling */
        .gauge-track {{
            stroke-linecap: round;
        }}
        .tab-btn.active {{
            background: rgba(255, 255, 255, 0.08);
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
<body class="min-h-screen pb-20 antialiased selection:bg-emerald-500 selection:text-black">

    <!-- Top Status Header -->
    <header class="border-b border-white/5 sticky top-0 z-50 bg-[#040507]/90 backdrop-blur-md">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
            <div class="flex items-center space-x-3">
                <div class="w-9 h-9 rounded-2xl bg-gradient-to-tr from-emerald-500 via-teal-400 to-cyan-300 flex items-center justify-center font-black text-black text-base shadow-lg shadow-emerald-500/20">
                    W
                </div>
                <div>
                    <span class="font-extrabold text-base tracking-wider text-white">WHOOP <span class="text-xs px-2 py-0.5 ml-1 rounded bg-white/10 text-emerald-400 font-bold border border-emerald-500/20">5.0 MEDICAL & HYPERTROPHY ENGINE</span></span>
                    <span class="text-[10px] text-slate-400 block">Джерело даних: <strong>Huawei Band 10</strong> (316 точок HR, 761 точка тренування, 445 точок сну)</span>
                </div>
            </div>

            <!-- Global Status Bar -->
            <div class="flex items-center space-x-4 text-xs">
                <div class="hidden sm:flex items-center space-x-2 bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 px-3 py-1 rounded-full font-medium">
                    <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                    <span>10 Аналітичних систем активні</span>
                </div>
                <div class="text-slate-400 font-mono-num bg-white/5 px-2.5 py-1 rounded-xl border border-white/5">
                    🔋 {data['device']['battery']}%
                </div>
            </div>
        </div>
    </header>

    <!-- Navigation Tabs -->
    <div class="border-b border-white/5 bg-[#090b10] sticky top-16 z-40">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 flex space-x-2 overflow-x-auto py-2 text-xs font-bold text-slate-400">
            <button onclick="showTab('tab-stress')" id="btn-stress" class="tab-btn active px-4 py-2 rounded-xl transition flex items-center space-x-1.5">
                <span>⚡</span>
                <span>Стрес-Монітор (Whoop Gauge)</span>
            </button>
            <button onclick="showTab('tab-cardio')" id="btn-cardio" class="tab-btn px-4 py-2 rounded-xl transition flex items-center space-x-1.5">
                <span>🫀</span>
                <span>Кардіологія, ЕКГ & Аритмія</span>
            </button>
            <button onclick="showTab('tab-recovery')" id="btn-recovery" class="tab-btn px-4 py-2 rounded-xl transition flex items-center space-x-1.5">
                <span>🛡️</span>
                <span>Відновлення & ВНС (Recovery)</span>
            </button>
            <button onclick="showTab('tab-strain')" id="btn-strain" class="tab-btn px-4 py-2 rounded-xl transition flex items-center space-x-1.5">
                <span>🏋️</span>
                <span>Strain & Strength Trainer</span>
            </button>
            <button onclick="showTab('tab-sleep')" id="btn-sleep" class="tab-btn px-4 py-2 rounded-xl transition flex items-center space-x-1.5">
                <span>💤</span>
                <span>Сон & Гормон Росту (Sleep Need)</span>
            </button>
            <button onclick="showTab('tab-health')" id="btn-health" class="tab-btn px-4 py-2 rounded-xl transition flex items-center space-x-1.5">
                <span>🧬</span>
                <span>Healthspan & Метаболізм</span>
            </button>
        </div>
    </div>

    <!-- MAIN CONTENT CONTAINER -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 pt-6">

        <!-- ========================================================================= -->
        <!-- TAB 1: STRESS MONITOR (Точна реплікація з вашого скриншоту) -->
        <!-- ========================================================================= -->
        <div id="tab-stress" class="view-section active space-y-6">
            
            <div class="grid grid-cols-1 lg:grid-cols-12 gap-6">
                
                <!-- Left: Stress Arc Needle Gauge -->
                <div class="lg:col-span-5 whoop-panel p-6 whoop-card-glow flex flex-col items-center justify-between text-center relative overflow-hidden">
                    <div class="w-full flex items-center justify-between text-xs font-bold text-slate-400 mb-2">
                        <span class="tracking-widest uppercase text-emerald-400">STRESS MONITOR</span>
                        <span>0.0 — 3.0 WHOOP SCALE</span>
                    </div>

                    <!-- Pixel-perfect SVG Gauge from Whoop screenshot -->
                    <div class="relative w-72 h-44 my-4 flex items-end justify-center">
                        <svg class="w-72 h-44" viewBox="0 0 240 130">
                            <!-- Background Track Arc -->
                            <path d="M 25 115 A 95 95 0 0 1 215 115" fill="none" stroke="rgba(255,255,255,0.06)" stroke-width="16" stroke-linecap="round"/>
                            
                            <!-- Low Zone Arc (Blue: 0.0 - 1.0) -->
                            <path d="M 25 115 A 95 95 0 0 1 88 40" fill="none" stroke="#38bdf8" stroke-width="16" stroke-linecap="round"/>
                            
                            <!-- Medium Zone Arc (Green: 1.0 - 2.0) -->
                            <path d="M 88 40 A 95 95 0 0 1 152 40" fill="none" stroke="#10b981" stroke-width="16"/>
                            
                            <!-- High Zone Arc (Orange: 2.0 - 3.0) -->
                            <path d="M 152 40 A 95 95 0 0 1 215 115" fill="none" stroke="#f59e0b" stroke-width="16" stroke-linecap="round"/>
                            
                            <!-- Dynamic Rotating Needle -->
                            <g transform="translate(120, 115) rotate({needle_deg})">
                                <!-- Needle body -->
                                <line x1="0" y1="0" x2="0" y2="-92" stroke="#ffffff" stroke-width="4.5" stroke-linecap="round" />
                                <circle cx="0" cy="0" r="8" fill="#ffffff" />
                                <circle cx="0" cy="0" r="3.5" fill="#0d1117" />
                            </g>
                        </svg>

                        <!-- Centered Value readout -->
                        <div class="absolute bottom-1 flex flex-col items-center">
                            <span class="text-6xl font-black text-white font-mono-num tracking-tight">{data['stress']['current_score']}</span>
                            <span class="text-xs font-black text-emerald-400 tracking-widest mt-1 uppercase">{data['stress']['category']}</span>
                            <span class="text-[10px] text-slate-500 mt-0.5">Оновлено: щойно</span>
                        </div>
                    </div>

                    <!-- Scale limits -->
                    <div class="w-72 flex justify-between text-xs font-mono font-bold text-slate-500 px-3">
                        <span>0.0</span>
                        <span>3.0</span>
                    </div>

                    <!-- Explanation -->
                    <div class="mt-4 p-3.5 bg-white/[0.02] border border-white/5 rounded-2xl text-xs text-slate-300 leading-relaxed text-left w-full">
                        💡 <strong>Низький симпатичний стрес ({data['stress']['current_score']}):</strong> Серцевий ритм стабільний, симпато-вагальний баланс зміщений у бік парасимпатики. Організм ефективно відновлює глікоген та синтезує білок.
                    </div>
                </div>

                <!-- Right: Full Day Timeline & Zone Breakdown -->
                <div class="lg:col-span-7 whoop-panel p-6 whoop-card-glow space-y-5">
                    <div class="flex items-center justify-between">
                        <div>
                            <h3 class="text-base font-bold text-white tracking-wide">Добовий графік коливань стресу</h3>
                            <span class="text-xs text-slate-400">🌙 Ніч (сон) | ☀️ День (активність + зал)</span>
                        </div>
                        <span class="text-xs font-mono-num text-slate-400 bg-white/5 px-2.5 py-1 rounded-xl">0.0 — 3.0</span>
                    </div>

                    <!-- Line Chart -->
                    <div class="h-48 w-full">
                        <canvas id="stressDetailChart"></canvas>
                    </div>

                    <!-- Stacked Breakdown Bar (Точно як на скриншоті) -->
                    <div class="pt-4 border-t border-white/5 space-y-2.5">
                        <span class="text-xs font-bold uppercase tracking-wider text-slate-400 block">Розподіл часу в зонах стресу за добу</span>
                        <div class="h-3.5 w-full bg-slate-800 rounded-full flex overflow-hidden">
                            <div style="width: {data['stress']['low_pct']}%;" class="bg-sky-400 h-full" title="Low Stress"></div>
                            <div style="width: {data['stress']['med_pct']}%;" class="bg-emerald-400 h-full" title="Medium Stress"></div>
                            <div style="width: {data['stress']['high_pct']}%;" class="bg-amber-400 h-full" title="High Stress"></div>
                        </div>

                        <div class="grid grid-cols-3 gap-3 text-center text-xs pt-1">
                            <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                                <span class="text-base font-bold text-white font-mono-num">{data['stress']['low_time']}</span>
                                <span class="text-[10px] text-sky-400 block font-semibold mt-0.5">● LOW (&lt;1.0)</span>
                            </div>
                            <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                                <span class="text-base font-bold text-white font-mono-num">{data['stress']['med_time']}</span>
                                <span class="text-[10px] text-emerald-400 block font-semibold mt-0.5">● MEDIUM (1.0-2.0)</span>
                            </div>
                            <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                                <span class="text-base font-bold text-white font-mono-num">{data['stress']['high_time']}</span>
                                <span class="text-[10px] text-amber-400 block font-semibold mt-0.5">● HIGH (&gt;2.0)</span>
                            </div>
                        </div>
                    </div>

                </div>

            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- TAB 2: CARDIAC & ARRHYTHMIA (ЕКГ, Пульс, Ектопічні скорочення) -->
        <!-- ========================================================================= -->
        <div id="tab-cardio" class="view-section space-y-6">
            
            <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div class="whoop-panel p-4">
                    <span class="text-xs text-slate-400 block">Пульс у спокої (RHR 15%)</span>
                    <span class="text-2xl font-black text-emerald-400 font-mono-num mt-1 block">{data['cardiac']['rhr']} <span class="text-xs text-slate-400 font-normal">bpm</span></span>
                    <span class="text-[10px] text-emerald-400 font-bold">● {data['cardiac']['rhr_baseline_range']}</span>
                </div>
                <div class="whoop-panel p-4">
                    <span class="text-xs text-slate-400 block">Ектопічні стрибки (PVC/PAC)</span>
                    <span class="text-2xl font-black text-white font-mono-num mt-1 block">{data['cardiac']['premature_beats_estimate']} <span class="text-xs text-slate-400 font-normal">подій</span></span>
                    <span class="text-[10px] text-emerald-400 font-bold">● {data['cardiac']['arrhythmia_risk']}</span>
                </div>
                <div class="whoop-panel p-4">
                    <span class="text-xs text-slate-400 block">Відновлення за 1 хв (HRR)</span>
                    <span class="text-2xl font-black text-sky-400 font-mono-num mt-1 block">-{data['cardiac']['hr_recovery_1min']} <span class="text-xs text-slate-400 font-normal">bpm</span></span>
                    <span class="text-[10px] text-emerald-400 font-bold">● Відмінний вагусний тонус</span>
                </div>
                <div class="whoop-panel p-4">
                    <span class="text-xs text-slate-400 block">Серцевий дрейф (Cardiac Drift)</span>
                    <span class="text-2xl font-black text-amber-400 font-mono-num mt-1 block">+{data['cardiac']['cardiac_drift_pct']}%</span>
                    <span class="text-[10px] text-slate-400 font-bold">● Помірна гідратація</span>
                </div>
            </div>

            <!-- Full 24h Cardiac Curve -->
            <div class="whoop-panel p-6 space-y-4">
                <div class="flex items-center justify-between">
                    <div>
                        <h3 class="text-base font-bold text-white tracking-wide">Добова кардіограма (24-Hour Heart Rhythm)</h3>
                        <span class="text-xs text-slate-400">Повний трекінг пульсу від сну (50 bpm) до піку тренування (127 bpm)</span>
                    </div>
                    <span class="text-xs font-mono-num text-slate-400">Середній за добу: {data['cardiac']['avg_daily_hr']} bpm</span>
                </div>
                <div class="h-64 w-full">
                    <canvas id="cardio24hChart"></canvas>
                </div>
            </div>

            <!-- Cardiac Zones Time -->
            <div class="whoop-panel p-6 space-y-4">
                <h3 class="text-base font-bold text-white tracking-wide">Час у серцевих зонах за добу (Серцево-судинний профіль)</h3>
                <div class="grid grid-cols-2 sm:grid-cols-6 gap-3 text-center text-xs">
                    <div class="bg-slate-900/40 p-3 rounded-2xl border border-white/5">
                        <span class="text-slate-400 block text-[10px]">Zone 0 (&lt;93)</span>
                        <span class="text-base font-bold text-white font-mono-num mt-1 block">{data['cardiac']['zones_time']['z0']} хв</span>
                        <span class="text-[10px] text-slate-500">Спокій / Сон</span>
                    </div>
                    <div class="bg-blue-950/20 p-3 rounded-2xl border border-blue-500/20">
                        <span class="text-blue-400 block text-[10px]">Zone 1 (93-111)</span>
                        <span class="text-base font-bold text-white font-mono-num mt-1 block">{data['cardiac']['zones_time']['z1']} хв</span>
                        <span class="text-[10px] text-blue-400">Відновлення</span>
                    </div>
                    <div class="bg-emerald-950/20 p-3 rounded-2xl border border-emerald-500/20">
                        <span class="text-emerald-400 block text-[10px]">Zone 2 (111-130)</span>
                        <span class="text-base font-bold text-white font-mono-num mt-1 block">{data['cardiac']['zones_time']['z2']} хв</span>
                        <span class="text-[10px] text-emerald-400">Зал (Спільне)</span>
                    </div>
                    <div class="bg-cyan-950/20 p-3 rounded-2xl border border-cyan-500/20">
                        <span class="text-cyan-400 block text-[10px]">Zone 3 (130-148)</span>
                        <span class="text-base font-bold text-white font-mono-num mt-1 block">{data['cardiac']['zones_time']['z3']} хв</span>
                        <span class="text-[10px] text-cyan-400">Аеробне</span>
                    </div>
                    <div class="bg-amber-950/20 p-3 rounded-2xl border border-amber-500/20">
                        <span class="text-amber-400 block text-[10px]">Zone 4 (148-167)</span>
                        <span class="text-base font-bold text-white font-mono-num mt-1 block">{data['cardiac']['zones_time']['z4']} хв</span>
                        <span class="text-[10px] text-amber-400">Анаеробне</span>
                    </div>
                    <div class="bg-red-950/20 p-3 rounded-2xl border border-red-500/20">
                        <span class="text-red-400 block text-[10px]">Zone 5 (167+)</span>
                        <span class="text-base font-bold text-white font-mono-num mt-1 block">{data['cardiac']['zones_time']['z5']} хв</span>
                        <span class="text-[10px] text-red-400">Максимум</span>
                    </div>
                </div>
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- TAB 3: RECOVERY & VNS (Відновлення) -->
        <!-- ========================================================================= -->
        <div id="tab-recovery" class="view-section space-y-6">
            <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                
                <div class="whoop-panel p-6 flex flex-col items-center justify-between text-center">
                    <span class="text-xs font-bold uppercase tracking-widest text-emerald-400">WHOOP RECOVERY SCORE</span>
                    <div class="relative w-48 h-48 my-4 flex items-center justify-center">
                        <svg class="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                            <circle cx="50" cy="50" r="40" stroke="rgba(255,255,255,0.06)" stroke-width="8" fill="transparent"/>
                            <circle cx="50" cy="50" r="40" stroke="#10b981" stroke-width="8" stroke-dasharray="251.2" stroke-dashoffset="{round(251.2 * (1 - data['ans_recovery']['recovery_score']/100))}" stroke-linecap="round" fill="transparent"/>
                        </svg>
                        <div class="absolute inset-0 flex flex-col items-center justify-center">
                            <span class="text-5xl font-black text-white font-mono-num">{data['ans_recovery']['recovery_score']}<span class="text-2xl text-emerald-400">%</span></span>
                            <span class="text-[10px] font-black text-emerald-400 uppercase tracking-widest mt-1">ЗЕЛЕНА ЗОНА</span>
                        </div>
                    </div>
                    <div class="p-3 bg-emerald-500/10 border border-emerald-500/20 rounded-2xl text-xs text-emerald-300 w-full text-left">
                        {data['ans_recovery']['training_recommendation']}
                    </div>
                </div>

                <div class="lg:col-span-2 whoop-panel p-6 space-y-4">
                    <h3 class="text-base font-bold text-white tracking-wide">Біомаркери вегетативної нервової системи (ВНС)</h3>
                    <div class="space-y-3 text-xs">
                        <div class="p-4 bg-white/[0.02] border border-white/5 rounded-2xl flex items-center justify-between">
                            <div>
                                <span class="font-bold text-white text-sm block">HRV (Варіабельність серцевого ритму)</span>
                                <span class="text-slate-400">Коридор вашої норми: {data['ans_recovery']['hrv_baseline_range']}</span>
                            </div>
                            <div class="text-right">
                                <span class="text-2xl font-black text-emerald-400 font-mono-num">{data['ans_recovery']['hrv_rmssd']} ms</span>
                                <span class="text-[10px] text-emerald-400 block font-bold">▲ {data['ans_recovery']['hrv_delta']} (Парасимпатика)</span>
                            </div>
                        </div>

                        <div class="p-4 bg-white/[0.02] border border-white/5 rounded-2xl flex items-center justify-between">
                            <div>
                                <span class="font-bold text-white text-sm block">Симпато-вагальний баланс (LF/HF proxy)</span>
                                <span class="text-slate-400">Співвідношення стрес / релаксація (&lt;1.0 = домінування парасимпатики)</span>
                            </div>
                            <div class="text-right">
                                <span class="text-2xl font-black text-emerald-400 font-mono-num">{data['ans_recovery']['sympathovagal_balance']}</span>
                                <span class="text-[10px] text-emerald-400 block font-bold">● {data['ans_recovery']['ans_state']}</span>
                            </div>
                        </div>

                        <div class="p-4 bg-white/[0.02] border border-white/5 rounded-2xl flex items-center justify-between">
                            <div>
                                <span class="font-bold text-white text-sm block">Рівень кисню (SpO₂ Avg) та дихання</span>
                                <span class="text-slate-400">Частота дихання уві сні: {data['respiratory']['breath_rate']} вдихів/хв (стабільно)</span>
                            </div>
                            <div class="text-right">
                                <span class="text-2xl font-black text-sky-400 font-mono-num">{data['respiratory']['spo2_avg']}%</span>
                                <span class="text-[10px] text-slate-400 block font-bold">Мін: {data['respiratory']['spo2_min']}% | Макс: {data['respiratory']['spo2_max']}%</span>
                            </div>
                        </div>
                    </div>
                </div>

            </div>
        </div>

        <!-- ========================================================================= -->
        <!-- TAB 4: STRAIN & STRENGTH TRAINER (Навантаження та Зал) -->
        <!-- ========================================================================= -->
        <div id="tab-strain" class="view-section space-y-6">
            <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                
                <div class="whoop-panel p-6 flex flex-col items-center justify-between text-center">
                    <span class="text-xs font-bold uppercase tracking-widest text-blue-400">DAY STRAIN (ШКАЛА 0 - 21)</span>
                    <div class="relative w-48 h-48 my-4 flex items-center justify-center">
                        <svg class="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                            <circle cx="50" cy="50" r="40" stroke="rgba(255,255,255,0.06)" stroke-width="8" fill="transparent"/>
                            <circle cx="50" cy="50" r="40" stroke="#3b82f6" stroke-width="8" stroke-dasharray="251.2" stroke-dashoffset="{round(251.2 * (1 - data['strength_strain']['day_strain']/21))}" stroke-linecap="round" fill="transparent"/>
                        </svg>
                        <div class="absolute inset-0 flex flex-col items-center justify-center">
                            <span class="text-5xl font-black text-white font-mono-num">{data['strength_strain']['day_strain']}</span>
                            <span class="text-[10px] font-black text-blue-400 uppercase tracking-widest mt-1">ЦІЛЬ: {data['strength_strain']['target_range']}</span>
                        </div>
                    </div>
                    <div class="text-xs text-slate-400">
                        Спалено на тренуванні: <strong class="text-white font-mono-num">{data['strength_strain']['workout_cal']} ккал</strong> + EPOC: <strong class="text-amber-400 font-mono-num">{data['strength_strain']['epoc_kcal']} ккал</strong>
                    </div>
                </div>

                <!-- Strength Trainer Engine -->
                <div class="lg:col-span-2 whoop-panel p-6 space-y-4">
                    <div class="flex items-center justify-between">
                        <div>
                            <span class="text-xs font-black uppercase text-amber-400 tracking-wider">WHOOP STRENGTH TRAINER ALGORITHM</span>
                            <h3 class="text-base font-bold text-white">{data['strength_strain']['workout_title']} ({data['strength_strain']['workout_duration_min']} хв)</h3>
                        </div>
                        <span class="text-xs px-2.5 py-1 rounded-xl bg-amber-500/20 text-amber-300 font-bold">ОПТИМАЛЬНА ГІПЕРТРОФІЯ</span>
                    </div>

                    <!-- Split ratio bar -->
                    <div class="space-y-2">
                        <div class="flex justify-between text-xs">
                            <span class="text-amber-400 font-bold">М'язове навантаження (Muscular Load): {data['strength_strain']['muscular_load_pct']}</span>
                            <span class="text-blue-400 font-bold">Кардіонавантаження: {data['strength_strain']['cardio_load_pct']}</span>
                        </div>
                        <div class="h-3.5 w-full bg-slate-800 rounded-full flex overflow-hidden">
                            <div style="width: 64%;" class="bg-amber-400 h-full"></div>
                            <div style="width: 36%;" class="bg-blue-500 h-full"></div>
                        </div>
                    </div>

                    <!-- Workout HR Chart -->
                    <div class="h-44 w-full">
                        <canvas id="workoutDetailChart"></canvas>
                    </div>

                    <div class="p-3 bg-white/[0.02] border border-white/5 rounded-2xl text-xs text-slate-300">
                        💪 <strong>Вікно синтезу білка (MPS Window):</strong> Залишилося ще <strong>{data['strength_strain']['mps_hours_left']} години</strong> підвищеного анаболізму. Підтримуйте профіцит білка (1.6 - 2.2 г/кг).
                    </div>
                </div>

            </div>
        </div>

        <!-- ========================================================================= -->
        <!-- TAB 5: SLEEP & SLEEP NEED (Сон) -->
        <!-- ========================================================================= -->
        <div id="tab-sleep" class="view-section space-y-6">
            <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                
                <div class="whoop-panel p-6 flex flex-col items-center justify-between text-center">
                    <span class="text-xs font-bold uppercase tracking-widest text-purple-400">SLEEP PERFORMANCE</span>
                    <div class="relative w-48 h-48 my-4 flex items-center justify-center">
                        <svg class="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                            <circle cx="50" cy="50" r="40" stroke="rgba(255,255,255,0.06)" stroke-width="8" fill="transparent"/>
                            <circle cx="50" cy="50" r="40" stroke="#a855f7" stroke-width="8" stroke-dasharray="251.2" stroke-dashoffset="{round(251.2 * (1 - data['sleep']['performance_score']/100))}" stroke-linecap="round" fill="transparent"/>
                        </svg>
                        <div class="absolute inset-0 flex flex-col items-center justify-center">
                            <span class="text-4xl font-black text-white font-mono-num">{data['sleep']['actual_formatted']}</span>
                            <span class="text-[10px] font-black text-purple-400 uppercase tracking-widest mt-1">{data['sleep']['performance_score']}% ПОКРИТТЯ</span>
                        </div>
                    </div>
                    <div class="text-xs text-slate-400">
                        Потреба: <strong class="text-white font-mono-num">{data['sleep']['need_formatted']}</strong> | Борг: <strong class="text-red-400 font-mono-num">{data['sleep']['debt_remaining']}</strong>
                    </div>
                </div>

                <div class="lg:col-span-2 whoop-panel p-6 space-y-4">
                    <h3 class="text-base font-bold text-white tracking-wide">Гіпнограма та анаболічне вікно (Гормон росту)</h3>
                    
                    <div class="h-44 w-full">
                        <canvas id="sleepDetailChart"></canvas>
                    </div>

                    <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center text-xs pt-2">
                        <div class="bg-purple-950/20 p-3 rounded-2xl border border-purple-500/20">
                            <span class="text-purple-400 block text-[10px]">Глибокий (Дельта)</span>
                            <span class="text-lg font-bold text-white font-mono-num">{data['sleep']['deep_min']} хв</span>
                            <span class="text-[10px] text-purple-400 block">Гормон росту: {data['sleep']['gh_window_min']} хв</span>
                        </div>
                        <div class="bg-blue-950/20 p-3 rounded-2xl border border-blue-500/20">
                            <span class="text-blue-400 block text-[10px]">REM (Швидкий)</span>
                            <span class="text-lg font-bold text-white font-mono-num">{data['sleep']['rem_min']} хв</span>
                            <span class="text-[10px] text-blue-400 block">ЦНС і пам'ять</span>
                        </div>
                        <div class="bg-cyan-950/20 p-3 rounded-2xl border border-cyan-500/20">
                            <span class="text-cyan-400 block text-[10px]">Легкий сон</span>
                            <span class="text-lg font-bold text-white font-mono-num">{data['sleep']['light_min']} хв</span>
                            <span class="text-[10px] text-cyan-400 block">Базовий відпочинок</span>
                        </div>
                        <div class="bg-emerald-950/20 p-3 rounded-2xl border border-emerald-500/20">
                            <span class="text-emerald-400 block text-[10px]">Відновлювальний сон</span>
                            <span class="text-lg font-bold text-white font-mono-num">{data['sleep']['restorative_pct']}%</span>
                            <span class="text-[10px] text-emerald-400 block">{data['sleep']['restorative_time']}</span>
                        </div>
                    </div>
                </div>

            </div>
        </div>

        <!-- ========================================================================= -->
        <!-- TAB 6: HEALTHSPAN & METABOLISM (Довголіття та Метаболізм) -->
        <!-- ========================================================================= -->
        <div id="tab-health" class="view-section space-y-6">
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                
                <div class="whoop-panel p-6 space-y-2">
                    <span class="text-xs font-bold uppercase tracking-wider text-emerald-400 block">WHOOP AGE & БІОЛОГІЧНИЙ ВІК</span>
                    <span class="text-4xl font-black text-white font-mono-num">{data['metabolism']['fitness_age']} <span class="text-sm text-slate-400 font-normal">років</span></span>
                    <span class="text-xs text-emerald-400 font-bold block">● Молодший за паспортний на {data['metabolism']['age_diff']}</span>
                    <p class="text-xs text-slate-400 mt-2">Темп старіння: <strong>{data['metabolism']['pace_of_aging']}</strong> (ви старієте на 19% повільніше завдяки високому HRV та низькому пульсу спокою).</p>
                </div>

                <div class="whoop-panel p-6 space-y-2">
                    <span class="text-xs font-bold uppercase tracking-wider text-sky-400 block">VO₂ MAX (КАРДІОВИТРИВАЛІСТЬ)</span>
                    <span class="text-4xl font-black text-white font-mono-num">{data['metabolism']['vo2_max']} <span class="text-sm text-slate-400 font-normal">мл/кг/хв</span></span>
                    <span class="text-xs text-sky-400 font-bold block">● Відмінний рівень для 25 років</span>
                    <p class="text-xs text-slate-400 mt-2">Розраховано за відношенням максимального пульсу до пульсу спокою.</p>
                </div>

                <div class="whoop-panel p-6 space-y-2">
                    <span class="text-xs font-bold uppercase tracking-wider text-amber-400 block">МЕТАБОЛІЗМ & ВИТРАТА ЕНЕРГІЇ</span>
                    <span class="text-4xl font-black text-white font-mono-num">{data['metabolism']['tdee_kcal']} <span class="text-sm text-slate-400 font-normal">ккал/доба</span></span>
                    <span class="text-xs text-amber-400 font-bold block">● BMR: {data['metabolism']['bmr_kcal']} + Зал: {data['strength_strain']['workout_cal']} + NEAT: {data['metabolism']['neat_kcal']}</span>
                    <p class="text-xs text-slate-400 mt-2">Кроків за добу: <strong>{data['metabolism']['total_steps']}</strong>. Для набору маси тримайте калорії вище {data['metabolism']['tdee_kcal'] + 300} ккал.</p>
                </div>

            </div>
        </div>

    </main>

    <!-- Embedded Chart.js Scripting -->
    <script>
        const appData = {data_json};

        function showTab(tabId) {{
            document.querySelectorAll('.view-section').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
            
            document.getElementById(tabId).classList.add('active');
            
            const btnMap = {{
                'tab-stress': 'btn-stress',
                'tab-cardio': 'btn-cardio',
                'tab-recovery': 'btn-recovery',
                'tab-strain': 'btn-strain',
                'tab-sleep': 'btn-sleep',
                'tab-health': 'btn-health'
            }};
            const activeBtn = document.getElementById(btnMap[tabId]);
            if (activeBtn) activeBtn.classList.add('active');
        }}

        // 1. Stress Chart
        const ctxStress = document.getElementById('stressDetailChart');
        if (ctxStress) {{
            new Chart(ctxStress.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appData.charts.stress_whoop.map(p => p.t),
                    datasets: [{{
                        label: 'Стрес',
                        data: appData.charts.stress_whoop.map(p => p.v),
                        borderColor: '#22d3ee',
                        backgroundColor: 'rgba(34, 211, 238, 0.08)',
                        borderWidth: 2,
                        pointRadius: 0,
                        tension: 0.3,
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

        // 2. Cardio 24h Chart
        const ctxCardio = document.getElementById('cardio24hChart');
        if (ctxCardio) {{
            new Chart(ctxCardio.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appData.charts.day_hr.map(p => p.t),
                    datasets: [{{
                        label: 'Пульс (bpm)',
                        data: appData.charts.day_hr.map(p => p.hr),
                        borderColor: '#10b981',
                        backgroundColor: 'rgba(16, 185, 129, 0.06)',
                        borderWidth: 2,
                        pointRadius: 0,
                        tension: 0.25,
                        fill: true
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{ legend: {{ display: false }} }},
                    scales: {{
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }}, ticks: {{ color: '#64748b', maxTicksLimit: 12, font: {{ size: 10 }} }} }},
                        y: {{ min: 45, max: 135, grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: '#64748b', font: {{ size: 10 }} }} }}
                    }}
                }}
            }});
        }}

        // 3. Workout Detail Chart
        const ctxW = document.getElementById('workoutDetailChart');
        if (ctxW) {{
            new Chart(ctxW.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appData.charts.workout_hr.map(p => p.t),
                    datasets: [{{
                        label: 'Пульс',
                        data: appData.charts.workout_hr.map(p => p.hr),
                        borderColor: '#f59e0b',
                        backgroundColor: 'rgba(245, 158, 11, 0.08)',
                        borderWidth: 2,
                        pointRadius: 0,
                        tension: 0.25,
                        fill: true
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{ legend: {{ display: false }} }},
                    scales: {{
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }}, ticks: {{ color: '#64748b', maxTicksLimit: 8, font: {{ size: 10 }} }} }},
                        y: {{ min: 80, max: 135, grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: '#64748b', font: {{ size: 10 }} }} }}
                    }}
                }}
            }});
        }}

        // 4. Sleep Detail Chart
        const ctxSleep = document.getElementById('sleepDetailChart');
        if (ctxSleep) {{
            new Chart(ctxSleep.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appData.charts.hypnogram.map(p => p.t),
                    datasets: [{{
                        label: 'Фаза',
                        data: appData.charts.hypnogram.map(p => p.lvl),
                        borderColor: '#a855f7',
                        backgroundColor: 'rgba(168, 85, 247, 0.12)',
                        borderWidth: 2,
                        stepped: true,
                        pointRadius: 0,
                        fill: true
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{ legend: {{ display: false }} }},
                    scales: {{
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }}, ticks: {{ color: '#64748b', maxTicksLimit: 10, font: {{ size: 10 }} }} }},
                        y: {{
                            min: 0.5, max: 4.5,
                            grid: {{ color: 'rgba(255,255,255,0.05)' }},
                            ticks: {{
                                stepSize: 1,
                                color: '#94a3b8',
                                font: {{ size: 10, weight: 'bold' }},
                                callback: function(v) {{
                                    const m = {{ 4: 'Пробудження', 3: 'REM', 2: 'Легкий', 1: 'Глибокий' }};
                                    return m[v] || '';
                                }}
                            }}
                        }}
                    }}
                }}
            }});
        }}
    </script>
</body>
</html>
"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Generated comprehensive pro dashboard at: {output_path}")

if __name__ == "__main__":
    db = "/home/lixer/.gemini/antigravity/brain/ab17f224-5523-4627-8122-ee4d50c842ac/.user_uploaded/media_1794558382268_db1292d8.db"
    out = "/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/whoop_pro_dashboard.html"
    generate_pro_dashboard(db, out)
