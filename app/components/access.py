import reflex as rx
from app.states.auth_state import AuthState


def warning_banner() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon(
                "triangle-alert",
                class_name="h-5 w-5 text-amber-600 shrink-0 mt-0.5",
            ),
            rx.el.div(
                rx.el.p(
                    "Aclaración educativa - Persistencia en Raíz de Proyecto",
                    class_name="font-semibold text-amber-900 text-sm",
                ),
                rx.el.p(
                    "El almacenamiento de credenciales en esta app es una simulación con fines didácticos. "
                    "Las contraseñas se guardan en archivos CSV en texto plano (usuarios_simulados.csv, "
                    "passwords_simulados.csv y username,password_simulada.csv) generados en la raíz del proyecto para visibilidad educativa. "
                    "Este patrón NO debe usarse en producción. En un sistema real se debe aplicar hashing con sal (bcrypt, argon2 o scrypt) y nunca almacenar la contraseña original.",
                    class_name="text-amber-800 text-xs mt-1 leading-relaxed",
                ),
            ),
            class_name="flex gap-3 items-start",
        ),
        class_name="bg-amber-50 border border-amber-200 rounded-xl p-4 mb-6",
    )


def menu_card(
    icon: str, title: str, desc: str, btn: str, view: str, color: str
) -> rx.Component:
    return rx.el.button(
        rx.el.div(
            rx.el.div(
                rx.icon(icon, class_name=f"h-6 w-6 {color}"),
                class_name="bg-sky-50 rounded-xl p-3 w-fit",
            ),
            rx.el.h3(title, class_name="text-lg font-bold text-slate-900 mt-4"),
            rx.el.p(
                desc, class_name="text-sm text-slate-600 mt-1 leading-relaxed"
            ),
            rx.el.div(
                rx.el.span(
                    btn, class_name="text-sm font-semibold text-sky-600"
                ),
                rx.icon("arrow-right", class_name="h-4 w-4 text-sky-600"),
                class_name="flex items-center gap-2 mt-4",
            ),
            class_name="text-left",
        ),
        on_click=lambda: AuthState.show_view(view),
        class_name="bg-white border border-slate-200 rounded-2xl p-6 hover:border-sky-400 hover:shadow-md transition-all w-full",
    )


def access_menu() -> rx.Component:
    return rx.el.div(
        warning_banner(),
        rx.el.div(
            menu_card(
                "log-in",
                "Iniciar Sesión",
                "Accedé con tu usuario registrado para consultar el clima.",
                "Ingresar",
                "login",
                "text-sky-600",
            ),
            menu_card(
                "user-plus",
                "Registrarse",
                "Creá una nueva cuenta con contraseña validada por seguridad.",
                "Crear cuenta",
                "register",
                "text-emerald-600",
            ),
            class_name="grid grid-cols-1 md:grid-cols-2 gap-4",
        ),
        rx.el.div(
            rx.el.div(
                rx.icon("info", class_name="h-4 w-4 text-slate-500"),
                rx.el.p(
                    "Usuarios demo: ",
                    rx.el.code(
                        "demo / Demo1234!",
                        class_name="bg-slate-100 px-2 py-0.5 rounded text-xs font-mono",
                    ),
                    " · ",
                    rx.el.code(
                        "itba / Guardian2024@",
                        class_name="bg-slate-100 px-2 py-0.5 rounded text-xs font-mono",
                    ),
                    class_name="text-xs text-slate-600",
                ),
                class_name="flex items-center gap-2 flex-wrap",
            ),
            class_name="mt-6 p-3 bg-slate-50 border border-slate-200 rounded-xl",
        ),
    )


def login_view() -> rx.Component:
    return rx.el.div(
        rx.el.button(
            rx.icon("arrow-left", class_name="h-4 w-4"),
            "Volver al menú",
            on_click=lambda: AuthState.show_view("menu"),
            class_name="flex items-center gap-2 text-sm text-slate-600 hover:text-sky-600 mb-4 font-medium",
        ),
        rx.el.div(
            rx.el.div(
                rx.icon("log-in", class_name="h-7 w-7 text-sky-600"),
                class_name="bg-sky-50 rounded-xl p-3 w-fit mb-4",
            ),
            rx.el.h2(
                "Iniciar Sesión", class_name="text-2xl font-bold text-slate-900"
            ),
            rx.el.p(
                "Ingresá tus credenciales para acceder.",
                class_name="text-sm text-slate-600 mt-1 mb-6",
            ),
            rx.el.div(
                rx.el.label(
                    "Usuario",
                    class_name="block text-sm font-semibold text-slate-700 mb-1.5",
                ),
                rx.el.input(
                    placeholder="tu_usuario",
                    default_value=AuthState.login_username,
                    on_change=AuthState.set_login_username.debounce(300),
                    class_name="w-full px-4 py-2.5 border border-slate-300 rounded-xl focus:border-sky-500 focus:ring-2 focus:ring-sky-100 outline-none transition text-slate-900",
                ),
                class_name="mb-4",
            ),
            rx.el.div(
                rx.el.label(
                    "Contraseña",
                    class_name="block text-sm font-semibold text-slate-700 mb-1.5",
                ),
                rx.el.input(
                    type="password",
                    placeholder="••••••••",
                    default_value=AuthState.login_password,
                    on_change=AuthState.set_login_password.debounce(300),
                    class_name="w-full px-4 py-2.5 border border-slate-300 rounded-xl focus:border-sky-500 focus:ring-2 focus:ring-sky-100 outline-none transition text-slate-900",
                ),
                class_name="mb-4",
            ),
            rx.cond(
                AuthState.login_error != "",
                rx.el.div(
                    rx.icon(
                        "circle-x", class_name="h-4 w-4 text-red-600 shrink-0"
                    ),
                    rx.el.p(
                        AuthState.login_error, class_name="text-sm text-red-700"
                    ),
                    class_name="flex items-center gap-2 bg-red-50 border border-red-200 rounded-xl p-3 mb-4",
                ),
                rx.fragment(),
            ),
            rx.el.button(
                "Ingresar",
                on_click=AuthState.do_login,
                class_name="w-full bg-sky-600 hover:bg-sky-700 text-white font-semibold py-2.5 rounded-xl transition shadow-sm",
            ),
            rx.cond(
                AuthState.login_attempts >= 2,
                rx.el.div(
                    rx.el.button(
                        rx.icon("rotate-ccw", class_name="h-4 w-4"),
                        "Reintentar (limpiar campos)",
                        on_click=AuthState.reset_login_form,
                        class_name="flex items-center justify-center gap-2 w-full mt-3 text-sm text-slate-600 hover:text-sky-600 font-medium py-2",
                    ),
                ),
                rx.fragment(),
            ),
            rx.el.div(
                rx.el.span(
                    "¿No tenés cuenta? ", class_name="text-sm text-slate-600"
                ),
                rx.el.button(
                    "Registrate",
                    on_click=lambda: AuthState.show_view("register"),
                    class_name="text-sm text-sky-600 hover:text-sky-700 font-semibold",
                ),
                class_name="text-center mt-4",
            ),
            class_name="bg-white border border-slate-200 rounded-2xl p-6 sm:p-8",
        ),
    )


def strength_bar() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                class_name=rx.cond(
                    AuthState.password_score < 40,
                    "h-full bg-red-500 rounded-full transition-all",
                    rx.cond(
                        AuthState.password_score < 60,
                        "h-full bg-orange-500 rounded-full transition-all",
                        rx.cond(
                            AuthState.password_score < 80,
                            "h-full bg-yellow-500 rounded-full transition-all",
                            "h-full bg-emerald-500 rounded-full transition-all",
                        ),
                    ),
                ),
                style={"width": AuthState.password_score.to_string() + "%"},
            ),
            class_name="h-2 bg-slate-200 rounded-full overflow-hidden",
        ),
        rx.el.div(
            rx.el.span("Fortaleza: ", class_name="text-xs text-slate-600"),
            rx.el.span(
                AuthState.password_strength_label,
                class_name=rx.cond(
                    AuthState.password_score < 60,
                    "text-xs font-bold text-red-600",
                    rx.cond(
                        AuthState.password_score < 80,
                        "text-xs font-bold text-yellow-700",
                        "text-xs font-bold text-emerald-600",
                    ),
                ),
            ),
            rx.el.span(
                f" · {AuthState.password_score}/100",
                class_name="text-xs text-slate-500 ml-1",
            ),
            class_name="mt-1.5 flex items-center",
        ),
        class_name="mt-2",
    )


def register_view() -> rx.Component:
    return rx.el.div(
        rx.el.button(
            rx.icon("arrow-left", class_name="h-4 w-4"),
            "Volver al menú",
            on_click=lambda: AuthState.show_view("menu"),
            class_name="flex items-center gap-2 text-sm text-slate-600 hover:text-sky-600 mb-4 font-medium",
        ),
        rx.el.div(
            rx.el.div(
                rx.icon("user-plus", class_name="h-7 w-7 text-emerald-600"),
                class_name="bg-emerald-50 rounded-xl p-3 w-fit mb-4",
            ),
            rx.el.h2(
                "Crear cuenta", class_name="text-2xl font-bold text-slate-900"
            ),
            rx.el.p(
                "Elegí un usuario y una contraseña segura.",
                class_name="text-sm text-slate-600 mt-1 mb-6",
            ),
            rx.el.div(
                rx.el.label(
                    "Usuario",
                    class_name="block text-sm font-semibold text-slate-700 mb-1.5",
                ),
                rx.el.input(
                    placeholder="3-20 caracteres (a-z, 0-9, _)",
                    default_value=AuthState.reg_username,
                    on_change=AuthState.set_reg_username.debounce(300),
                    class_name="w-full px-4 py-2.5 border border-slate-300 rounded-xl focus:border-sky-500 focus:ring-2 focus:ring-sky-100 outline-none transition text-slate-900",
                ),
                rx.cond(
                    AuthState.reg_username != "",
                    rx.cond(
                        AuthState.username_valid_format
                        & AuthState.username_available,
                        rx.el.p(
                            rx.icon("check", class_name="h-3 w-3 inline"),
                            " Disponible",
                            class_name="text-xs text-emerald-600 mt-1 font-medium",
                        ),
                        rx.cond(
                            ~AuthState.username_valid_format,
                            rx.el.p(
                                "Formato inválido. Usá 3-20 caracteres alfanuméricos.",
                                class_name="text-xs text-red-600 mt-1 font-medium",
                            ),
                            rx.el.p(
                                "Ese usuario ya está en uso.",
                                class_name="text-xs text-red-600 mt-1 font-medium",
                            ),
                        ),
                    ),
                    rx.fragment(),
                ),
                class_name="mb-4",
            ),
            rx.el.div(
                rx.el.label(
                    "Contraseña",
                    class_name="block text-sm font-semibold text-slate-700 mb-1.5",
                ),
                rx.el.input(
                    type="password",
                    placeholder="Creá una contraseña fuerte",
                    default_value=AuthState.reg_password,
                    on_change=AuthState.set_reg_password.debounce(300),
                    class_name="w-full px-4 py-2.5 border border-slate-300 rounded-xl focus:border-sky-500 focus:ring-2 focus:ring-sky-100 outline-none transition text-slate-900",
                ),
                rx.cond(
                    AuthState.reg_password != "", strength_bar(), rx.fragment()
                ),
                class_name="mb-4",
            ),
            rx.cond(
                AuthState.reg_password != "",
                rx.el.div(
                    rx.el.p(
                        "Criterios",
                        class_name="text-xs font-semibold text-slate-700 mb-2",
                    ),
                    rx.el.div(
                        rx.foreach(
                            AuthState.password_satisfied,
                            lambda c: rx.el.div(
                                rx.icon(
                                    "circle-check",
                                    class_name="h-4 w-4 text-emerald-600 shrink-0",
                                ),
                                rx.el.span(
                                    c, class_name="text-xs text-slate-700"
                                ),
                                class_name="flex items-center gap-2",
                            ),
                        ),
                        rx.foreach(
                            AuthState.password_suggestions,
                            lambda s: rx.el.div(
                                rx.icon(
                                    "circle-alert",
                                    class_name="h-4 w-4 text-amber-600 shrink-0",
                                ),
                                rx.el.span(
                                    s, class_name="text-xs text-slate-700"
                                ),
                                class_name="flex items-center gap-2",
                            ),
                        ),
                        class_name="flex flex-col gap-1.5",
                    ),
                    class_name="bg-slate-50 border border-slate-200 rounded-xl p-3 mb-4",
                ),
                rx.fragment(),
            ),
            rx.el.div(
                rx.el.label(
                    "Confirmar contraseña",
                    class_name="block text-sm font-semibold text-slate-700 mb-1.5",
                ),
                rx.el.input(
                    type="password",
                    placeholder="Repetí la contraseña",
                    default_value=AuthState.reg_confirm,
                    on_change=AuthState.set_reg_confirm.debounce(300),
                    class_name="w-full px-4 py-2.5 border border-slate-300 rounded-xl focus:border-sky-500 focus:ring-2 focus:ring-sky-100 outline-none transition text-slate-900",
                ),
                rx.cond(
                    (AuthState.reg_confirm != "")
                    & (AuthState.reg_password != AuthState.reg_confirm),
                    rx.el.p(
                        "Las contraseñas no coinciden.",
                        class_name="text-xs text-red-600 mt-1 font-medium",
                    ),
                    rx.fragment(),
                ),
                class_name="mb-4",
            ),
            rx.cond(
                AuthState.reg_error != "",
                rx.el.div(
                    rx.icon(
                        "circle-x", class_name="h-4 w-4 text-red-600 shrink-0"
                    ),
                    rx.el.p(
                        AuthState.reg_error, class_name="text-sm text-red-700"
                    ),
                    class_name="flex items-center gap-2 bg-red-50 border border-red-200 rounded-xl p-3 mb-4",
                ),
                rx.fragment(),
            ),
            rx.el.button(
                "Crear cuenta",
                on_click=AuthState.do_register,
                class_name="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-semibold py-2.5 rounded-xl transition shadow-sm",
            ),
            rx.el.div(
                rx.el.span(
                    "¿Ya tenés cuenta? ", class_name="text-sm text-slate-600"
                ),
                rx.el.button(
                    "Iniciá sesión",
                    on_click=lambda: AuthState.show_view("login"),
                    class_name="text-sm text-sky-600 hover:text-sky-700 font-semibold",
                ),
                class_name="text-center mt-4",
            ),
            class_name="bg-white border border-slate-200 rounded-2xl p-6 sm:p-8",
        ),
    )


def access_page() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.div(
                    rx.icon("cloud-sun", class_name="h-7 w-7 text-sky-600"),
                    class_name="bg-white border border-slate-200 rounded-xl p-2.5 shadow-sm",
                ),
                rx.el.div(
                    rx.el.h1(
                        "GuardiánClima ITBA",
                        class_name="text-xl sm:text-2xl font-extrabold text-slate-900 tracking-tight",
                    ),
                    rx.el.p(
                        "Tu portal seguro al clima",
                        class_name="text-xs text-slate-500",
                    ),
                ),
                class_name="flex items-center gap-3 mb-8",
            ),
            rx.match(
                AuthState.view,
                ("login", login_view()),
                ("register", register_view()),
                access_menu(),
            ),
            class_name="w-full max-w-2xl mx-auto",
        ),
        class_name="min-h-screen bg-slate-50 px-4 py-10 sm:py-16 font-['Inter']",
    )