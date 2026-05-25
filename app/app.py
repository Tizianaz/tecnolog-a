import reflex as rx
from app.states.auth_state import AuthState
from app.states.weather_state import WeatherState
from app.states.ai_state import AIState
from app.components.access import access_page
from app.components.dashboard import main_dashboard


def index() -> rx.Component:
    return rx.cond(AuthState.is_authenticated, main_dashboard(), access_page())


app = rx.App(
    theme=rx.theme(appearance="light"),
    head_components=[
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(
            rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""
        ),
        rx.el.link(
            href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap",
            rel="stylesheet",
        ),
    ],
)
app.add_page(index, route="/", title="GuardiánClima ITBA")