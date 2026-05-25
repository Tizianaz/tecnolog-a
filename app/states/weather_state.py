import reflex as rx
import httpx
import logging
import csv
from pathlib import Path
from datetime import datetime
from typing import TypedDict

HISTORY_CSV = Path("historial_global.csv")
HISTORY_HEADER = [
    "NombreDeUsuario",
    "Ciudad",
    "FechaHora",
    "Temperatura_C",
    "Condicion_Clima",
    "Humedad_Porcentaje",
    "Viento_kmh",
]


WMO_CODES: dict[int, tuple[str, str]] = {
    0: ("Cielo despejado", "sun"),
    1: ("Mayormente despejado", "sun"),
    2: ("Parcialmente nublado", "cloud-sun"),
    3: ("Nublado", "cloud"),
    45: ("Niebla", "cloud-fog"),
    48: ("Niebla con escarcha", "cloud-fog"),
    51: ("Llovizna ligera", "cloud-drizzle"),
    53: ("Llovizna moderada", "cloud-drizzle"),
    55: ("Llovizna densa", "cloud-drizzle"),
    61: ("Lluvia ligera", "cloud-rain"),
    63: ("Lluvia moderada", "cloud-rain"),
    65: ("Lluvia intensa", "cloud-rain-wind"),
    71: ("Nieve ligera", "cloud-snow"),
    73: ("Nieve moderada", "cloud-snow"),
    75: ("Nieve intensa", "cloud-snow"),
    77: ("Granos de nieve", "cloud-snow"),
    80: ("Chubascos ligeros", "cloud-rain"),
    81: ("Chubascos moderados", "cloud-rain"),
    82: ("Chubascos violentos", "cloud-rain-wind"),
    85: ("Chubascos de nieve", "cloud-snow"),
    86: ("Chubascos de nieve intensos", "cloud-snow"),
    95: ("Tormenta eléctrica", "cloud-lightning"),
    96: ("Tormenta con granizo", "cloud-lightning"),
    99: ("Tormenta con granizo intenso", "cloud-lightning"),
}


def wmo_description(code: int) -> str:
    return WMO_CODES.get(code, ("Condición desconocida", "cloud"))[0]


def wmo_icon(code: int) -> str:
    return WMO_CODES.get(code, ("Condición desconocida", "cloud"))[1]


class HistoryEntry(TypedDict):
    id: str
    user: str
    city: str
    country: str
    datetime: str
    temperature: float
    condition: str
    humidity: float
    wind: float
    wind_dir: float
    source: str


class CityRank(TypedDict):
    city: str
    count: int
    avg_temp: float


class ConditionStat(TypedDict):
    condition: str
    count: int
    fill: str


class UserStat(TypedDict):
    user: str
    count: int


def _load_history_from_csv() -> list[dict]:
    entries: list[dict] = []
    try:
        if HISTORY_CSV.exists():
            with HISTORY_CSV.open("r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        entries.append(
                            {
                                "id": f"{row.get('NombreDeUsuario', '')}-{row.get('FechaHora', '')}-{row.get('Ciudad', '')}",
                                "user": row.get("NombreDeUsuario", ""),
                                "city": row.get("Ciudad", ""),
                                "country": "",
                                "datetime": row.get("FechaHora", ""),
                                "temperature": float(
                                    row.get("Temperatura_C", "0") or 0
                                ),
                                "condition": row.get("Condicion_Clima", ""),
                                "humidity": float(
                                    row.get("Humedad_Porcentaje", "0") or 0
                                ),
                                "wind": float(row.get("Viento_kmh", "0") or 0),
                                "wind_dir": 0.0,
                                "source": "Open-Meteo",
                            }
                        )
                    except Exception as e:
                        logging.exception(f"Error parsing CSV row: {e}")
    except Exception as e:
        logging.exception(f"Error loading history CSV: {e}")
    entries.reverse()
    return entries


def _append_history_to_csv(entry: dict) -> None:
    try:
        is_new = not HISTORY_CSV.exists()
        with HISTORY_CSV.open("a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if is_new:
                writer.writerow(HISTORY_HEADER)
            writer.writerow(
                [
                    entry["user"],
                    entry["city"],
                    entry["datetime"],
                    f"{entry['temperature']:.1f}",
                    entry["condition"],
                    f"{entry['humidity']:.0f}",
                    f"{entry['wind']:.1f}",
                ]
            )
    except Exception as e:
        logging.exception(f"Error appending history CSV: {e}")


def _rewrite_history_csv(entries: list[dict]) -> None:
    try:
        with HISTORY_CSV.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(HISTORY_HEADER)
            for entry in reversed(entries):
                writer.writerow(
                    [
                        entry["user"],
                        entry["city"],
                        entry["datetime"],
                        f"{entry['temperature']:.1f}",
                        entry["condition"],
                        f"{entry['humidity']:.0f}",
                        f"{entry['wind']:.1f}",
                    ]
                )
    except Exception as e:
        logging.exception(f"Error rewriting history CSV: {e}")


class WeatherState(rx.State):
    city_input: str = ""
    is_loading: bool = False
    error_message: str = ""

    personal_city_input: str = ""

    has_result: bool = False
    result_city: str = ""
    result_country: str = ""
    result_admin: str = ""
    result_lat: float = 0.0
    result_lon: float = 0.0
    result_timezone: str = ""
    result_elevation: float = 0.0
    result_temperature: float = 0.0
    result_feels_like: float = 0.0
    result_condition: str = ""
    result_condition_icon: str = "cloud"
    result_weather_code: int = 0
    result_humidity: float = 0.0
    result_wind: float = 0.0
    result_wind_dir: float = 0.0
    result_wind_gusts: float = 0.0
    result_is_day: int = 1
    result_observed_at: str = ""
    result_source: str = "Open-Meteo"

    history: list[HistoryEntry] = _load_history_from_csv()
    search_query: str = ""
    filter_user: str = "all"
    filter_condition: str = "all"

    @rx.event
    def set_personal_city_input(self, v: str):
        self.personal_city_input = v

    @rx.var
    def personal_city_options(self) -> list[str]:
        # Note: requires current user; computed here returns all unique cities
        seen: list[str] = []
        for h in self.history:
            if h["city"] not in seen:
                seen.append(h["city"])
        return seen

    async def _current_user(self) -> str:
        from app.states.auth_state import AuthState

        auth = await self.get_state(AuthState)
        return auth.current_user

    @rx.var
    async def personal_history(self) -> list[HistoryEntry]:
        user = await self._current_user()
        if not user:
            return []
        q = self.personal_city_input.lower().strip()
        result: list[HistoryEntry] = []
        for h in self.history:
            if h["user"] != user:
                continue
            if q and q not in h["city"].lower():
                continue
            result.append(h)
        return result

    @rx.var
    async def personal_history_count(self) -> int:
        items = await self.personal_history
        return len(items)

    @rx.var
    async def personal_user_cities(self) -> list[str]:
        user = await self._current_user()
        seen: list[str] = []
        for h in self.history:
            if h["user"] == user and h["city"] not in seen:
                seen.append(h["city"])
        return seen

    @rx.var
    def has_history(self) -> bool:
        return len(self.history) > 0

    @rx.var
    def unique_users(self) -> list[str]:
        seen: list[str] = []
        for h in self.history:
            if h["user"] not in seen:
                seen.append(h["user"])
        return seen

    @rx.var
    def unique_conditions(self) -> list[str]:
        seen: list[str] = []
        for h in self.history:
            if h["condition"] not in seen:
                seen.append(h["condition"])
        return seen

    @rx.var
    def filtered_history(self) -> list[HistoryEntry]:
        q = self.search_query.lower().strip()
        result: list[HistoryEntry] = []
        for h in self.history:
            if self.filter_user != "all" and h["user"] != self.filter_user:
                continue
            if (
                self.filter_condition != "all"
                and h["condition"] != self.filter_condition
            ):
                continue
            if q:
                if (
                    q not in h["city"].lower()
                    and q not in h["user"].lower()
                    and q not in h["condition"].lower()
                    and q not in h["country"].lower()
                ):
                    continue
            result.append(h)
        return result

    @rx.var
    def filtered_count(self) -> int:
        return len(self.filtered_history)

    @rx.var
    def total_count(self) -> int:
        return len(self.history)

    @rx.var
    def wind_compass(self) -> str:
        deg = self.result_wind_dir
        dirs = ["N", "NE", "E", "SE", "S", "SO", "O", "NO"]
        idx = int((deg + 22.5) % 360 // 45)
        return dirs[idx]

    @rx.event
    def set_city_input(self, v: str):
        self.city_input = v

    @rx.event
    def set_search_query(self, v: str):
        self.search_query = v

    @rx.event
    def set_filter_user(self, v: str):
        self.filter_user = v

    @rx.event
    def set_filter_condition(self, v: str):
        self.filter_condition = v

    @rx.event
    def clear_filters(self):
        self.search_query = ""
        self.filter_user = "all"
        self.filter_condition = "all"

    @rx.event
    def clear_result(self):
        self.has_result = False
        self.error_message = ""

    @rx.event(background=True)
    async def fetch_weather(self):
        async with self:
            city = self.city_input.strip()
            if len(city) < 2:
                self.error_message = (
                    "Ingresá un nombre de ciudad de al menos 2 caracteres."
                )
                return
            self.is_loading = True
            self.error_message = ""
            self.has_result = False

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                geo_resp = await client.get(
                    "https://geocoding-api.open-meteo.com/v1/search",
                    params={
                        "name": city,
                        "count": 1,
                        "language": "es",
                    },
                )
                geo_data = geo_resp.json()
                results = geo_data.get("results", [])
                if not results:
                    async with self:
                        self.is_loading = False
                        self.error_message = (
                            f"No encontramos la ciudad '{city}'. Probá otra."
                        )
                    return
                loc = results[0]
                lat = loc["latitude"]
                lon = loc["longitude"]
                tz = loc.get("timezone", "auto")

                w_resp = await client.get(
                    "https://api.open-meteo.com/v1/forecast",
                    params={
                        "latitude": lat,
                        "longitude": lon,
                        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,wind_direction_10m,wind_gusts_10m,is_day",
                        "timezone": tz,
                        "temperature_unit": "celsius",
                        "wind_speed_unit": "kmh",
                    },
                )
                if w_resp.status_code != 200:
                    async with self:
                        self.is_loading = False
                        self.error_message = "El servicio de clima respondió con un error. Intentá nuevamente."
                    return
                w_data = w_resp.json()
                current = w_data.get("current", {})
        except httpx.HTTPError as e:
            logging.exception(f"Error: {e}")
            async with self:
                self.is_loading = False
                self.error_message = "No se pudo contactar al servicio de clima. Verificá tu conexión."
            return
        except Exception as e:
            logging.exception(f"Error: {e}")
            async with self:
                self.is_loading = False
                self.error_message = f"Ocurrió un error inesperado: {e}"
            return

        from app.states.auth_state import AuthState

        async with self:
            auth = await self.get_state(AuthState)
            user = auth.current_user or "anónimo"

        code = int(current.get("weather_code", 0))
        condition = wmo_description(code)
        icon = wmo_icon(code)
        now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        admin_parts: list[str] = []
        if loc.get("admin1"):
            admin_parts.append(loc["admin1"])
        country = loc.get("country", "")

        async with self:
            self.is_loading = False
            self.has_result = True
            self.result_city = loc.get("name", city)
            self.result_country = country
            self.result_admin = ", ".join(admin_parts)
            self.result_lat = float(lat)
            self.result_lon = float(lon)
            self.result_timezone = tz
            self.result_elevation = float(loc.get("elevation", 0.0) or 0.0)
            self.result_temperature = float(current.get("temperature_2m", 0.0))
            self.result_feels_like = float(
                current.get(
                    "apparent_temperature", current.get("temperature_2m", 0.0)
                )
            )
            self.result_condition = condition
            self.result_condition_icon = icon
            self.result_weather_code = code
            self.result_humidity = float(
                current.get("relative_humidity_2m", 0.0)
            )
            self.result_wind = float(current.get("wind_speed_10m", 0.0))
            self.result_wind_dir = float(current.get("wind_direction_10m", 0.0))
            self.result_wind_gusts = float(current.get("wind_gusts_10m", 0.0))
            self.result_is_day = int(current.get("is_day", 1))
            self.result_observed_at = current.get("time", now_iso)
            self.result_source = "Open-Meteo · open-meteo.com"

            entry: HistoryEntry = {
                "id": f"{user}-{now_iso}-{self.result_city}",
                "user": user,
                "city": self.result_city,
                "country": country,
                "datetime": now_iso,
                "temperature": self.result_temperature,
                "condition": condition,
                "humidity": self.result_humidity,
                "wind": self.result_wind,
                "wind_dir": self.result_wind_dir,
                "source": "Open-Meteo",
            }
            self.history.insert(0, entry)
            _append_history_to_csv(entry)

    @rx.event
    def quick_city(self, name: str):
        self.city_input = name
        return WeatherState.fetch_weather

    # ---- Phase 3: statistics computed vars ----
    @rx.var
    def stat_total(self) -> int:
        return len(self.history)

    @rx.var
    def stat_unique_users(self) -> int:
        s: set[str] = set()
        for h in self.history:
            s.add(h["user"])
        return len(s)

    @rx.var
    def stat_unique_cities(self) -> int:
        s: set[str] = set()
        for h in self.history:
            s.add(h["city"])
        return len(s)

    @rx.var
    def stat_avg_temperature(self) -> float:
        if not self.history:
            return 0.0
        total = sum(h["temperature"] for h in self.history)
        return total / len(self.history)

    @rx.var
    def stat_max_temperature(self) -> float:
        if not self.history:
            return 0.0
        return max(h["temperature"] for h in self.history)

    @rx.var
    def stat_min_temperature(self) -> float:
        if not self.history:
            return 0.0
        return min(h["temperature"] for h in self.history)

    @rx.var
    def stat_avg_humidity(self) -> float:
        if not self.history:
            return 0.0
        return sum(h["humidity"] for h in self.history) / len(self.history)

    @rx.var
    def stat_avg_wind(self) -> float:
        if not self.history:
            return 0.0
        return sum(h["wind"] for h in self.history) / len(self.history)

    @rx.var
    def condition_distribution(self) -> list[ConditionStat]:
        palette = [
            "#0284c7",
            "#10b981",
            "#f59e0b",
            "#ef4444",
            "#8b5cf6",
            "#ec4899",
            "#14b8a6",
            "#f97316",
            "#6366f1",
            "#84cc16",
        ]
        counts: dict[str, int] = {}
        for h in self.history:
            counts[h["condition"]] = counts.get(h["condition"], 0) + 1
        items = sorted(counts.items(), key=lambda x: x[1], reverse=True)
        result: list[ConditionStat] = []
        for i, (cond, n) in enumerate(items):
            result.append(
                {
                    "condition": cond,
                    "count": n,
                    "fill": palette[i % len(palette)],
                }
            )
        return result

    @rx.var
    def top_cities(self) -> list[CityRank]:
        agg: dict[str, list[float]] = {}
        for h in self.history:
            agg.setdefault(h["city"], []).append(h["temperature"])
        ranked = sorted(agg.items(), key=lambda x: len(x[1]), reverse=True)[:8]
        return [
            {
                "city": c,
                "count": len(temps),
                "avg_temp": sum(temps) / len(temps),
            }
            for c, temps in ranked
        ]

    @rx.var
    def top_users(self) -> list[UserStat]:
        agg: dict[str, int] = {}
        for h in self.history:
            agg[h["user"]] = agg.get(h["user"], 0) + 1
        ranked = sorted(agg.items(), key=lambda x: x[1], reverse=True)[:5]
        return [{"user": u, "count": n} for u, n in ranked]

    @rx.var
    def recent_activity(self) -> list[HistoryEntry]:
        return self.history[:8]

    @rx.var
    def max_city_count(self) -> int:
        if not self.top_cities:
            return 1
        return max(c["count"] for c in self.top_cities)

    @rx.var
    def max_condition_count(self) -> int:
        if not self.condition_distribution:
            return 1
        return max(c["count"] for c in self.condition_distribution)

    @rx.event
    def reset_history(self):
        self.history = []
        self.search_query = ""
        self.filter_user = "all"
        self.filter_condition = "all"
        _rewrite_history_csv([])
        return rx.toast.success("Historial global reiniciado.")

    @rx.event
    def export_stats_csv(self):
        lines = ["metric,value"]
        lines.append(f"total_consultas,{self.stat_total}")
        lines.append(f"usuarios_unicos,{self.stat_unique_users}")
        lines.append(f"ciudades_unicas,{self.stat_unique_cities}")
        lines.append(f"temperatura_promedio_c,{self.stat_avg_temperature:.2f}")
        lines.append(f"temperatura_max_c,{self.stat_max_temperature:.2f}")
        lines.append(f"temperatura_min_c,{self.stat_min_temperature:.2f}")
        lines.append(f"humedad_promedio_pct,{self.stat_avg_humidity:.2f}")
        lines.append(f"viento_promedio_kmh,{self.stat_avg_wind:.2f}")
        lines.append("")
        lines.append("ranking_ciudad,consultas,temperatura_promedio_c")
        for c in self.top_cities:
            lines.append(f"{c['city']},{c['count']},{c['avg_temp']:.2f}")
        lines.append("")
        lines.append("condicion,frecuencia")
        for c in self.condition_distribution:
            lines.append(f"{c['condition']},{c['count']}")
        return rx.download(
            data="\n".join(lines), filename="estadisticas_guardianclima.csv"
        )

    @rx.event
    def export_csv(self):
        header = "user,city,country,datetime,temperature_c,condition,humidity_pct,wind_kmh,wind_dir_deg,source"
        lines = [header]
        for h in self.history:
            lines.append(
                f"{h['user']},{h['city']},{h['country']},{h['datetime']},"
                f"{h['temperature']:.1f},{h['condition']},{h['humidity']:.0f},"
                f"{h['wind']:.1f},{h['wind_dir']:.0f},{h['source']}"
            )
        csv_data = "\n".join(lines)
        return rx.download(
            data=csv_data, filename="historial_guardianclima.csv"
        )