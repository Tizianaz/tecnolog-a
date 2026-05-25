import reflex as rx
from app.states.ai_state import AIState
from app.states.weather_state import WeatherState


def blocked_state() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon(
                "shield-alert",
                class_name="h-6 w-6 text-amber-600 shrink-0 mt-0.5",
            ),
            rx.el.div(
                rx.el.p(
                    "Consejo IA bloqueado: falta configuración de API",
                    class_name="font-bold text-amber-900 text-sm",
                ),
                rx.el.p(
                    "Por seguridad, esta función solo se activa cuando hay una clave real configurada en variables de entorno. "
                    "No se generan respuestas falsas ni simuladas.",
                    class_name="text-xs text-amber-800 mt-1 leading-relaxed",
                ),
                rx.el.div(
                    rx.el.p(
                        "Variables aceptadas (en orden de prioridad):",
                        class_name="text-xs font-semibold text-amber-900 mt-3",
                    ),
                    rx.el.ul(
                        rx.el.li(
                            rx.el.code(
                                "GEMINI_API_KEY",
                                class_name="bg-white px-2 py-0.5 rounded text-[11px] font-mono border border-amber-200",
                            ),
                            class_name="mt-1",
                        ),
                        rx.el.li(
                            rx.el.code(
                                "GOOGLE_API_KEY",
                                class_name="bg-white px-2 py-0.5 rounded text-[11px] font-mono border border-amber-200",
                            ),
                            class_name="mt-1",
                        ),
                        rx.el.li(
                            rx.el.code(
                                "GOOGLE_GENERATIVE_AI_API_KEY",
                                class_name="bg-white px-2 py-0.5 rounded text-[11px] font-mono border border-amber-200",
                            ),
                            class_name="mt-1",
                        ),
                        class_name="list-disc list-inside",
                    ),
                ),
                rx.el.p(
                    "Una vez configurada y reiniciada la app, este panel habilitará automáticamente el botón para generar consejo personalizado con Google Gemini.",
                    class_name="text-xs text-amber-800 mt-3 leading-relaxed",
                ),
            ),
            class_name="flex gap-3 items-start",
        ),
        class_name="bg-amber-50 border border-amber-200 rounded-xl p-4",
    )


def prompt_panel() -> rx.Component:
    return rx.cond(
        AIState.prompt_used != "",
        rx.el.details(
            rx.el.summary(
                rx.el.div(
                    rx.icon("file-text", class_name="h-4 w-4 text-slate-500"),
                    rx.el.span(
                        "Ver contexto enviado al modelo",
                        class_name="text-xs font-semibold text-slate-700",
                    ),
                    class_name="flex items-center gap-2 cursor-pointer",
                ),
                class_name="list-none",
            ),
            rx.el.pre(
                AIState.prompt_used,
                class_name="text-[11px] font-mono text-slate-700 bg-slate-50 border border-slate-200 rounded-lg p-3 mt-2 whitespace-pre-wrap leading-relaxed",
            ),
            class_name="mt-3",
        ),
        rx.fragment(),
    )


def advice_display() -> rx.Component:
    return rx.cond(
        AIState.has_advice,
        rx.el.div(
            rx.el.div(
                rx.el.div(
                    rx.icon("sparkles", class_name="h-4 w-4 text-violet-600"),
                    rx.el.span(
                        f"Consejo para {AIState.last_city}",
                        class_name="text-xs font-bold text-violet-900",
                    ),
                    class_name="flex items-center gap-1.5",
                ),
                rx.el.span(
                    AIState.last_generated_at,
                    class_name="text-[10px] font-mono text-slate-500",
                ),
                class_name="flex items-center justify-between mb-2",
            ),
            rx.el.div(
                AIState.advice,
                class_name="text-sm text-slate-800 leading-relaxed whitespace-pre-wrap",
            ),
            class_name="bg-violet-50 border border-violet-200 rounded-xl p-4 mt-3",
        ),
        rx.fragment(),
    )


def ai_advice_card() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon("sparkles", class_name="h-5 w-5 text-violet-600"),
                class_name="bg-violet-50 rounded-lg p-2",
            ),
            rx.el.div(
                rx.el.h2(
                    "Consejo de vestimenta con IA",
                    class_name="text-lg font-bold text-slate-900",
                ),
                rx.el.p(
                    "Recomendación personalizada usando Google Gemini sobre la última consulta de clima.",
                    class_name="text-xs text-slate-600",
                ),
            ),
            class_name="flex items-center gap-3 mb-4",
        ),
        rx.cond(
            AIState.api_key_configured,
            rx.el.div(
                rx.el.div(
                    rx.el.div(
                        rx.icon(
                            "circle-check",
                            class_name="h-4 w-4 text-emerald-600",
                        ),
                        rx.el.span(
                            "API configurada",
                            class_name="text-xs font-semibold text-emerald-700",
                        ),
                        class_name="flex items-center gap-1.5 px-2.5 py-1 bg-emerald-50 border border-emerald-200 rounded-full w-fit",
                    ),
                    rx.el.span(
                        f"Modelo: {AIState.model_name}",
                        class_name="text-xs font-mono text-slate-500",
                    ),
                    class_name="flex items-center justify-between flex-wrap gap-2 mb-3",
                ),
                rx.cond(
                    WeatherState.has_result,
                    rx.el.div(
                        rx.el.p(
                            "Última consulta disponible:",
                            class_name="text-xs font-semibold text-slate-600",
                        ),
                        rx.el.div(
                            rx.icon(
                                "map-pin", class_name="h-3.5 w-3.5 text-sky-600"
                            ),
                            rx.el.span(
                                WeatherState.result_city,
                                class_name="text-sm font-bold text-slate-900",
                            ),
                            rx.el.span("·", class_name="text-slate-300"),
                            rx.el.span(
                                f"{WeatherState.result_temperature:.1f}°C",
                                class_name="text-xs font-bold text-orange-700",
                            ),
                            rx.el.span("·", class_name="text-slate-300"),
                            rx.el.span(
                                WeatherState.result_condition,
                                class_name="text-xs text-slate-700",
                            ),
                            class_name="flex items-center gap-2 mt-1 flex-wrap",
                        ),
                        class_name="bg-slate-50 border border-slate-200 rounded-xl p-3 mb-3",
                    ),
                    rx.el.div(
                        rx.icon("info", class_name="h-4 w-4 text-slate-500"),
                        rx.el.p(
                            "Consultá un clima primero para habilitar el consejo IA.",
                            class_name="text-xs text-slate-600",
                        ),
                        class_name="flex items-center gap-2 bg-slate-50 border border-slate-200 rounded-xl p-3 mb-3",
                    ),
                ),
                rx.el.div(
                    rx.el.button(
                        rx.cond(
                            AIState.is_loading,
                            rx.el.div(
                                rx.spinner(size="2"),
                                "Generando consejo...",
                                class_name="flex items-center gap-2",
                            ),
                            rx.el.div(
                                rx.icon("wand-sparkles", class_name="h-4 w-4"),
                                "Generar consejo IA",
                                class_name="flex items-center gap-2",
                            ),
                        ),
                        on_click=AIState.generate_advice,
                        disabled=AIState.is_loading | ~WeatherState.has_result,
                        class_name="px-5 py-2.5 bg-violet-600 hover:bg-violet-700 text-white font-semibold rounded-xl transition shadow-sm disabled:opacity-50 disabled:cursor-not-allowed",
                    ),
                    rx.cond(
                        AIState.has_advice,
                        rx.el.button(
                            rx.icon("x", class_name="h-4 w-4"),
                            "Limpiar",
                            on_click=AIState.clear_advice,
                            class_name="flex items-center gap-2 px-3 py-2.5 bg-white border border-slate-200 rounded-xl text-sm font-semibold text-slate-700 hover:border-slate-400 transition",
                        ),
                        rx.fragment(),
                    ),
                    class_name="flex items-center gap-2 flex-wrap",
                ),
                rx.cond(
                    AIState.error_message != "",
                    rx.el.div(
                        rx.icon(
                            "circle-x",
                            class_name="h-4 w-4 text-red-600 shrink-0 mt-0.5",
                        ),
                        rx.el.p(
                            AIState.error_message,
                            class_name="text-sm text-red-700 leading-relaxed",
                        ),
                        class_name="flex items-start gap-2 bg-red-50 border border-red-200 rounded-xl p-3 mt-3",
                    ),
                    rx.fragment(),
                ),
                advice_display(),
                prompt_panel(),
            ),
            blocked_state(),
        ),
        class_name="bg-white border border-slate-200 rounded-2xl p-5",
    )