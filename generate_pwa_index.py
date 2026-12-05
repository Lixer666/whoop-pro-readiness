import json
import os

with open('/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/master_dashboard_data_v3.json', 'r') as f:
    v3_data = json.load(f)

# Also load multi-day engine data
from time_series_engine import WhoopTimeSeriesEngine
engine = WhoopTimeSeriesEngine('/home/lixer/.gemini/antigravity/brain/ab17f224-5523-4627-8122-ee4d50c842ac/.user_uploaded/media_1794558382268_db1292d8.db')
history_data = engine.process_all_history()

full_package = {
    "live": v3_data,
    "history": history_data
}
package_json = json.dumps(full_package)

html_content = f"""<!DOCTYPE html>
<html lang="uk" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <title>WHOOP Neural Core</title>
    <link rel="manifest" href="manifest.json">
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        body {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            background-color: #080b10;
            color: #f1f5f9;
            -webkit-tap-highlight-color: transparent;
            user-select: none;
        }}
        .font-mono-num {{
            font-family: 'JetBrains Mono', monospace;
            font-feature-settings: "tnum";
            font-variant-numeric: tabular-nums;
        }}
        .whoop-panel {{
            background: linear-gradient(155deg, #121722 0%, #0a0d13 100%);
            border: 1px solid rgba(255, 255, 255, 0.07);
            border-radius: 24px;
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
        .bottom-nav-item.active {{
            color: #10b981;
        }}
        .bottom-nav-item.active svg {{
            stroke: #10b981;
        }}
        /* Safe area support for iOS/Android notches */
        .safe-top {{
            padding-top: env(safe-area-inset-top, 12px);
        }}
        .safe-bottom {{
            padding-bottom: env(safe-area-inset-bottom, 20px);
        }}
    </style>
</head>
<body class="min-h-screen antialiased flex flex-col justify-between">

    <!-- Mobile Top Navigation Header -->
    <header class="border-b border-white/5 sticky top-0 z-50 bg-[#080b10]/95 backdrop-blur-md safe-top px-4 py-2.5">
        <div class="max-w-md mx-auto flex items-center justify-between">
            <div class="flex items-center space-x-2.5">
                <div class="w-8 h-8 rounded-xl bg-gradient-to-tr from-emerald-500 via-teal-400 to-cyan-300 flex items-center justify-center font-black text-black text-sm shadow-md shadow-emerald-500/20">
                    W
                </div>
                <div>
                    <span class="font-extrabold text-sm tracking-wider text-white">WHOOP <span class="text-emerald-400 font-light text-xs">MOBILE</span></span>
                    <span class="text-[9px] text-slate-400 block font-mono-num" id="syncStatus">Синхронізовано • Band 10</span>
                </div>
            </div>

            <!-- Auto Sync Indicator & Battery -->
            <div class="flex items-center space-x-2">
                <button onclick="triggerSync()" class="px-2 py-1 rounded-lg bg-white/5 border border-white/10 text-[10px] text-emerald-400 font-bold flex items-center space-x-1 active:scale-95 transition">
                    <span id="syncSpin">🔄</span>
                    <span>Синхронізувати</span>
                </button>
                <span class="text-xs font-mono-num text-slate-300 bg-white/5 px-2 py-0.5 rounded-lg border border-white/5">53%</span>
            </div>
        </div>
    </header>

    <!-- MAIN SCROLLABLE APP BODY -->
    <main class="max-w-md mx-auto w-full flex-1 px-4 py-4 space-y-5 pb-24 overflow-y-auto">

        <!-- ========================================================================= -->
        <!-- VIEW 1: OVERVIEW & GENERAL DASHBOARD -->
        <!-- ========================================================================= -->
        <div id="view-overview" class="view-section active space-y-4">
            
            <!-- Health Status Banner -->
            <div class="p-4 rounded-3xl whoop-panel border-emerald-500/30 flex items-center space-x-3.5">
                <div class="w-12 h-12 rounded-2xl bg-emerald-500/20 flex items-center justify-center text-2xl flex-shrink-0">
                    🛡️
                </div>
                <div>
                    <div class="flex items-center space-x-1.5">
                        <span class="text-[9px] font-black uppercase tracking-wider px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-400">ВЕРДИКТ ЗДОРОВ'Я</span>
                        <span class="text-[10px] text-slate-400 font-mono-num font-bold">94 / 100</span>
                    </div>
                    <h3 class="text-sm font-extrabold text-white mt-0.5">ОРГАНІЗМ У ЗЕЛЕНІЙ ЗОНІ</h3>
                    <p class="text-[11px] text-slate-300 mt-0.5 leading-snug">
                        Жодних загроз для серця чи ЦНС. Тренування пройшло ефективно, відновлення повне.
                    </p>
                </div>
            </div>

            <!-- 4 Big Metric Tiles -->
            <div class="grid grid-cols-2 gap-3">
                
                <div class="whoop-panel p-4 space-y-2">
                    <div class="flex justify-between items-center text-xs">
                        <span class="text-emerald-400 font-bold uppercase tracking-wider text-[10px]">ВІДНОВЛЕННЯ</span>
                        <span class="text-[9px] px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-bold">GREEN</span>
                    </div>
                    <div class="flex items-baseline space-x-1">
                        <span class="text-3xl font-black text-white font-mono-num">92%</span>
                    </div>
                    <span class="text-[10px] text-slate-400 block font-mono-num">HRV: 77 ms • RHR: 50 bpm</span>
                </div>

                <div class="whoop-panel p-4 space-y-2">
                    <div class="flex justify-between items-center text-xs">
                        <span class="text-blue-400 font-bold uppercase tracking-wider text-[10px]">DAY STRAIN</span>
                        <span class="text-[9px] px-1.5 py-0.5 rounded bg-blue-500/20 text-blue-300 font-bold">В ЗОНІ</span>
                    </div>
                    <div class="flex items-baseline space-x-1">
                        <span class="text-3xl font-black text-white font-mono-num">14.8</span>
                        <span class="text-[10px] text-slate-500">/ 21</span>
                    </div>
                    <span class="text-[10px] text-slate-400 block">Ціль: 13.0 - 16.5 досягнута</span>
                </div>

                <div class="whoop-panel p-4 space-y-2">
                    <div class="flex justify-between items-center text-xs">
                        <span class="text-purple-400 font-bold uppercase tracking-wider text-[10px]">СОН & DEBT</span>
                        <span class="text-[9px] px-1.5 py-0.5 rounded bg-purple-500/20 text-purple-300 font-bold">87%</span>
                    </div>
                    <div class="flex items-baseline space-x-1">
                        <span class="text-2xl font-black text-white font-mono-num">7г 25хв</span>
                    </div>
                    <span class="text-[10px] text-amber-400 block font-mono-num">Борг сну: 1г 09хв</span>
                </div>

                <div class="whoop-panel p-4 space-y-2">
                    <div class="flex justify-between items-center text-xs">
                        <span class="text-sky-400 font-bold uppercase tracking-wider text-[10px]">СТРЕС ЗА ДОБУ</span>
                        <span class="text-[9px] px-1.5 py-0.5 rounded bg-sky-500/20 text-sky-300 font-bold">MEDIUM</span>
                    </div>
                    <div class="flex items-baseline space-x-1">
                        <span class="text-3xl font-black text-white font-mono-num">1.6</span>
                        <span class="text-[10px] text-slate-500">/ 3.0</span>
                    </div>
                    <span class="text-[10px] text-emerald-400 block font-semibold">Аритмія: 0% ризик</span>
                </div>

            </div>

            <!-- Overview 24H Dual Chart -->
            <div class="whoop-panel p-4 space-y-2">
                <div class="flex justify-between items-center text-xs">
                    <span class="font-bold text-white uppercase text-[10px] tracking-wider">ДОБОВИЙ ПУЛЬС + КРОКИ</span>
                    <span class="text-[10px] text-slate-400 font-mono-num">24 Години</span>
                </div>
                <div class="h-44 w-full">
                    <canvas id="pwaOverviewChart"></canvas>
                </div>
            </div>

            <!-- Directives -->
            <div class="p-3.5 bg-emerald-500/10 border border-emerald-500/20 rounded-2xl text-xs text-emerald-300 leading-relaxed">
                🎯 <strong>План на сьогодні:</strong> Тіло готове до важких базових вправ (RIR 1-2). Ввечері компенсуйте 1 годину сну.
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- VIEW 2: MULTI-DAY LONGITUDINAL TRENDS & ROLLING AVERAGES -->
        <!-- ========================================================================= -->
        <div id="view-trends" class="view-section space-y-4">
            
            <div class="whoop-panel p-4 space-y-3">
                <div class="flex justify-between items-center">
                    <span class="text-[10px] font-black uppercase tracking-wider text-emerald-400">ДОВГОСТРОКОВА АНАЛІТИКА</span>
                    <span class="text-[10px] text-slate-400 font-mono-num" id="trendDateRange">2026-11-12 — 2026-11-13</span>
                </div>
                <h3 class="text-sm font-extrabold text-white">Ковзні середні (Rolling Baselines)</h3>
                <p class="text-xs text-slate-300 leading-relaxed">
                    Коли база розростатиметься на тижні та місяці, алгоритм будує 7-денний та 30-денний коридор норми, згладжуючи випадкові сплески.
                </p>

                <!-- Comparison Cards: Today vs 7-Day vs All-Time -->
                <div class="grid grid-cols-3 gap-2 text-center text-xs pt-2">
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-slate-400 block text-[9px] uppercase font-bold">Сьогодні</span>
                        <span class="text-base font-bold text-emerald-400 font-mono-num mt-0.5 block">50 bpm</span>
                        <span class="text-[9px] text-slate-500">RHR спокою</span>
                    </div>
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-slate-400 block text-[9px] uppercase font-bold">7 Днів (Сер.)</span>
                        <span class="text-base font-bold text-white font-mono-num mt-0.5 block">50.0 bpm</span>
                        <span class="text-[9px] text-slate-500">Коридор норми</span>
                    </div>
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-slate-400 block text-[9px] uppercase font-bold">Весь час</span>
                        <span class="text-base font-bold text-sky-400 font-mono-num mt-0.5 block">50.0 bpm</span>
                        <span class="text-[9px] text-slate-500">Глобальний тренд</span>
                    </div>
                </div>

                <div class="grid grid-cols-3 gap-2 text-center text-xs pt-1">
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-slate-400 block text-[9px] uppercase font-bold">Сьогодні</span>
                        <span class="text-base font-bold text-emerald-400 font-mono-num mt-0.5 block">77 ms</span>
                        <span class="text-[9px] text-slate-500">HRV (rmssd)</span>
                    </div>
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-slate-400 block text-[9px] uppercase font-bold">7 Днів (Сер.)</span>
                        <span class="text-base font-bold text-white font-mono-num mt-0.5 block">77.0 ms</span>
                        <span class="text-[9px] text-slate-500">Базовий тонус</span>
                    </div>
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-slate-400 block text-[9px] uppercase font-bold">Весь час</span>
                        <span class="text-base font-bold text-sky-400 font-mono-num mt-0.5 block">77.0 ms</span>
                        <span class="text-[9px] text-slate-500">Глобальний тонус</span>
                    </div>
                </div>
            </div>

            <!-- Historical Multi-Day Chart -->
            <div class="whoop-panel p-4 space-y-2">
                <span class="font-bold text-white uppercase text-[10px] tracking-wider block">ІСТОРІЯ ВІДНОВЛЕННЯ ТА НАВАНТАЖЕННЯ (DAY-BY-DAY)</span>
                <div class="h-44 w-full">
                    <canvas id="pwaHistoryChart"></canvas>
                </div>
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- VIEW 3: WORKOUT & STRENGTH HUB -->
        <!-- ========================================================================= -->
        <div id="view-workout" class="view-section space-y-4">
            
            <div class="whoop-panel p-4 space-y-2">
                <div class="flex justify-between items-center">
                    <span class="text-[10px] font-black uppercase text-amber-400 tracking-wider">STRENGTH TRAINER</span>
                    <span class="text-[10px] font-mono-num text-slate-400">70 хв • 399 ккал</span>
                </div>
                <h3 class="text-sm font-bold text-white">Пульс під час сетів + Кумулятивний Strain</h3>
                
                <div class="h-48 w-full">
                    <canvas id="pwaWorkoutChart"></canvas>
                </div>

                <div class="grid grid-cols-2 gap-2 text-center text-xs pt-1">
                    <div class="bg-white/[0.02] p-2 rounded-xl border border-white/5">
                        <span class="text-slate-400 text-[10px] block">М'язове навантаження</span>
                        <span class="font-bold text-amber-400 font-mono-num text-sm">64% М'язи</span>
                    </div>
                    <div class="bg-white/[0.02] p-2 rounded-xl border border-white/5">
                        <span class="text-slate-400 text-[10px] block">Виявлено силових сетів</span>
                        <span class="font-bold text-white font-mono-num text-sm">15 підходів</span>
                    </div>
                </div>
            </div>

            <!-- Aerobic vs Anaerobic Power Split -->
            <div class="whoop-panel p-4 space-y-2">
                <span class="font-bold text-white uppercase text-[10px] tracking-wider block">АЕРОБНИЙ VS АНАЕРОБНИЙ СПАЛАХ</span>
                <div class="h-40 w-full">
                    <canvas id="pwaPowerChart"></canvas>
                </div>
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- VIEW 4: HIGH-CONTRAST SLEEP & PULSE -->
        <!-- ========================================================================= -->
        <div id="view-sleep" class="view-section space-y-4">
            
            <div class="whoop-panel p-4 space-y-3">
                <div class="flex justify-between items-center">
                    <span class="text-[10px] font-black uppercase text-purple-400 tracking-wider">КОНТРАСТНИЙ СОН + ПУЛЬС</span>
                    <span class="text-[10px] font-mono-num text-slate-400">7г 25хв (87%)</span>
                </div>

                <!-- High-contrast legend -->
                <div class="flex flex-wrap gap-2 text-[10px] font-bold">
                    <span class="text-[#8b5cf6]">■ Глибокий (64хв)</span>
                    <span class="text-[#00e5ff]">■ REM (68хв)</span>
                    <span class="text-slate-400">■ Легкий (274хв)</span>
                    <span class="text-[#fbbf24] ml-auto">― Пульс (bpm)</span>
                </div>

                <div class="h-52 w-full">
                    <canvas id="pwaSleepChart"></canvas>
                </div>

                <div class="grid grid-cols-2 gap-2 text-center text-xs">
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-slate-400 text-[10px] block">Пік гормону росту</span>
                        <span class="text-base font-bold text-purple-300 font-mono-num">52 хв</span>
                    </div>
                    <div class="bg-white/[0.02] p-2.5 rounded-xl border border-white/5">
                        <span class="text-slate-400 text-[10px] block">Борг сну на сьогодні</span>
                        <span class="text-base font-bold text-red-400 font-mono-num">1г 09хв</span>
                    </div>
                </div>
            </div>

        </div>

        <!-- ========================================================================= -->
        <!-- VIEW 5: STRESS 1:1 REPLICA -->
        <!-- ========================================================================= -->
        <div id="view-stress" class="view-section space-y-4">
            
            <!-- Exact 1:1 Whoop Gauge -->
            <div class="whoop-panel p-5 flex flex-col items-center justify-between text-center relative">
                <div class="w-full flex justify-between text-[10px] font-bold text-slate-400">
                    <span class="uppercase text-slate-300">STRESS MONITOR</span>
                    <span class="font-mono">0.0 — 3.0</span>
                </div>

                <div class="relative w-72 h-44 my-2 flex items-end justify-center">
                    <svg class="w-72 h-44" viewBox="0 0 260 160">
                        <defs>
                            <linearGradient id="needlePillGrad" x1="0%" y1="0%" x2="0%" y2="100%">
                                <stop offset="0%" stop-color="#ffffff"/>
                                <stop offset="60%" stop-color="#ffffff"/>
                                <stop offset="100%" stop-color="rgba(255,255,255,0.0)"/>
                            </linearGradient>
                        </defs>
                        <path d="M 30 145 A 100 100 0 0 1 230 145" fill="none" stroke="rgba(255,255,255,0.04)" stroke-width="15" stroke-linecap="round"/>
                        <path d="M 30 145 A 100 100 0 0 1 96 66" fill="none" stroke="#38bdf8" stroke-width="11" stroke-linecap="round"/>
                        <path d="M 96 66 A 100 100 0 0 1 164 66" fill="none" stroke="#10b981" stroke-width="11"/>
                        <path d="M 164 66 A 100 100 0 0 1 230 145" fill="none" stroke="#f59e0b" stroke-width="11" stroke-linecap="round"/>
                        <g transform="translate(130, 145) rotate(6)">
                            <rect x="-4" y="-108" width="8" height="30" rx="4" fill="url(#needlePillGrad)" stroke="rgba(255,255,255,0.9)" stroke-width="1"/>
                        </g>
                    </svg>

                    <div class="absolute bottom-2 flex flex-col items-center">
                        <span class="text-5xl font-black text-white font-mono-num tracking-tight leading-none">1.6</span>
                        <span class="text-[11px] font-black text-emerald-400 tracking-widest uppercase mt-1.5">MEDIUM</span>
                        <span class="text-[9px] text-slate-400 mt-0.5">Last updated at: 11:30 AM</span>
                    </div>
                </div>

                <div class="w-full h-3 bg-slate-800 rounded-full flex overflow-hidden mt-3">
                    <div style="width: 73%;" class="bg-sky-400 h-full"></div>
                    <div style="width: 22%;" class="bg-emerald-400 h-full"></div>
                    <div style="width: 5%;" class="bg-amber-400 h-full"></div>
                </div>

                <div class="grid grid-cols-3 gap-2 w-full text-center text-xs pt-3">
                    <div class="bg-white/[0.02] p-2 rounded-xl">
                        <span class="text-sm font-bold text-white font-mono-num block">7:59</span>
                        <span class="text-[9px] text-sky-400 font-bold">■ LOW</span>
                    </div>
                    <div class="bg-white/[0.02] p-2 rounded-xl">
                        <span class="text-sm font-bold text-white font-mono-num block">2:14</span>
                        <span class="text-[9px] text-emerald-400 font-bold">■ MEDIUM</span>
                    </div>
                    <div class="bg-white/[0.02] p-2 rounded-xl">
                        <span class="text-sm font-bold text-white font-mono-num block">0:24</span>
                        <span class="text-[9px] text-amber-400 font-bold">■ HIGH</span>
                    </div>
                </div>
            </div>

        </div>

    </main>

    <!-- Bottom Navigation Bar (App Bar) -->
    <nav class="fixed bottom-0 left-0 right-0 border-t border-white/5 bg-[#0a0d14]/95 backdrop-blur-md safe-bottom z-50">
        <div class="max-w-md mx-auto flex items-center justify-around py-2 text-[10px] font-bold text-slate-500">
            <button onclick="navSwitch('overview')" id="nav-overview" class="bottom-nav-item active flex flex-col items-center space-y-1">
                <svg class="w-5 h-5 stroke-current fill-none" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/></svg>
                <span>Дашборд</span>
            </button>
            <button onclick="navSwitch('trends')" id="nav-trends" class="bottom-nav-item flex flex-col items-center space-y-1">
                <svg class="w-5 h-5 stroke-current fill-none" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 12l3-3 3 3 4-4M8 21l4-4 4 4M3 4h18M4 4h16v12a1 1 0 01-1 1H5a1 1 0 01-1-1V4z"/></svg>
                <span>Тренди</span>
            </button>
            <button onclick="navSwitch('workout')" id="nav-workout" class="bottom-nav-item flex flex-col items-center space-y-1">
                <svg class="w-5 h-5 stroke-current fill-none" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 18.657A8 8 0 016.343 7.343S7 9 9 10c0-2 .5-5 2.986-7C14 5 16.09 5.777 17.656 7.343A7.975 7.975 0 0120 13a7.975 7.975 0 01-2.343 5.657z"/></svg>
                <span>Зал</span>
            </button>
            <button onclick="navSwitch('sleep')" id="nav-sleep" class="bottom-nav-item flex flex-col items-center space-y-1">
                <svg class="w-5 h-5 stroke-current fill-none" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"/></svg>
                <span>Сон</span>
            </button>
            <button onclick="navSwitch('stress')" id="nav-stress" class="bottom-nav-item flex flex-col items-center space-y-1">
                <svg class="w-5 h-5 stroke-current fill-none" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>
                <span>Стрес</span>
            </button>
        </div>
    </nav>

    <!-- Embedded Scripts -->
    <script>
        const appPackage = {package_json};

        // Navigation tab switching
        function navSwitch(viewId) {{
            document.querySelectorAll('.view-section').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.bottom-nav-item').forEach(el => el.classList.remove('active'));
            
            const target = document.getElementById('view-' + viewId);
            if (target) target.classList.add('active');

            const navBtn = document.getElementById('nav-' + viewId);
            if (navBtn) navBtn.classList.add('active');
        }}

        // Automatic synchronization function
        async function triggerSync() {{
            const spin = document.getElementById('syncSpin');
            spin.classList.add('animate-spin');
            try {{
                const res = await fetch('/api/data');
                if (res.ok) {{
                    const freshData = await res.json();
                    document.getElementById('syncStatus').innerText = 'Оновлено щойно • ' + (freshData.status || 'OK');
                }}
            }} catch(e) {{
                document.getElementById('syncStatus').innerText = 'Локальний режим • Band 10';
            }} finally {{
                setTimeout(() => spin.classList.remove('animate-spin'), 600);
            }}
        }}

        // Register Service Worker for PWA
        if ('serviceWorker' in navigator) {{
            navigator.serviceWorker.register('sw.js').catch(() => {{}});
        }}

        // 1. Overview Dual Chart
        const ctxO = document.getElementById('pwaOverviewChart');
        if (ctxO) {{
            new Chart(ctxO.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appPackage.live.charts.day_dual.labels,
                    datasets: [
                        {{
                            label: 'Пульс (bpm)',
                            data: appPackage.live.charts.day_dual.hr,
                            borderColor: '#10b981',
                            backgroundColor: 'rgba(16, 185, 129, 0.05)',
                            borderWidth: 2,
                            pointRadius: 0,
                            tension: 0.25,
                            yAxisID: 'yHR',
                            fill: true
                        }},
                        {{
                            label: 'Кроки',
                            data: appPackage.live.charts.day_dual.steps,
                            borderColor: '#38bdf8',
                            borderWidth: 2,
                            borderDash: [3, 3],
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
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }}, ticks: {{ color: '#64748b', maxTicksLimit: 6, font: {{ size: 9 }} }} }},
                        yHR: {{ type: 'linear', position: 'left', min: 45, max: 135, grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: '#10b981', font: {{ size: 9 }} }} }},
                        ySteps: {{ type: 'linear', position: 'right', min: 0, max: 6000, grid: {{ drawOnChartArea: false }}, ticks: {{ color: '#38bdf8', font: {{ size: 9 }} }} }}
                    }}
                }}
            }});
        }}

        // 2. Multi-Day History Chart (Trends)
        const ctxH = document.getElementById('pwaHistoryChart');
        if (ctxH && appPackage.history.history_timeline) {{
            const hLabels = appPackage.history.history_timeline.map(d => d.date.slice(5));
            const hRecovery = appPackage.history.history_timeline.map(d => d.recovery_score);
            const hStrain = appPackage.history.history_timeline.map(d => d.day_strain);

            new Chart(ctxH.getContext('2d'), {{
                type: 'bar',
                data: {{
                    labels: hLabels,
                    datasets: [
                        {{
                            type: 'bar',
                            label: 'Recovery (%)',
                            data: hRecovery,
                            backgroundColor: '#10b981',
                            borderRadius: 6,
                            yAxisID: 'yRec'
                        }},
                        {{
                            type: 'line',
                            label: 'Strain',
                            data: hStrain,
                            borderColor: '#3b82f6',
                            borderWidth: 2.5,
                            pointRadius: 4,
                            yAxisID: 'yStr'
                        }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{ legend: {{ display: false }} }},
                    scales: {{
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }}, ticks: {{ color: '#64748b', font: {{ size: 10 }} }} }},
                        yRec: {{ type: 'linear', position: 'left', min: 0, max: 100, grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: '#10b981', font: {{ size: 9 }} }} }},
                        yStr: {{ type: 'linear', position: 'right', min: 0, max: 21, grid: {{ drawOnChartArea: false }}, ticks: {{ color: '#3b82f6', font: {{ size: 9 }} }} }}
                    }}
                }}
            }});
        }}

        // 3. Workout Dual Chart
        const ctxW = document.getElementById('pwaWorkoutChart');
        if (ctxW) {{
            new Chart(ctxW.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appPackage.live.workout_advanced.chart_dual_strain.labels,
                    datasets: [
                        {{
                            label: 'Пульс під час сетів (bpm)',
                            data: appPackage.live.workout_advanced.chart_dual_strain.hr,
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
                            data: appPackage.live.workout_advanced.chart_dual_strain.cum_strain,
                            borderColor: '#ef4444',
                            borderWidth: 2,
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
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }}, ticks: {{ color: '#64748b', maxTicksLimit: 6, font: {{ size: 9 }} }} }},
                        yHR: {{ type: 'linear', position: 'left', min: 80, max: 135, grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: '#f59e0b', font: {{ size: 9 }} }} }},
                        yStrain: {{ type: 'linear', position: 'right', min: 0, max: 16, grid: {{ drawOnChartArea: false }}, ticks: {{ color: '#ef4444', font: {{ size: 9 }} }} }}
                    }}
                }}
            }});
        }}

        // 4. Power split
        const ctxP = document.getElementById('pwaPowerChart');
        if (ctxP) {{
            new Chart(ctxP.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: appPackage.live.workout_advanced.chart_aerobic_anaerobic.labels,
                    datasets: [
                        {{ label: 'Аеробна база (%)', data: appPackage.live.workout_advanced.chart_aerobic_anaerobic.aerobic, borderColor: '#14b8a6', borderWidth: 2, pointRadius: 0, fill: true, backgroundColor: 'rgba(20, 184, 166, 0.1)' }},
                        {{ label: 'Анаеробний спалах (%)', data: appPackage.live.workout_advanced.chart_aerobic_anaerobic.anaerobic, borderColor: '#f43f5e', borderWidth: 2, pointRadius: 0, fill: true, backgroundColor: 'rgba(244, 63, 94, 0.1)' }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{ legend: {{ display: false }} }},
                    scales: {{
                        x: {{ display: false }},
                        y: {{ min: 0, max: 80, grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: '#64748b', font: {{ size: 9 }} }} }}
                    }}
                }}
            }});
        }}

        // 5. Sleep Chart
        const ctxS = document.getElementById('pwaSleepChart');
        if (ctxS) {{
            const labelsS = appPackage.live.sleep.hypnogram.map(p => p.t);
            const lvlsS = appPackage.live.sleep.hypnogram.map(p => p.lvl);
            const colorsS = appPackage.live.sleep.hypnogram.map(p => p.color);
            const hrsS = appPackage.live.sleep.hypnogram.map(p => p.hr);

            new Chart(ctxS.getContext('2d'), {{
                data: {{
                    labels: labelsS,
                    datasets: [
                        {{
                            type: 'bar',
                            label: 'Фаза',
                            data: lvlsS,
                            backgroundColor: colorsS,
                            borderRadius: 3,
                            barPercentage: 1.0,
                            categoryPercentage: 1.0,
                            yAxisID: 'yStage',
                            order: 2
                        }},
                        {{
                            type: 'line',
                            label: 'Пульс (bpm)',
                            data: hrsS,
                            borderColor: '#fbbf24',
                            borderWidth: 2.2,
                            pointRadius: 0,
                            tension: 0.25,
                            yAxisID: 'yHR',
                            order: 1
                        }}
                    ]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{ legend: {{ display: false }} }},
                    scales: {{
                        x: {{ grid: {{ color: 'rgba(255,255,255,0.03)' }}, ticks: {{ color: '#64748b', maxTicksLimit: 6, font: {{ size: 9 }} }} }},
                        yStage: {{
                            type: 'linear', position: 'left', min: 0, max: 4.5,
                            grid: {{ color: 'rgba(255,255,255,0.05)' }},
                            ticks: {{
                                stepSize: 1, color: '#94a3b8', font: {{ size: 9, weight: 'bold' }},
                                callback: function(v) {{
                                    const m = {{ 4: 'Пробудж.', 3: 'REM', 2: 'Легкий', 1: 'Глибокий' }};
                                    return m[v] || '';
                                }}
                            }}
                        }},
                        yHR: {{
                            type: 'linear', position: 'right', min: 45, max: 85,
                            grid: {{ drawOnChartArea: false }},
                            ticks: {{ color: '#fbbf24', font: {{ size: 9 }} }}
                        }}
                    }}
                }}
            }});
        }}
    </script>
</body>
</html>
"""

with open('/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/index.html', 'w') as f:
    f.write(html_content)

print("Generated PWA index.html for standalone mobile app installation!")
