import argparse
import sys
from datetime import datetime
from db_reader import GadgetbridgeReader
from recovery_engine import HypertrophyRecoveryEngine

def main():
    parser = argparse.ArgumentParser(description="Аналізатор даних Huawei Band 10 для гіпертрофії та відновлення")
    parser.add_argument("db_path", help="Шлях до файлу Gadgetbridge.db")
    args = parser.parse_args()

    reader = GadgetbridgeReader(args.db_path)
    engine = HypertrophyRecoveryEngine()

    print("=" * 60)
    print("      HUAWEI BAND 10 — ЗВІТ ДЛЯ СИЛОВИХ ТРЕНУВАНЬ")
    print("=" * 60)

    # 1. Пристрій
    device = reader.get_device_info()
    if device:
        print(f"Пристрій: {device.get('NAME')} ({device.get('MODEL')}) | MAC: {device.get('IDENTIFIER')}")
    else:
        print("Пристрій не знайдено в базі!")

    # 2. Батарея
    battery = reader.get_battery_history()
    if battery:
        latest_bat = battery[-1]
        print(f"Заряд батареї: {latest_bat['level']}% (зафіксовано {latest_bat['datetime'].strftime('%H:%M:%S')})")

    # 3. Активність і пульс
    samples = reader.get_activity_samples()
    print(f"\nЗагальна кількість хвилинних замірів: {len(samples)}")

    hr_values = [s["heart_rate"] for s in samples if s["heart_rate"] is not None]
    spo2_values = [s["spo2"] for s in samples if s["spo2"] is not None]
    total_steps = sum(s["steps"] for s in samples)

    if hr_values:
        print(f"Пульс: поточний/останній = {hr_values[-1]} bpm | мін = {min(hr_values)} bpm | макс = {max(hr_values)} bpm | середній = {sum(hr_values)/len(hr_values):.1f} bpm")
    else:
        print("Пульс: вимірювань поки немає або браслет не надягнутий.")

    if spo2_values:
        print(f"SpO2 (кисень): останній = {spo2_values[-1]}% | сер = {sum(spo2_values)/len(spo2_values):.1f}%")

    # 4. NEAT (активність)
    neat_report = engine.evaluate_neat_activity(total_steps)
    print("\n--- NEAT (Позатренувальна активність) ---")
    print(f"Кроки: {neat_report['steps']} (Статус: {neat_report['status']})")
    print(f"Порада: {neat_report['advice']}")

    # 5. Готовність до залу (демо-розрахунок на основі наявного або тестового baseline)
    print("\n--- ГОТОВНІСТЬ ДО ТРЕНУВАННЯ (READINESS) ---")
    if hr_values:
        # Для демонстрації візьмемо поточний RHR як середнє найнижчих значень або мінімум
        sample_rhr = min(hr_values)
        demo_baseline = 60.0  # Умовний базовий пульс (користувач потім накопичить власний)
        readiness = engine.assess_readiness(current_night_rhr=sample_rhr, baseline_rhr=demo_baseline)
        print(f"Оцінка відновлення: {readiness['score']}/100 ({readiness['status']})")
        print(f"Поточний RHR: {readiness['current_rhr']} bpm vs Норма: {readiness['baseline_rhr']} bpm (Дельта: {readiness['delta_bpm']:+} bpm)")
        print(f"Рекомендація для залу: {readiness['recommendation']}")
    else:
        print("Недостатньо замірів пульсу для оцінки готовності.")

    print("=" * 60)

if __name__ == "__main__":
    main()
