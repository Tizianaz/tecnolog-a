import reflex as rx
from app.states.weather_state import WeatherState
from app.states.auth_state import AuthState


def personal_row(entry) -> rx.Component:
    return rx.el.tr(
        rx.el.td(
            rx.el.div(
                rx.icon("map-pin", class_name="h-3.5 w-3.5 text-sky-600"),
                rx.el.span(
                    entry["city"],
                    class_name="text-sm font-bold text-slate-900",
                ),
                class_name="flex items-center gap-1.5",
            ),
            class_name="px-4 py-3 border-b border-slate-100",
        ),
        rx.el.td(
            rx.el.span(
                entry["datetime"],
                class_name="text-xs font-mono text-slate-600",
            ),
            class_name="px-4 py-3 border-b border-slate-100",
        ),
        rx.el.td(
            rx.el.span(
                f"{entry['temperature']:.1f}°C",
                class_name="text-sm font-bold text-orange-700",
            ),
            class_name="px-4 py-3 border-b border-slate-100",
        ),
        rx.el.td(
            rx.el.span(
                entry["condition"],
                class_name="text-xs font-semibold text-slate-700 px-2 py-1 bg-slate-100 rounded-md w-fit",
            ),
            class_name="px-4 py-3 border-b border-slate-100",
        ),
        rx.el.td(
            rx.el.span(
                f"{entry['humidity']:.0f}%",
                class_name="text-sm text-slate-700",
            ),
            class_name="px-4 py-3 border-b border-slate-100",
        ),
        rx.el.td(
            rx.el.span(
                f"{entry['wind']:.1f} km/h",
                class_name="text-sm text-slate-700",
            ),
            class_name="px-4 py-3 border-b border-slate-100",
        ),
        class_name="hover:bg-sky-50/50 transition",
    )


def city_chip(name: str) -> rx.Component:
    return rx.el.button(
        rx.icon("map-pin", class_name="h-3 w-3"),
        name,
        on_click=lambda: WeatherState.set_personal_city_input(name),
        class_name="flex items-center gap-1.5 px-3 py-1.5 bg-white border border-slate-200 rounded-full text-xs font-semibold text-slate-700 hover:border-sky-400 hover:text-sky-700 transition",
    )


def personal_history_section() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon("user-search", class_name="h-5 w-5 text-sky-600"),
                class_name="bg-sky-50 rounded-lg p-2",
            ),
            rx.el.div(
                rx.el.h2(
                    "Mi historial personal por ciudad",
                    class_name="text-lg font-bold text-slate-900",
                ),
                rx.el.p(
                    f"Filtrá tus consultas (usuario: {AuthState.current_user}) buscando una ciudad específica.",
                    class_name="text-xs text-slate-600",
                ),
            ),
            class_name="flex items-center gap-3 mb-4",
        ),
        rx.el.div(
            rx.el.div(
                rx.icon(
                    "search",
                    class_name="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2",
                ),
                rx.el.input(
                    placeholder="Filtrar por ciudad (dejá vacío para ver todo)...",
                    default_value=WeatherState.personal_city_input,
                    on_change=WeatherState.set_personal_city_input.debounce(
                        300
                    ),
                    class_name="w-full pl-9 pr-3 py-2.5 border border-slate-300 rounded-xl focus:border-sky-500 focus:ring-2 focus:ring-sky-100 outline-none transition text-slate-900",
                ),
                class_name="relative",
            ),
            rx.cond(
                WeatherState.personal_user_cities.length() > 0,
                rx.el.div(
                    rx.el.span(
                        "Tus ciudades:",
                        class_name="text-xs text-slate-500 mr-1",
                    ),
                    rx.foreach(WeatherState.personal_user_cities, city_chip),
                    class_name="flex flex-wrap items-center gap-2 mt-3",
                ),
                rx.fragment(),
            ),
            class_name="mb-4",
        ),
        rx.el.div(
            rx.el.span(
                f"{WeatherState.personal_history_count} ",
                class_name="font-bold text-slate-900",
            ),
            rx.el.span(
                "registros encontrados (origen: historial_global.csv)",
                class_name="text-xs text-slate-600",
            ),
            class_name="mb-3",
        ),
        rx.cond(
            WeatherState.personal_history_count > 0,
            rx.el.div(
                rx.el.table(
                    rx.el.thead(
                        rx.el.tr(
                            rx.el.th(
                                "Ciudad",
                                class_name="text-left text-xs font-bold text-slate-700 px-4 py-3 bg-slate-50",
                            ),
                            rx.el.th(
                                "Fecha y hora",
                                class_name="text-left text-xs font-bold text-slate-700 px-4 py-3 bg-slate-50",
                            ),
                            rx.el.th(
                                "Temp.",
                                class_name="text-left text-xs font-bold text-slate-700 px-4 py-3 bg-slate-50",
                            ),
                            rx.el.th(
                                "Condición",
                                class_name="text-left text-xs font-bold text-slate-700 px-4 py-3 bg-slate-50",
                            ),
                            rx.el.th(
                                "Humedad",
                                class_name="text-left text-xs font-bold text-slate-700 px-4 py-3 bg-slate-50",
                            ),
                            rx.el.th(
                                "Viento",
                                class_name="text-left text-xs font-bold text-slate-700 px-4 py-3 bg-slate-50",
                            ),
                        ),
                    ),
                    rx.el.tbody(
                        rx.foreach(WeatherState.personal_history, personal_row),
                    ),
                    class_name="table-auto w-full",
                ),
                class_name="overflow-x-auto rounded-xl border border-slate-200",
            ),
            rx.el.div(
                rx.icon(
                    "inbox",
                    class_name="h-10 w-10 text-slate-300 mx-auto",
                ),
                rx.el.p(
                    "No hay consultas tuyas para ese filtro",
                    class_name="text-sm font-semibold text-slate-700 mt-2 text-center",
                ),
                rx.el.p(
                    "Realizá una consulta de clima o probá con otra ciudad.",
                    class_name="text-xs text-slate-500 mt-1 text-center",
                ),
                class_name="py-12 border border-dashed border-slate-200 rounded-xl bg-slate-50/50",
            ),
        ),
        class_name="bg-white border border-slate-200 rounded-2xl p-5",
    )