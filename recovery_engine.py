import statistics
from typing import List, Dict, Any, Optional

class HypertrophyRecoveryEngine:
    """
    Analyzes telemetry data specifically tailored for strength training,
    hypertrophy (muscle gain), and autonomic recovery.
    """

    def __init__(self, target_steps_range: tuple = (7000, 10000), target_sleep_hours: float = 8.0):
        self.target_steps_min, self.target_steps_max = target_steps_range
        self.target_sleep_hours = target_sleep_hours

    def calculate_rhr_baseline(self, night_hr_values: List[int]) -> Optional[float]:
        """
        Calculates the true resting heart rate baseline from night readings.
        We use median (or 20th percentile) to resist movement spikes during sleep.
        """
        valid_hr = [hr for hr in night_hr_values if hr and hr > 0]
        if not valid_hr:
            return None
        return statistics.median(valid_hr)

    def assess_readiness(self, current_night_rhr: Optional[float], baseline_rhr: Optional[float], 
                         sleep_duration_hours: Optional[float] = None) -> Dict[str, Any]:
        """
        Evaluates CNS / physiological readiness for hypertrophy training:
        - Elevated RHR (+3..+5 bpm above baseline) indicates unfinished recovery / high systemic fatigue.
        - Depressed RHR (significantly below baseline with fatigue) can indicate parasympathetic overreaching.
        - Optimal RHR (within +/- 2 bpm of baseline) indicates readiness for heavy lifting (high RPE/low RIR).
        """
        if current_night_rhr is None or baseline_rhr is None:
            return {
                "score": None,
                "status": "Недостатньо даних",
                "recommendation": "Потрібно більше нічних замірів для розрахунку вашої норми (baseline)."
            }

        delta = current_night_rhr - baseline_rhr

        # Basic readiness scoring logic
        if delta <= 2 and delta >= -2:
            status = "Відмінно (Зелена зона)"
            gym_plan = "ЦНС відновлена. Можна тренуватися у звичному темпі або робити прогресивне перевантаження (RIR 1-2)."
            score = 90
        elif delta > 2 and delta <= 5:
            status = "Помірне навантаження (Жовта зона)"
            gym_plan = "Пульс трохи підвищений (+{:.1f} bpm). Організм ще відновлюється. Уникайте тренувань до відмови, тримайте запас RIR 2-3.".format(delta)
            score = 70
        elif delta > 5:
            status = "Висока втома (Помаранчева/Червона зона)"
            gym_plan = "Пульс значно вище норми (+{:.1f} bpm). Системний стрес підвищений. Рекомендується легке тренування (делоад / пампінг) або день повного відпочинку.".format(delta)
            score = 45
        else: # delta < -2 (significantly low)
            status = "Можливе перевантаження"
            gym_plan = "Незвично низький пульс. Слідкуйте за самопочуттям під час розминки. Якщо відчувається слабкість — зменшіть робочі ваги."
            score = 65

        # Factor in sleep duration if present
        if sleep_duration_hours is not None:
            sleep_deficit = self.target_sleep_hours - sleep_duration_hours
            if sleep_deficit > 1.5:
                score = max(30, score - 20)
                gym_plan += f" Додатково: дефіцит сну {sleep_deficit:.1f} год, знижена швидкість реакції та відновлення м'язів."

        return {
            "score": score,
            "status": status,
            "current_rhr": current_night_rhr,
            "baseline_rhr": baseline_rhr,
            "delta_bpm": round(delta, 1),
            "recommendation": gym_plan
        }

    def evaluate_neat_activity(self, daily_steps: int) -> Dict[str, Any]:
        """
        Monitors Non-Exercise Activity Thermogenesis (NEAT) for muscle building:
        - Too low (<5000): sedentary, bad nutrient partitioning.
        - Ideal (7000-10000): great metabolic health without burning precious muscle-building calories.
        - Too high (>15000): danger of blunting caloric surplus, needs carb replenishment.
        """
        if daily_steps < self.target_steps_min:
            advice = f"Кроків ({daily_steps}) менше цільового мінімуму ({self.target_steps_min}). Коротка прогулянка покращить чутливість до інсуліну та доставку поживних речовин."
            status = "Низька"
        elif daily_steps <= self.target_steps_max:
            advice = f"Чудовий діапазон ({daily_steps} кроків). Оптимально для здоров'я серця без зайвого спалювання калорійного профіциту."
            status = "Оптимальна"
        else:
            advice = f"Висока активність ({daily_steps} кроків). Зверніть увагу: підвищена витрата енергії, додайте 200-400 ккал (переважно складні вуглеводи), щоб не втрачати темп набору маси."
            status = "Підвищена"

        return {
            "steps": daily_steps,
            "status": status,
            "advice": advice
        }
