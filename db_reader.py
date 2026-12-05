import sqlite3
from datetime import datetime
from typing import List, Dict, Any, Optional

class GadgetbridgeReader:
    """Reads and parses telemetry data from Gadgetbridge SQLite database."""

    def __init__(self, db_path: str):
        self.db_path = db_path

    def _get_connection(self) -> sqlite3.Connection:
        # Open in read-only URI mode to prevent any locking or accidental mutations
        conn = sqlite3.connect(f"file:{self.db_path}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        return conn

    def get_device_info(self) -> Dict[str, Any]:
        with self._get_connection() as conn:
            row = conn.execute("SELECT * FROM DEVICE LIMIT 1").fetchone()
            if not row:
                return {}
            return dict(row)

    def get_battery_history(self) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            rows = conn.execute("""
                SELECT TIMESTAMP, LEVEL 
                FROM BATTERY_LEVEL 
                ORDER BY TIMESTAMP ASC
            """).fetchall()
            return [
                {
                    "timestamp": r["TIMESTAMP"],
                    "datetime": datetime.fromtimestamp(r["TIMESTAMP"]),
                    "level": r["LEVEL"]
                }
                for r in rows
            ]

    def get_activity_samples(self, start_ts: Optional[int] = None, end_ts: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Extracts 1-minute time series samples for Huawei wearables.
        Filters out invalid sentinels (-1).
        """
        query = """
            SELECT 
                TIMESTAMP,
                OTHER_TIMESTAMP,
                SOURCE,
                RAW_INTENSITY,
                STEPS,
                CALORIES,
                DISTANCE,
                SPO,
                HEART_RATE,
                RESTING_HEART_RATE
            FROM HUAWEI_ACTIVITY_SAMPLE
            WHERE 1=1
        """
        params = []
        if start_ts is not None:
            query += " AND TIMESTAMP >= ?"
            params.append(start_ts)
        if end_ts is not None:
            query += " AND TIMESTAMP <= ?"
            params.append(end_ts)

        query += " ORDER BY TIMESTAMP ASC"

        with self._get_connection() as conn:
            rows = conn.execute(query, params).fetchall()

        cleaned_samples = []
        for r in rows:
            hr = r["HEART_RATE"] if r["HEART_RATE"] > 0 else None
            spo2 = r["SPO"] if r["SPO"] > 0 else None
            steps = r["STEPS"] if r["STEPS"] >= 0 else 0
            calories = r["CALORIES"] if r["CALORIES"] >= 0 else 0
            distance = r["DISTANCE"] if r["DISTANCE"] >= 0 else 0
            resting_hr = r["RESTING_HEART_RATE"] if r["RESTING_HEART_RATE"] > 0 else None

            cleaned_samples.append({
                "timestamp": r["TIMESTAMP"],
                "datetime": datetime.fromtimestamp(r["TIMESTAMP"]),
                "heart_rate": hr,
                "resting_heart_rate": resting_hr,
                "spo2": spo2,
                "steps": steps,
                "calories": calories,
                "distance": distance,
                "raw_intensity": r["RAW_INTENSITY"],
                "source": r["SOURCE"]
            })
        return cleaned_samples

    def get_sleep_stage_samples(self) -> List[Dict[str, Any]]:
        """Extracts sleep stage segments (deep, light, REM, awake) if available."""
        with self._get_connection() as conn:
            rows = conn.execute("""
                SELECT TIMESTAMP, STAGE
                FROM HUAWEI_SLEEP_STAGE_SAMPLE
                ORDER BY TIMESTAMP ASC
            """).fetchall()
            return [
                {
                    "timestamp": r["TIMESTAMP"],
                    "datetime": datetime.fromtimestamp(r["TIMESTAMP"]),
                    "stage": r["STAGE"]
                }
                for r in rows
            ]

    def get_sleep_summary_stats(self) -> List[Dict[str, Any]]:
        """Extracts daily sleep summary cards calculated by Huawei/Gadgetbridge."""
        with self._get_connection() as conn:
            rows = conn.execute("""
                SELECT * FROM HUAWEI_SLEEP_STATS_SAMPLE
                ORDER BY TIMESTAMP ASC
            """).fetchall()
            return [dict(r) for r in rows]
