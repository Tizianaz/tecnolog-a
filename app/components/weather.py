import reflex as rx
from app.states.weather_state import WeatherState


def quick_chip(name: str) -> rx.Component:
    return rx.el.button(
        rx.icon("map-pin", class_name="h-3 w-3"),
        name,
        on_click=lambda: WeatherState.quick_city(name),
        class_name="flex items-center gap-1.5 px-3 py-1.5 bg-white border border-slate-200 rounded-full text-xs font-semibold text-slate-700 hover:border-sky-400 hover:text-sky-700 transition",
    )


def weather_search_card() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon("cloud-sun", class_name="h-5 w-5 text-sky-600"),
                class_name="bg-sky-50 rounded-lg p-2",
            ),
            rx.el.div(
                rx.el.h2(
                    "Consulta de clima",
                    class_name="text-lg font-bold text-slate-900",
                ),
                rx.el.p(
                    "Buscá una ciudad para obtener el clima actual.",
                    class_name="text-xs text-slate-600",
                ),
            ),
            class_name="flex items-center gap-3 mb-4",
        ),
        rx.el.div(
            rx.el.div(
                rx.el.div(
                    rx.icon(
                        "search",
                        class_name="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2",
                    ),
                    rx.el.input(
                        placeholder="Ej: Buenos Aires, Madrid, Tokio...",
                        default_value=WeatherState.city_input,
                        on_change=WeatherState.set_city_input.debounce(300),
                        class_name="w-full pl-9 pr-3 py-2.5 border border-slate-300 rounded-xl focus:border-sky-500 focus:ring-2 focus:ring-sky-100 outline-none transition text-slate-900",
                    ),
                    class_name="relative flex-1",
                ),
                rx.el.button(
                    rx.cond(
                        WeatherState.is_loading,
                        rx.el.div(
                            rx.spinner(size="2"),
                            "Buscando...",
                            class_name="flex items-center gap-2",
                        ),
                        rx.el.div(
                            rx.icon("search", class_name="h-4 w-4"),
                            "Consultar",
                            class_name="flex items-center gap-2",
                        ),
                    ),
                    on_click=WeatherState.fetch_weather,
                    disabled=WeatherState.is_loading,
                    class_name="px-5 py-2.5 bg-sky-600 hover:bg-sky-700 text-white font-semibold rounded-xl transition shadow-sm disabled:opacity-60 whitespace-nowrap",
                ),
                class_name="flex flex-col sm:flex-row gap-2",
            ),
            rx.el.div(
                rx.el.span(
                    "Sugerencias:", class_name="text-xs text-slate-500 mr-1"
                ),
                quick_chip("Buenos Aires"),
                quick_chip("Madrid"),
                quick_chip("Tokio"),
                quick_chip("Nueva York"),
                quick_chip("París"),
                class_name="flex flex-wrap items-center gap-2 mt-3",
            ),
        ),
        rx.cond(
            WeatherState.error_message != "",
            rx.el.div(
                rx.icon("circle-x", class_name="h-4 w-4 text-red-600 shrink-0"),
                rx.el.p(
                    WeatherState.error_message,
                    class_name="text-sm text-red-700",
                ),
                class_name="flex items-center gap-2 bg-red-50 border border-red-200 rounded-xl p-3 mt-3",
            ),
            rx.fragment(),
        ),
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
                "cada consulta se guarda de forma privada en el archivo interno ",
                rx.el.code(
                    "historial_global.csv",
                    class_name="bg-white px-1.5 py-0.5 rounded text-[10px] font-mono border border-slate-200",
                ),
                " únicamente para alimentar las estadísticas agregadas y anónimas. ",
                "No se muestran filas globales, nombres de usuario ni exportación global. ",
                "Para ver tus propios registros, usá la opción ",
                rx.el.span(
                    "Mi Historial Personal",
                    class_name="font-semibold text-sky-700",
                ),
                ".",
                class_name="text-xs text-slate-700 leading-relaxed",
            ),
            class_name="flex items-start gap-2 mt-4 bg-sky-50/60 border border-sky-200 rounded-xl p-3",
        ),
        class_name="bg-white border border-slate-200 rounded-2xl p-5",
    )


def metric_tile(
    icon: str, label: str, value: str, sub: str, color: str
) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon(icon, class_name=f"h-5 w-5 {color}"),
            class_name="bg-slate-50 rounded-lg p-2 w-fit",
        ),
        rx.el.p(
            label,
            class_name="text-xs font-semibold text-slate-500 mt-3 uppercase tracking-wide",
        ),
        rx.el.p(
            value, class_name="text-2xl font-extrabold text-slate-900 mt-1"
        ),
        rx.el.p(sub, class_name="text-xs text-slate-500 mt-0.5"),
        class_name="bg-white border border-slate-200 rounded-2xl p-4",
    )


def weather_result_card() -> rx.Component:
    return rx.cond(
        WeatherState.has_result,
        rx.el.div(
            rx.el.div(
                rx.el.div(
                    rx.el.div(
                        rx.icon(
                            WeatherState.result_condition_icon,
                            class_name="h-7 w-7 text-sky-600",
                        ),
                        class_name="bg-sky-50 rounded-xl p-3",
                    ),
                    rx.el.div(
                        rx.el.div(
                            rx.el.h2(
                                WeatherState.result_city,
                                class_name="text-2xl font-extrabold text-slate-900",
                            ),
                            rx.cond(
                                WeatherState.result_country != "",
                                rx.el.span(
                                    WeatherState.result_country,
                                    class_name="text-xs font-semibold text-slate-500 px-2 py-0.5 bg-slate-100 rounded-md",
                                ),
                                rx.fragment(),
                            ),
                            class_name="flex items-center gap-2 flex-wrap",
                        ),
                        rx.el.p(
                            WeatherState.result_condition,
                            class_name="text-sm text-slate-600 mt-0.5 font-medium",
                        ),
                        class_name="",
                    ),
                    class_name="flex items-center gap-3",
                ),
                rx.el.button(
                    rx.icon("x", class_name="h-4 w-4"),
                    on_click=WeatherState.clear_result,
                    class_name="text-slate-400 hover:text-slate-700 transition p-1",
                ),
                class_name="flex items-start justify-between mb-4",
            ),
            rx.el.div(
                metric_tile(
                    "thermometer",
                    "Temperatura",
                    f"{WeatherState.result_temperature:.1f}°C",
                    f"Sensación {WeatherState.result_feels_like:.1f}°C",
                    "text-orange-600",
                ),
                metric_tile(
                    "droplets",
                    "Humedad",
                    f"{WeatherState.result_humidity:.0f}%",
                    "Humedad relativa",
                    "text-sky-600",
                ),
                metric_tile(
                    "wind",
                    "Viento",
                    f"{WeatherState.result_wind:.1f} km/h",
                    f"Dir. {WeatherState.wind_compass} · ráfagas {WeatherState.result_wind_gusts:.0f} km/h",
                    "text-emerald-600",
                ),
                metric_tile(
                    rx.cond(WeatherState.result_is_day == 1, "sun", "moon").to(
                        str
                    ),
                    "Periodo",
                    rx.cond(WeatherState.result_is_day == 1, "Día", "Noche").to(
                        str
                    ),
                    f"Cód. WMO {WeatherState.result_weather_code}",
                    "text-amber-600",
                ),
                class_name="grid grid-cols-2 lg:grid-cols-4 gap-3",
            ),
            rx.el.div(
                rx.el.div(
                    rx.icon(
                        "info", class_name="h-4 w-4 text-slate-500 shrink-0"
                    ),
                    rx.el.p(
                        "Fuente: ",
                        rx.el.span(
                            WeatherState.result_source,
                            class_name="font-semibold text-slate-700",
                        ),
                        " · Lat ",
                        rx.el.span(
                            f"{WeatherState.result_lat:.4f}",
                            class_name="font-mono text-slate-700",
                        ),
                        " · Lon ",
                        rx.el.span(
                            f"{WeatherState.result_lon:.4f}",
                            class_name="font-mono text-slate-700",
                        ),
                        " · TZ ",
                        rx.el.span(
                            WeatherState.result_timezone,
                            class_name="font-mono text-slate-700",
                        ),
                        " · Obs. ",
                        rx.el.span(
                            WeatherState.result_observed_at,
                            class_name="font-mono text-slate-700",
                        ),
                        class_name="text-xs text-slate-600 leading-relaxed",
                    ),
                    class_name="flex items-start gap-2",
                ),
                class_name="mt-4 bg-slate-50 border border-slate-200 rounded-xl p-3",
            ),
            class_name="bg-white border border-slate-200 rounded-2xl p-5",
        ),
        rx.fragment(),
    )