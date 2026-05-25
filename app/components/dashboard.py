import reflex as rx
from app.states.auth_state import AuthState
from app.components.weather import (
    weather_search_card,
    weather_result_card,
)
from app.components.stats import stats_section
from app.components.ai_advice import ai_advice_card
from app.components.personal_history import personal_history_section
from app.components.about import about_section


def menu_option(
    number: str,
    icon: str,
    title: str,
    desc: str,
    section: str,
    color: str,
    bg: str,
) -> rx.Component:
    return rx.el.button(
        rx.el.div(
            rx.el.div(
                rx.el.span(
                    number,
                    class_name=f"text-xs font-extrabold {color} {bg} rounded-md px-2 py-0.5",
                ),
                rx.el.div(
                    rx.icon(icon, class_name=f"h-5 w-5 {color}"),
                    class_name=f"{bg} rounded-xl p-2.5",
                ),
                class_name="flex items-center gap-2",
            ),
            rx.el.h3(
                title,
                class_name="text-base font-bold text-slate-900 mt-3 text-left",
            ),
            rx.el.p(
                desc,
                class_name="text-xs text-slate-600 mt-1 leading-relaxed text-left",
            ),
            rx.el.div(
                rx.el.span(
                    "Abrir",
                    class_name=f"text-xs font-semibold {color}",
                ),
                rx.icon("arrow-right", class_name=f"h-3.5 w-3.5 {color}"),
                class_name="flex items-center gap-1.5 mt-3",
            ),
        ),
        on_click=lambda: AuthState.show_section(section),
        class_name="bg-white border border-slate-200 rounded-2xl p-5 hover:border-sky-400 hover:shadow-md transition-all w-full text-left",
    )


def main_menu() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.h2(
                "Menú principal",
                class_name="text-lg font-bold text-slate-900",
            ),
            rx.el.p(
                "Elegí una opción numerada para continuar.",
                class_name="text-xs text-slate-600",
            ),
            class_name="mb-4",
        ),
        rx.el.div(
            menu_option(
                "1",
                "cloud-sun",
                "Consultar Clima Actual",
                "Buscá una ciudad y guardá la consulta en el historial global (historial_global.csv).",
                "weather",
                "text-sky-600",
                "bg-sky-50",
            ),
            menu_option(
                "2",
                "user-search",
                "Mi Historial Personal por Ciudad",
                "Filtrá tus consultas por ciudad usando el CSV global y tu usuario actual.",
                "personal",
                "text-emerald-600",
                "bg-emerald-50",
            ),
            menu_option(
                "3",
                "chart-column",
                "Estadísticas Globales y Exportar",
                "Métricas agregadas, ranking de ciudades, distribución de condiciones y exportación CSV.",
                "stats",
                "text-violet-600",
                "bg-violet-50",
            ),
            menu_option(
                "4",
                "sparkles",
                "Consejo IA",
                "Recomendación de vestimenta personalizada con Google Gemini sobre tu última consulta.",
                "ai",
                "text-pink-600",
                "bg-pink-50",
            ),
            menu_option(
                "5",
                "info",
                "Acerca De",
                "Instrucciones, comportamiento interno, grupo y desarrolladores.",
                "about",
                "text-amber-600",
                "bg-amber-50",
            ),
            menu_option(
                "6",
                "log-out",
                "Cerrar Sesión",
                "Salí de la sesión actual y volvé al menú de acceso.",
                "logout",
                "text-red-600",
                "bg-red-50",
            ),
            class_name="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3",
        ),
    )


def back_to_menu() -> rx.Component:
    return rx.el.button(
        rx.icon("arrow-left", class_name="h-4 w-4"),
        "Volver al menú",
        on_click=lambda: AuthState.show_section("menu"),
        class_name="flex items-center gap-2 text-sm text-slate-600 hover:text-sky-600 mb-4 font-semibold",
    )


def weather_view() -> rx.Component:
    return rx.el.div(
        back_to_menu(),
        rx.el.div(
            weather_search_card(),
            weather_result_card(),
            class_name="flex flex-col gap-5",
        ),
    )


def personal_view() -> rx.Component:
    return rx.el.div(
        back_to_menu(),
        personal_history_section(),
    )


def stats_view() -> rx.Component:
    return rx.el.div(
        back_to_menu(),
        stats_section(),
    )


def ai_view() -> rx.Component:
    return rx.el.div(
        back_to_menu(),
        rx.el.div(
            ai_advice_card(),
            class_name="flex flex-col gap-5",
        ),
    )


def about_view() -> rx.Component:
    return rx.el.div(
        back_to_menu(),
        about_section(),
    )


def logout_view() -> rx.Component:
    return rx.el.div(
        back_to_menu(),
        rx.el.div(
            rx.el.div(
                rx.icon("log-out", class_name="h-7 w-7 text-red-600"),
                class_name="bg-red-50 rounded-xl p-3 w-fit mb-4",
            ),
            rx.el.h2(
                "Cerrar sesión",
                class_name="text-2xl font-bold text-slate-900",
            ),
            rx.el.p(
                f"¿Seguro que querés salir, {AuthState.current_user}? Tus datos del historial global permanecerán guardados en historial_global.csv.",
                class_name="text-sm text-slate-600 mt-2 mb-5",
            ),
            rx.el.div(
                rx.el.button(
                    rx.icon("log-out", class_name="h-4 w-4"),
                    "Sí, cerrar sesión",
                    on_click=AuthState.logout,
                    class_name="flex items-center gap-2 px-5 py-2.5 bg-red-600 hover:bg-red-700 text-white font-semibold rounded-xl transition shadow-sm",
                ),
                rx.el.button(
                    "Cancelar",
                    on_click=lambda: AuthState.show_section("menu"),
                    class_name="px-5 py-2.5 bg-white border border-slate-200 hover:border-slate-400 text-slate-700 font-semibold rounded-xl transition",
                ),
                class_name="flex items-center gap-2 flex-wrap",
            ),
            class_name="bg-white border border-slate-200 rounded-2xl p-6",
        ),
    )


def navbar() -> rx.Component:
    return rx.el.nav(
        rx.el.div(
            rx.el.div(
                rx.el.div(
                    rx.icon("cloud-sun", class_name="h-6 w-6 text-sky-600"),
                    class_name="bg-sky-50 rounded-lg p-2",
                ),
                rx.el.div(
                    rx.el.p(
                        "GuardiánClima ITBA",
                        class_name="font-bold text-slate-900 text-sm",
                    ),
                    rx.el.p(
                        "Sesión activa", class_name="text-xs text-slate-500"
                    ),
                ),
                class_name="flex items-center gap-3",
            ),
            rx.el.div(
                rx.el.div(
                    rx.icon("user", class_name="h-4 w-4 text-slate-600"),
                    rx.el.span(
                        AuthState.current_user,
                        class_name="text-sm font-semibold text-slate-700",
                    ),
                    class_name="flex items-center gap-2 px-3 py-1.5 bg-slate-100 rounded-lg",
                ),
                rx.el.button(
                    rx.icon("log-out", class_name="h-4 w-4"),
                    rx.el.span("Salir", class_name="hidden sm:inline"),
                    on_click=AuthState.logout,
                    class_name="flex items-center gap-2 px-3 py-1.5 bg-white border border-slate-200 rounded-lg text-sm font-semibold text-slate-700 hover:bg-slate-50 hover:border-red-300 hover:text-red-600 transition",
                ),
                class_name="flex items-center gap-2",
            ),
            class_name="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between",
        ),
        class_name="bg-white border-b border-slate-200 sticky top-0 z-40",
    )


def main_dashboard() -> rx.Component:
    return rx.el.div(
        navbar(),
        rx.el.main(
            rx.el.div(
                rx.el.h1(
                    f"¡Hola, {AuthState.current_user}!",
                    class_name="text-3xl sm:text-4xl font-extrabold text-slate-900 tracking-tight",
                ),
                rx.el.p(
                    "Consultá el clima en tiempo real y revisá el historial global de consultas.",
                    class_name="text-slate-600 mt-2 max-w-2xl",
                ),
                class_name="mb-6",
            ),
            rx.el.div(
                rx.match(
                    AuthState.section,
                    ("weather", weather_view()),
                    ("personal", personal_view()),
                    ("stats", stats_view()),
                    ("ai", ai_view()),
                    ("about", about_view()),
                    ("logout", logout_view()),
                    main_menu(),
                ),
            ),
            rx.el.div(
                rx.el.div(
                    rx.icon(
                        "shield-check",
                        class_name="h-5 w-5 text-sky-600 shrink-0 mt-0.5",
                    ),
                    rx.el.div(
                        rx.el.p(
                            "Acceso protegido",
                            class_name="font-semibold text-slate-900 text-sm",
                        ),
                        rx.el.p(
                            "Esta vista solo es accesible con sesión activa. Datos meteorológicos provistos por Open-Meteo (sin API key).",
                            class_name="text-sm text-slate-600 mt-1 leading-relaxed",
                        ),
                    ),
                    class_name="flex gap-3 items-start",
                ),
                class_name="mt-6 bg-sky-50 border border-sky-200 rounded-2xl p-4",
            ),
            class_name="max-w-6xl mx-auto px-4 py-8",
        ),
        class_name="min-h-screen bg-slate-50 font-['Inter']",
    )