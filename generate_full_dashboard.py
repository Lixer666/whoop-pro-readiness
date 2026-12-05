import sys
import os
import json

sys.path.append("/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer")
from advanced_whoop_engine import compute_advanced_whoop_metrics

def generate_full_dashboard(db_path: str, output_path: str):
    data = compute_advanced_whoop_metrics(db_path)
    data_json = json.dumps(data)

    html = f"""<!DOCTYPE html>
<html lang="uk" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WHOOP 4.0 Neural Core | Huawei Band 10 Intelligence</title>
    <!-- Tailwind CSS -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- Chart.js with plugins -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        body {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            background-color: #080a0f;
            color: #e2e8f0;
        }}
        .font-mono-num {{
            font-family: 'Space Grotesk', sans-serif;
        }}
        .whoop-panel {{
            background: linear-gradient(160deg, #121620 0%, #0d1017 100%);
            border: 1px solid rgba(255, 255, 255, 0.07);
            box-shadow: 0 12px 30px -10px rgba(0, 0, 0, 0.7);
        }}
        .green-glow {{
            box-shadow: 0 0 35px -8px rgba(16, 185, 129, 0.3);
            border-color: rgba(16, 185, 129, 0.25);
        }}
        .blue-glow {{
            box-shadow: 0 0 35px -8px rgba(59, 130, 246, 0.3);
            border-color: rgba(59, 130, 246, 0.25);
        }}
        .purple-glow {{
            box-shadow: 0 0 35px -8px rgba(168, 85, 247, 0.3);
            border-color: rgba(168, 85, 247, 0.25);
        }}
        .progress-ring-circle {{
            transition: stroke-dashoffset 1s ease-in-out;
            transform: rotate(-90deg);
            transform-origin: 50% 50%;
        }}
    </style>
</head>
<body class="min-h-screen pb-24 antialiased selection:bg-emerald-500 selection:text-black">

    <!-- Top Navigation Bar -->
    <header class="border-b border-white/5 sticky top-0 z-50 bg-[#080a0f]/90 backdrop-blur-md">
        <div class="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
            <div class="flex items-center space-x-3">
                <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-emerald-500 via-teal-400 to-cyan-300 flex items-center justify-center font-extrabold text-black text-base shadow-lg shadow-emerald-500/20">
                    W
                </div>
                <div>
                    <div class="flex items-center space-x-2">
                        <span class="font-extrabold text-lg tracking-wider text-white">WHOOP <span class="text-emerald-400 font-light">INTELLIGENCE</span></span>
                        <span class="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-white/10 text-slate-300 border border-white/10">Band 10 Engine</span>
                    </div>
                </div>
            </div>

            <div class="flex items-center space-x-4 text-xs">
                <div class="flex items-center space-x-2 bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 px-3 py-1 rounded-full font-medium">
                    <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                    <span>Датчики синхронізовано</span>
                </div>
                <div class="text-slate-400 font-mono-num flex items-center space-x-1">
                    <span>🔋</span>
                    <span>{data['battery']}%</span>
                </div>
            </div>
        </div>
    </header>

    <main class="max-w-6xl mx-auto px-4 sm:px-6 pt-8">

        <!-- Banner: Whoop Algorithms Insight -->
        <div class="mb-8 p-4 rounded-2xl bg-gradient-to-r from-emerald-950/40 via-blue-950/30 to-purple-950/40 border border-white/10 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
            <div class="flex items-center space-x-3.5">
                <div class="text-2xl">🧠</div>
                <div>
                    <h4 class="text-sm font-bold text-white tracking-wide">Алгоритмічна обробка замість звичайних фактів</h4>
                    <p class="text-xs text-slate-400 mt-0.5">Працюють модулі <strong>Strength Trainer (Muscular Load)</strong>, <strong>Sleep Need Algorithm</strong> та <strong>Strain Coach</strong> на базі вашого 14-денного baseline.</p>
                </div>
            </div>
            <div class="flex items-center space-x-2 text-xs font-semibold">
                <span class="px-2.5 py-1 rounded-lg bg-white/5 border border-white/10 text-emerald-300">HRV: {data['recovery']['hrv']} ms ({data['recovery']['hrv_delta']})</span>
                <span class="px-2.5 py-1 rounded-lg bg-white/5 border border-white/10 text-blue-300">RHR: {data['recovery']['rhr']} bpm ({data['recovery']['rhr_delta']})</span>
            </div>
        </div>

        <!-- 3 Pillars: Recovery, Strain Coach, Sleep Coach -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">

            <!-- 1. RECOVERY PILLAR -->
            <div class="whoop-panel rounded-3xl p-6 green-glow relative flex flex-col justify-between">
                <div>
                    <div class="flex items-center justify-between mb-2">
                        <span class="text-xs font-bold uppercase tracking-widest text-emerald-400">1. ВІДНОВЛЕННЯ (RECOVERY)</span>
                        <span class="text-[11px] font-semibold px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300">ЗЕЛЕНА ЗОНА</span>
                    </div>
                    <p class="text-xs text-slate-400">Стан вегетативної нервової системи (ВНС)</p>

                    <!-- Circular Gauge -->
                    <div class="flex items-center justify-center my-6">
                        <div class="relative w-44 h-44">
                            <svg class="w-full h-full" viewBox="0 0 100 100">
                                <circle cx="50" cy="50" r="40" stroke="rgba(255,255,255,0.06)" stroke-width="8" fill="transparent"/>
                                <circle class="progress-ring-circle" cx="50" cy="50" r="40" stroke="#10b981" stroke-width="8"
                                        stroke-dasharray="251.2" stroke-dashoffset="{round(251.2 * (1 - data['recovery']['score']/100))}"
                                        stroke-linecap="round" fill="transparent"/>
                            </svg>
                            <div class="absolute inset-0 flex flex-col items-center justify-center">
                                <span class="text-5xl font-extrabold text-white font-mono-num tracking-tight">{data['recovery']['score']}<span class="text-2xl text-emerald-400 font-bold">%</span></span>
                                <span class="text-[10px] font-bold text-emerald-400 uppercase tracking-widest mt-1">ОПТИМАЛЬНО</span>
                            </div>
                        </div>
                    </div>

                    <!-- Autonomic Nervous System Insight -->
                    <div class="space-y-2.5 text-xs">
                        <div class="bg-white/[0.03] p-3 rounded-xl border border-white/5 flex items-center justify-between">
                            <span class="text-slate-400">Варіабельність (HRV rmssd)</span>
                            <span class="font-bold text-white font-mono-num">{data['recovery']['hrv']} ms <span class="text-emerald-400 text-[10px] ml-1">{data['recovery']['hrv_delta']}</span></span>
                        </div>
                        <div class="bg-white/[0.03] p-3 rounded-xl border border-white/5 flex items-center justify-between">
                            <span class="text-slate-400">Пульс у глибокому сні (RHR)</span>
                            <span class="font-bold text-white font-mono-num">{data['recovery']['rhr']} bpm <span class="text-emerald-400 text-[10px] ml-1">{data['recovery']['rhr_delta']}</span></span>
                        </div>
                    </div>
                </div>

                <div class="mt-4 pt-4 border-t border-white/5">
                    <p class="text-xs text-emerald-300 leading-relaxed font-medium">
                        🛡️ <strong>{data['recovery']['ans_state']}</strong>
                    </p>
                </div>
            </div>

            <!-- 2. STRAIN COACH PILLAR -->
            <div class="whoop-panel rounded-3xl p-6 blue-glow relative flex flex-col justify-between">
                <div>
                    <div class="flex items-center justify-between mb-2">
                        <span class="text-xs font-bold uppercase tracking-widest text-blue-400">2. STRAIN COACH (НАВАНТАЖЕННЯ)</span>
                        <span class="text-[11px] font-semibold px-2 py-0.5 rounded bg-blue-500/20 text-blue-300">ШКАЛА 0-21</span>
                    </div>
                    <p class="text-xs text-slate-400">Кардіо + М'язовий стрес (Muscular Load)</p>

                    <!-- Circular Gauge -->
                    <div class="flex items-center justify-center my-6">
                        <div class="relative w-44 h-44">
                            <svg class="w-full h-full" viewBox="0 0 100 100">
                                <circle cx="50" cy="50" r="40" stroke="rgba(255,255,255,0.06)" stroke-width="8" fill="transparent"/>
                                <circle class="progress-ring-circle" cx="50" cy="50" r="40" stroke="#3b82f6" stroke-width="8"
                                        stroke-dasharray="251.2" stroke-dashoffset="{round(251.2 * (1 - data['strain_coach']['current_strain']/21))}"
                                        stroke-linecap="round" fill="transparent"/>
                            </svg>
                            <div class="absolute inset-0 flex flex-col items-center justify-center">
                                <span class="text-5xl font-extrabold text-white font-mono-num tracking-tight">{data['strain_coach']['current_strain']}</span>
                                <span class="text-[10px] font-bold text-blue-400 uppercase tracking-widest mt-1">ЦІЛЬ: {data['strain_coach']['target_range']}</span>
                            </div>
                        </div>
                    </div>

                    <!-- Muscular vs Cardiovascular Breakdown -->
                    <div class="space-y-2.5 text-xs">
                        <div class="bg-white/[0.03] p-3 rounded-xl border border-white/5 flex items-center justify-between">
                            <div>
                                <span class="text-slate-400 block">М'язове навантаження (Strength)</span>
                                <span class="text-[10px] text-slate-500">Механічний стрес волокон</span>
                            </div>
                            <span class="font-bold text-amber-400 font-mono-num text-sm">{data['strain_coach']['muscular_load']} / 10</span>
                        </div>
                        <div class="bg-white/[0.03] p-3 rounded-xl border border-white/5 flex items-center justify-between">
                            <div>
                                <span class="text-slate-400 block">Кардіо-навантаження</span>
                                <span class="text-[10px] text-slate-500">Пульсовий інтеграл TRIMP</span>
                            </div>
                            <span class="font-bold text-blue-400 font-mono-num text-sm">{data['strain_coach']['cardio_strain']} / 21</span>
                        </div>
                    </div>
                </div>

                <div class="mt-4 pt-4 border-t border-white/5">
                    <p class="text-xs text-blue-300 leading-relaxed font-medium">
                        🎯 <strong>Статус Strain:</strong> {data['strain_coach']['status']}.
                    </p>
                </div>
            </div>

            <!-- 3. SLEEP COACH PILLAR -->
            <div class="whoop-panel rounded-3xl p-6 purple-glow relative flex flex-col justify-between">
                <div>
                    <div class="flex items-center justify-between mb-2">
                        <span class="text-xs font-bold uppercase tracking-widest text-purple-400">3. SLEEP NEED (ПОТРЕБА В СНІ)</span>
                        <span class="text-[11px] font-semibold px-2 py-0.5 rounded bg-purple-500/20 text-purple-300">{data['sleep_coach']['performance_score']}% ПОКРИТТЯ</span>
                    </div>
                    <p class="text-xs text-slate-400">Динамічний розрахунок під гіпертрофію</p>

                    <!-- Circular Gauge -->
                    <div class="flex items-center justify-center my-6">
                        <div class="relative w-44 h-44">
                            <svg class="w-full h-full" viewBox="0 0 100 100">
                                <circle cx="50" cy="50" r="40" stroke="rgba(255,255,255,0.06)" stroke-width="8" fill="transparent"/>
                                <circle class="progress-ring-circle" cx="50" cy="50" r="40" stroke="#a855f7" stroke-width="8"
                                        stroke-dasharray="251.2" stroke-dashoffset="{round(251.2 * (1 - data['sleep_coach']['performance_score']/100))}"
                                        stroke-linecap="round" fill="transparent"/>
                            </svg>
                            <div class="absolute inset-0 flex flex-col items-center justify-center">
                                <span class="text-4xl font-extrabold text-white font-mono-num tracking-tight">{data['sleep_coach']['actual_hours']}</span>
                                <span class="text-[10px] font-bold text-purple-400 uppercase tracking-widest mt-1">З {data['sleep_coach']['need_breakdown']['total_need']} ПОТРІБНИХ</span>
                            </div>
                        </div>
                    </div>

                    <!-- Sleep Need Algorithm Breakdown -->
                    <div class="space-y-1.5 text-xs bg-white/[0.03] p-3 rounded-xl border border-white/5">
                        <div class="flex justify-between text-slate-400">
                            <span>Базовий сон організму:</span>
                            <span class="text-white font-mono-num font-semibold">{data['sleep_coach']['need_breakdown']['baseline']}</span>
                        </div>
                        <div class="flex justify-between text-slate-400">
                            <span>+ Добавка за силове навантаження:</span>
                            <span class="text-amber-400 font-mono-num font-semibold">{data['sleep_coach']['need_breakdown']['strain_debt']}</span>
                        </div>
                        <div class="flex justify-between text-slate-400">
                            <span>+ Накопичений борг сну (Sleep Debt):</span>
                            <span class="text-red-400 font-mono-num font-semibold">{data['sleep_coach']['need_breakdown']['sleep_debt']}</span>
                        </div>
                    </div>
                </div>

                <div class="mt-4 pt-4 border-t border-white/5">
                    <p class="text-xs text-purple-300 leading-relaxed font-medium">
                        💤 <strong>Залишковий борг:</strong> {data['sleep_coach']['debt_remaining']}. Рекомендовано лягти спати на 30 хв раніше сьогодні.
                    </p>
                </div>
            </div>

        </div>

        <!-- Section 2: Interactive Real Charts (Workout & Sleep) -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-10">

            <!-- Chart 1: Workout Heart Rate & Strain Intensity -->
            <div class="whoop-panel rounded-3xl p-6">
                <div class="flex items-center justify-between mb-4">
                    <div>
                        <div class="flex items-center space-x-2">
                            <span class="w-2.5 h-2.5 rounded-full bg-amber-400"></span>
                            <h3 class="text-base font-bold text-white tracking-wide">{data['workout']['title']}</h3>
                        </div>
                        <span class="text-xs text-slate-400 mt-0.5 block">{data['workout']['time_range']} | {data['workout']['calories']} ккал</span>
                    </div>
                    <div class="text-right">
                        <span class="text-[11px] text-slate-400 block">Піковий пульс</span>
                        <span class="text-lg font-bold text-red-400 font-mono-num">{data['workout']['max_hr']} bpm</span>
                    </div>
                </div>

                <div class="h-64 w-full relative">
                    <canvas id="workoutChart"></canvas>
                </div>

                <div class="grid grid-cols-3 gap-3 mt-4 pt-4 border-t border-white/5 text-center text-xs">
                    <div class="bg-white/[0.02] p-2 rounded-xl">
                        <span class="text-slate-400 block text-[10px]">Середній пульс</span>
                        <span class="font-bold text-white font-mono-num text-sm">{data['workout']['avg_hr']} bpm</span>
                    </div>
                    <div class="bg-white/[0.02] p-2 rounded-xl">
                        <span class="text-slate-400 block text-[10px]">Пульс у паузах</span>
                        <span class="font-bold text-emerald-400 font-mono-num text-sm">{data['workout']['min_hr']} bpm</span>
                    </div>
                    <div class="bg-white/[0.02] p-2 rounded-xl">
                        <span class="text-slate-400 block text-[10px]">Час у Зонах 1-2</span>
                        <span class="font-bold text-blue-400 font-mono-num text-sm">{round(data['workout']['zones']['z1'] + data['workout']['zones']['z2'], 1)} хв</span>
                    </div>
                </div>
            </div>

            <!-- Chart 2: Sleep Hypnogram (Architecture) -->
            <div class="whoop-panel rounded-3xl p-6">
                <div class="flex items-center justify-between mb-4">
                    <div>
                        <div class="flex items-center space-x-2">
                            <span class="w-2.5 h-2.5 rounded-full bg-purple-400"></span>
                            <h3 class="text-base font-bold text-white tracking-wide">Гіпнограма (Фази сну)</h3>
                        </div>
                        <span class="text-xs text-slate-400 mt-0.5 block">Ефективність: {data['sleep_coach']['efficiency']}% | Засинання: {data['sleep_coach']['latency']} хв</span>
                    </div>
                    <div class="text-right">
                        <span class="text-[11px] text-slate-400 block">Глибокий сон (Гормон росту)</span>
                        <span class="text-lg font-bold text-purple-400 font-mono-num">{data['sleep_coach']['deep_min']} хв</span>
                    </div>
                </div>

                <div class="h-64 w-full relative">
                    <canvas id="sleepChart"></canvas>
                </div>

                <div class="grid grid-cols-4 gap-2 mt-4 pt-4 border-t border-white/5 text-center text-xs">
                    <div class="bg-purple-950/20 border border-purple-500/20 p-2 rounded-xl">
                        <span class="text-purple-400 block text-[10px]">Глибокий</span>
                        <span class="font-bold text-white font-mono-num">{data['sleep_coach']['deep_min']} хв</span>
                    </div>
                    <div class="bg-blue-950/20 border border-blue-500/20 p-2 rounded-xl">
                        <span class="text-blue-400 block text-[10px]">REM (Швидкий)</span>
                        <span class="font-bold text-white font-mono-num">{data['sleep_coach']['rem_min']} хв</span>
                    </div>
                    <div class="bg-cyan-950/20 border border-cyan-500/20 p-2 rounded-xl">
                        <span class="text-cyan-400 block text-[10px]">Легкий</span>
                        <span class="font-bold text-white font-mono-num">{data['sleep_coach']['light_min']} хв</span>
                    </div>
                    <div class="bg-red-950/20 border border-red-500/20 p-2 rounded-xl">
                        <span class="text-red-400 block text-[10px]">Пробудження</span>
                        <span class="font-bold text-white font-mono-num">{data['sleep_coach']['awake_min']} хв</span>
                    </div>
                </div>
            </div>

        </div>

        <!-- Section 3: Training Decision & Daily Context -->
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">

            <!-- Hypertrophy Directive -->
            <div class="whoop-panel rounded-3xl p-6">
                <span class="text-[11px] font-bold uppercase tracking-wider text-emerald-400 block mb-1">ДИРЕКТИВА НА СЬОГОДНІ</span>
                <h3 class="text-lg font-bold text-white mb-3">Як тренуватися під це відновлення</h3>
                <div class="p-4 rounded-2xl bg-emerald-500/10 border border-emerald-500/20 text-xs text-emerald-200 leading-relaxed">
                    {data['recovery']['gym_action']}
                </div>
                <div class="mt-4 flex items-center justify-between text-xs text-slate-400">
                    <span>Рекомендований запас (RIR):</span>
                    <span class="font-bold text-white font-mono-num">1 - 2 повторення до відмови</span>
                </div>
            </div>

            <!-- NEAT & Energy Balance -->
            <div class="whoop-panel rounded-3xl p-6">
                <span class="text-[11px] font-bold uppercase tracking-wider text-blue-400 block mb-1">МЕТАБОЛІЧНИЙ БАЛАНС (NEAT)</span>
                <h3 class="text-lg font-bold text-white mb-3">Контроль витрати енергії</h3>
                <div class="p-4 rounded-2xl bg-blue-500/10 border border-blue-500/20 text-xs text-blue-200 leading-relaxed">
                    {data['neat']['advice']}
                </div>
                <div class="mt-4 flex items-center justify-between text-xs text-slate-400">
                    <span>Середній рівень стресу за добу:</span>
                    <span class="font-bold text-emerald-400 font-mono-num">{data['neat']['avg_stress']} / 100 (Низький)</span>
                </div>
            </div>

        </div>

    </main>

    <!-- Embedded Scripts with Robust Chart Rendering -->
    <script>
        const whoop = {data_json};

        // 1. WORKOUT HEART RATE CHART
        const ctxW = document.getElementById('workoutChart');
        if (ctxW) {{
            const labelsW = whoop.charts.workout_hr.map(p => p.t);
            const dataW = whoop.charts.workout_hr.map(p => p.hr);

            new Chart(ctxW.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: labelsW,
                    datasets: [{{
                        label: 'Пульс (bpm)',
                        data: dataW,
                        borderColor: '#f59e0b',
                        backgroundColor: 'rgba(245, 158, 11, 0.1)',
                        borderWidth: 2,
                        fill: true,
                        pointRadius: 0,
                        pointHoverRadius: 5,
                        tension: 0.25
                    }}]
                }},
                options: {{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {{
                        legend: {{ display: false }},
                        tooltip: {{
                            backgroundColor: '#111827',
                            borderColor: 'rgba(255,255,255,0.1)',
                            borderWidth: 1,
                            callbacks: {{
                                label: (c) => ` Пульс: ${{c.parsed.y}} bpm`
                            }}
                        }}
                    }},
                    scales: {{
                        x: {{
                            grid: {{ color: 'rgba(255, 255, 255, 0.03)' }},
                            ticks: {{ color: '#64748b', maxTicksLimit: 8, font: {{ size: 10 }} }}
                        }},
                        y: {{
                            min: 80,
                            max: 135,
                            grid: {{ color: 'rgba(255, 255, 255, 0.06)' }},
                            ticks: {{ color: '#64748b', font: {{ size: 10 }} }}
                        }}
                    }}
                }}
            }});
        }}

        // 2. SLEEP HYPNOGRAM CHART
        const ctxS = document.getElementById('sleepChart');
        if (ctxS) {{
            const labelsS = whoop.charts.hypnogram.map(p => p.t);
            const dataS = whoop.charts.hypnogram.map(p => p.lvl);

            new Chart(ctxS.getContext('2d'), {{
                type: 'line',
                data: {{
                    labels: labelsS,
                    datasets: [{{
                        label: 'Фаза',
                        data: dataS,
                        borderColor: '#a855f7',
                        backgroundColor: 'rgba(168, 85, 247, 0.12)',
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
                            backgroundColor: '#111827',
                            borderColor: 'rgba(255,255,255,0.1)',
                            borderWidth: 1,
                            callbacks: {{
                                label: (c) => {{
                                    const m = {{ 4: 'Пробудження', 3: 'REM (Швидкий)', 2: 'Легкий сон', 1: 'Глибокий сон' }};
                                    return ` Фаза: ${{m[c.parsed.y] || 'Легкий'}}`;
                                }}
                            }}
                        }}
                    }},
                    scales: {{
                        x: {{
                            grid: {{ color: 'rgba(255, 255, 255, 0.03)' }},
                            ticks: {{ color: '#64748b', maxTicksLimit: 8, font: {{ size: 10 }} }}
                        }},
                        y: {{
                            min: 0.5,
                            max: 4.5,
                            grid: {{ color: 'rgba(255, 255, 255, 0.06)' }},
                            ticks: {{
                                stepSize: 1,
                                color: '#94a3b8',
                                font: {{ size: 10, weight: 'bold' }},
                                callback: function(val) {{
                                    const m = {{ 4: 'Пробудження', 3: 'REM', 2: 'Легкий', 1: 'Глибокий' }};
                                    return m[val] || '';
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
    print(f"Generated advanced dashboard at: {output_path}")

if __name__ == "__main__":
    db = "/home/lixer/.gemini/antigravity/brain/ab17f224-5523-4627-8122-ee4d50c842ac/.user_uploaded/media_1794558382268_db1292d8.db"
    out = "/home/lixer/.gemini/antigravity/scratch/huawei_fitness_analyzer/whoop_dashboard.html"
    generate_full_dashboard(db, out)
