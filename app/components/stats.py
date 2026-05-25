import reflex as rx
from app.states.weather_state import (
    WeatherState,
    CityRank,
    ConditionStat,
)


def stat_card(
    icon: str, label: str, value: str, sub: str, color: str, bg: str
) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon(icon, class_name=f"h-5 w-5 {color}"),
                class_name=f"{bg} rounded-xl p-2.5 w-fit",
            ),
            rx.el.p(
                label,
                class_name="text-[11px] font-bold text-slate-500 uppercase tracking-wider mt-3",
            ),
            rx.el.p(
                value,
                class_name="text-2xl font-extrabold text-slate-900 mt-1 tabular-nums",
            ),
            rx.el.p(sub, class_name="text-xs text-slate-500 mt-0.5"),
            class_name="",
        ),
        class_name="bg-white border border-slate-200 rounded-2xl p-4 hover:border-sky-300 transition",
    )


def stats_cards() -> rx.Component:
    return rx.el.div(
        stat_card(
            "database",
            "Total consultas",
            WeatherState.stat_total.to_string(),
            "Registros globales acumulados",
            "text-sky-600",
            "bg-sky-50",
        ),
        stat_card(
            "map-pinned",
            "Ciudades únicas",
            WeatherState.stat_unique_cities.to_string(),
            "Localidades distintas",
            "text-violet-600",
            "bg-violet-50",
        ),
        stat_card(
            "thermometer",
            "Temp. promedio",
            f"{WeatherState.stat_avg_temperature:.1f}°C",
            f"Mín {WeatherState.stat_min_temperature:.1f}°C · Máx {WeatherState.stat_max_temperature:.1f}°C",
            "text-orange-600",
            "bg-orange-50",
        ),
        stat_card(
            "droplets",
            "Humedad media",
            f"{WeatherState.stat_avg_humidity:.0f}%",
            "Promedio entre registros",
            "text-cyan-600",
            "bg-cyan-50",
        ),
        stat_card(
            "wind",
            "Viento medio",
            f"{WeatherState.stat_avg_wind:.1f} km/h",
            "Velocidad promedio",
            "text-teal-600",
            "bg-teal-50",
        ),
        class_name="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-3",
    )


def condition_bar_row(item: ConditionStat) -> rx.Component:
    pct = item["count"] * 100 / WeatherState.max_condition_count
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.span(
                    class_name="h-2.5 w-2.5 rounded-sm shrink-0",
                    style={"backgroundColor": item["fill"]},
                ),
                rx.el.span(
                    item["condition"],
                    class_name="text-sm font-semibold text-slate-800",
                ),
                class_name="flex items-center gap-2 min-w-0 truncate",
            ),
            rx.el.span(
                item["count"].to_string(),
                class_name="text-sm font-bold text-slate-900 tabular-nums",
            ),
            class_name="flex items-center justify-between mb-1.5",
        ),
        rx.el.div(
            rx.el.div(
                class_name="h-full rounded-full transition-all",
                style={
                    "backgroundColor": item["fill"],
                    "width": pct.to_string() + "%",
                },
            ),
            class_name="h-2 bg-slate-100 rounded-full overflow-hidden",
        ),
        class_name="",
    )


def condition_distribution_card() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon("chart-pie", class_name="h-5 w-5 text-sky-600"),
                class_name="bg-sky-50 rounded-lg p-2",
            ),
            rx.el.div(
                rx.el.h3(
                    "Distribución de condiciones climáticas",
                    class_name="text-base font-bold text-slate-900",
                ),
                rx.el.p(
                    "Frecuencia relativa (moda) de cada condición observada.",
                    class_name="text-xs text-slate-600",
                ),
            ),
            class_name="flex items-center gap-3 mb-4",
        ),
        rx.cond(
            WeatherState.condition_distribution.length() > 0,
            rx.el.div(
                rx.foreach(
                    WeatherState.condition_distribution, condition_bar_row
                ),
                class_name="flex flex-col gap-3",
            ),
            rx.el.div(
                rx.icon(
                    "chart-pie",
                    class_name="h-8 w-8 text-slate-300 mx-auto",
                ),
                rx.el.p(
                    "Sin datos para analizar",
                    class_name="text-sm font-semibold text-slate-700 mt-2 text-center",
                ),
                class_name="py-8",
            ),
        ),
        class_name="bg-white border border-slate-200 rounded-2xl p-5",
    )


def city_rank_row(item: CityRank, idx: int) -> rx.Component:
    pct = item["count"] * 100 / WeatherState.max_city_count
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.span(
                    f"#{idx + 1}",
                    class_name="text-[11px] font-bold text-sky-700 bg-sky-100 rounded-md px-1.5 py-0.5 tabular-nums shrink-0",
                ),
                rx.el.span(
                    item["city"],
                    class_name="text-sm font-bold text-slate-900 truncate",
                ),
                class_name="flex items-center gap-2 min-w-0",
            ),
            rx.el.div(
                rx.el.span(
                    f"{item['avg_temp']:.1f}°C",
                    class_name="text-xs text-slate-500 font-mono",
                ),
                rx.el.span(
                    item["count"].to_string(),
                    class_name="text-sm font-bold text-sky-700 tabular-nums",
                ),
                class_name="flex items-center gap-3 shrink-0",
            ),
            class_name="flex items-center justify-between mb-1.5 gap-2",
        ),
        rx.el.div(
            rx.el.div(
                class_name="h-full bg-gradient-to-r from-sky-400 to-sky-600 rounded-full transition-all",
                style={"width": pct.to_string() + "%"},
            ),
            class_name="h-2 bg-slate-100 rounded-full overflow-hidden",
        ),
    )


def city_ranking_card() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon("trophy", class_name="h-5 w-5 text-amber-600"),
                class_name="bg-amber-50 rounded-lg p-2",
            ),
            rx.el.div(
                rx.el.h3(
                    "Ranking de ciudades más consultadas",
                    class_name="text-base font-bold text-slate-900",
                ),
                rx.el.p(
                    "Top 8 por frecuencia · incluye temperatura promedio.",
                    class_name="text-xs text-slate-600",
                ),
            ),
            class_name="flex items-center gap-3 mb-4",
        ),
        rx.cond(
            WeatherState.top_cities.length() > 0,
            rx.el.div(
                rx.foreach(
                    WeatherState.top_cities,
                    lambda c, i: city_rank_row(c, i),
                ),
                class_name="flex flex-col gap-3",
            ),
            rx.el.div(
                rx.icon(
                    "trophy",
                    class_name="h-8 w-8 text-slate-300 mx-auto",
                ),
                rx.el.p(
                    "Sin ciudades registradas aún",
                    class_name="text-sm font-semibold text-slate-700 mt-2 text-center",
                ),
                class_name="py-8",
            ),
        ),
        class_name="bg-white border border-slate-200 rounded-2xl p-5",
    )


def stats_section_header() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon("chart-column", class_name="h-5 w-5 text-sky-600"),
                class_name="bg-sky-50 rounded-lg p-2",
            ),
            rx.el.div(
                rx.el.h2(
                    "Estadísticas globales y análisis",
                    class_name="text-lg font-bold text-slate-900",
                ),
                rx.el.p(
                    "Métricas agregadas calculadas en tiempo real sobre todo el historial.",
                    class_name="text-xs text-slate-600",
                ),
            ),
            class_name="flex items-center gap-3",
        ),
        rx.el.div(
            rx.el.button(
                rx.icon("file-spreadsheet", class_name="h-4 w-4"),
                "Exportar reporte",
                on_click=WeatherState.export_stats_csv,
                disabled=~WeatherState.has_history,
                class_name="flex items-center gap-2 px-3 py-2 bg-white border border-slate-200 rounded-xl text-sm font-semibold text-slate-700 hover:border-sky-400 hover:text-sky-700 transition disabled:opacity-50",
            ),
            rx.el.button(
                rx.icon("trash-2", class_name="h-4 w-4"),
                "Reiniciar datos",
                on_click=WeatherState.reset_history,
                disabled=~WeatherState.has_history,
                class_name="flex items-center gap-2 px-3 py-2 bg-white border border-slate-200 rounded-xl text-sm font-semibold text-slate-700 hover:border-red-400 hover:text-red-600 transition disabled:opacity-50",
            ),
            class_name="flex items-center gap-2 flex-wrap",
        ),
        class_name="flex items-start justify-between gap-3 flex-wrap",
    )


def stats_section() -> rx.Component:
    return rx.el.div(
        stats_section_header(),
        rx.el.div(
            rx.icon(
                "shield-check",
                class_name="h-4 w-4 text-sky-600 shrink-0 mt-0.5",
            ),
            rx.el.p(
                rx.el.span(
                    "Privacidad: ",
                    class_name="font-semibold text-slate-800",
                ),
                "esta vista muestra únicamente métricas agregadas y anónimas. No se exponen nombres de usuario "
                "ni filas individuales de consultas. Para ver tus propios registros usá la opción ",
                rx.el.span(
                    "Mi Historial Personal",
                    class_name="font-semibold text-sky-700",
                ),
                ".",
                class_name="text-xs text-slate-700 leading-relaxed",
            ),
            class_name="flex items-start gap-2 mt-4 bg-sky-50/60 border border-sky-200 rounded-xl p-3",
        ),
        rx.cond(
            WeatherState.has_history,
            rx.el.div(
                stats_cards(),
                rx.el.div(
                    condition_distribution_card(),
                    city_ranking_card(),
                    class_name="grid grid-cols-1 lg:grid-cols-2 gap-4",
                ),
                class_name="flex flex-col gap-4 mt-4",
            ),
            rx.el.div(
                rx.icon(
                    "chart-no-axes-column",
                    class_name="h-12 w-12 text-slate-300 mx-auto",
                ),
                rx.el.p(
                    "Aún no hay datos para analizar",
                    class_name="text-sm font-semibold text-slate-700 mt-3 text-center",
                ),
                rx.el.p(
                    "Realizá al menos una consulta de clima para ver estadísticas globales, rankings y distribuciones.",
                    class_name="text-xs text-slate-500 mt-1 text-center max-w-md mx-auto",
                ),
                class_name="py-16 mt-4 bg-white border border-dashed border-slate-200 rounded-2xl",
            ),
        ),
        class_name="",
    )