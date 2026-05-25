import reflex as rx
import re
import csv
import logging
from pathlib import Path

USERS_CSV = Path("usuarios_simulados.csv")
PASSWORDS_CSV = Path("passwords_simulados.csv")
COMBINED_CSV = Path("username,password_simulada.csv")

DEFAULT_USERS: dict[str, str] = {"demo": "Demo1234!", "itba": "Guardian2024@"}


def _load_users_from_csv() -> dict[str, str]:
    """Load users from the combined CSV file (authoritative source)."""
    users: dict[str, str] = {}
    try:
        if COMBINED_CSV.exists():
            with COMBINED_CSV.open("r", newline="", encoding="utf-8") as f:
                reader = csv.reader(f)
                rows = list(reader)
                start_idx = 0
                if (
                    rows
                    and rows[0]
                    and rows[0][0].strip().lower() in ("username", "usuario")
                ):
                    start_idx = 1
                for row in rows[start_idx:]:
                    if len(row) >= 2:
                        u = row[0].strip()
                        p = row[1]
                        if u:
                            users[u] = p
        if USERS_CSV.exists():
            with USERS_CSV.open("r", newline="", encoding="utf-8") as f:
                reader = csv.reader(f)
                rows = list(reader)
                start_idx = (
                    1
                    if rows
                    and rows[0]
                    and rows[0][0].strip().lower() in ("username", "usuario")
                    else 0
                )
                for row in rows[start_idx:]:
                    if row and row[0].strip() and row[0].strip() not in users:
                        users[row[0].strip()] = ""
    except Exception as e:
        logging.exception(f"Error loading users CSV: {e}")
    return users


def _persist_users_to_csv(users: dict[str, str]) -> None:
    """Persist all users to the three required CSV files."""
    try:
        with USERS_CSV.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["username"])
            for u in users.keys():
                writer.writerow([u])
        with PASSWORDS_CSV.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["password_simulada"])
            for p in users.values():
                writer.writerow([p])
        with COMBINED_CSV.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["username", "password_simulada"])
            for u, p in users.items():
                writer.writerow([u, p])
    except Exception as e:
        logging.exception(f"Error persisting users CSV: {e}")


def _initialize_user_store() -> dict[str, str]:
    """Initialize CSV files with defaults if missing, then load."""
    loaded = _load_users_from_csv()
    merged: dict[str, str] = {}
    for u, p in DEFAULT_USERS.items():
        merged[u] = p
    for u, p in loaded.items():
        if p:
            merged[u] = p
        elif u not in merged:
            merged[u] = ""

    # Enforce file existence and content proactively on initialization / app startup
    files_missing_or_empty = not (
        USERS_CSV.exists()
        and USERS_CSV.stat().st_size > 15
        and PASSWORDS_CSV.exists()
        and PASSWORDS_CSV.stat().st_size > 25
        and COMBINED_CSV.exists()
        and COMBINED_CSV.stat().st_size > 35
    )
    if files_missing_or_empty or not loaded:
        _persist_users_to_csv(merged)
    return merged


def score_password(password: str) -> tuple[int, list[str], list[str]]:
    """Return (score 0-100, satisfied_criteria, suggestions)."""
    satisfied: list[str] = []
    suggestions: list[str] = []
    score = 0

    if len(password) >= 8:
        satisfied.append("Al menos 8 caracteres")
        score += 20
    else:
        suggestions.append("Usá al menos 8 caracteres")

    if len(password) >= 12:
        satisfied.append("12+ caracteres (excelente longitud)")
        score += 10
    else:
        suggestions.append("Considerá 12 o más caracteres para mayor seguridad")

    if re.search(r"[A-Z]", password):
        satisfied.append("Contiene mayúsculas")
        score += 15
    else:
        suggestions.append("Agregá al menos una letra mayúscula (A-Z)")

    if re.search(r"[a-z]", password):
        satisfied.append("Contiene minúsculas")
        score += 15
    else:
        suggestions.append("Agregá al menos una letra minúscula (a-z)")

    if re.search(r"\d", password):
        satisfied.append("Contiene números")
        score += 15
    else:
        suggestions.append("Agregá al menos un número (0-9)")

    if re.search(r"[^A-Za-z0-9]", password):
        satisfied.append("Contiene caracteres especiales")
        score += 15
    else:
        suggestions.append("Agregá un carácter especial (!@#$%&*...)")

    common = {
        "123456",
        "password",
        "qwerty",
        "111111",
        "abc123",
        "contraseña",
        "admin",
        "12345678",
    }
    if password.lower() in common:
        suggestions.append("Evitá contraseñas comunes o predecibles")
        score = max(0, score - 40)
    else:
        score += 10

    return min(score, 100), satisfied, suggestions


class AuthState(rx.State):
    # Simulated user store: username -> password (loaded from CSV on init)
    users: dict[str, str] = _initialize_user_store()

    # Session - persisted in browser localStorage so refresh/reconnect/hot-reload do not log out the user
    current_user: str = rx.LocalStorage(
        "", name="guardianclima_current_user", sync=True
    )

    # View state: "menu", "login", "register"
    view: str = "menu"

    # Authenticated section: "menu", "weather", "personal", "stats", "ai", "about"
    section: str = "menu"

    # Login form
    login_username: str = ""
    login_password: str = ""
    login_error: str = ""
    login_attempts: int = 0

    # Register form
    reg_username: str = ""
    reg_password: str = ""
    reg_confirm: str = ""
    reg_error: str = ""
    reg_success: str = ""

    @rx.var
    def is_authenticated(self) -> bool:
        return self.current_user != ""

    @rx.var
    def password_score(self) -> int:
        return score_password(self.reg_password)[0]

    @rx.var
    def password_satisfied(self) -> list[str]:
        return score_password(self.reg_password)[1]

    @rx.var
    def password_suggestions(self) -> list[str]:
        return score_password(self.reg_password)[2]

    @rx.var
    def password_strength_label(self) -> str:
        s = self.password_score
        if s == 0:
            return "Sin contraseña"
        if s < 40:
            return "Muy débil"
        if s < 60:
            return "Débil"
        if s < 80:
            return "Aceptable"
        if s < 95:
            return "Fuerte"
        return "Excelente"

    @rx.var
    def username_available(self) -> bool:
        if not self.reg_username:
            return False
        return self.reg_username not in self.users

    @rx.var
    def username_valid_format(self) -> bool:
        return bool(re.match(r"^[A-Za-z0-9_]{3,20}$", self.reg_username))

    @rx.event
    def show_view(self, view: str):
        self.view = view
        self.login_error = ""
        self.reg_error = ""
        self.reg_success = ""

    @rx.event
    def show_section(self, section: str):
        self.section = section

    @rx.event
    def set_login_username(self, v: str):
        self.login_username = v

    @rx.event
    def set_login_password(self, v: str):
        self.login_password = v

    @rx.event
    def set_reg_username(self, v: str):
        self.reg_username = v

    @rx.event
    def set_reg_password(self, v: str):
        self.reg_password = v

    @rx.event
    def set_reg_confirm(self, v: str):
        self.reg_confirm = v

    @rx.event
    def do_login(self):
        u = self.login_username.strip()
        p = self.login_password
        if not u or not p:
            self.login_error = "Completá usuario y contraseña."
            return
        if u in self.users and self.users[u] == p:
            self.current_user = u
            self.login_error = ""
            self.login_attempts = 0
            self.login_username = ""
            self.login_password = ""
            return rx.toast.success(f"¡Bienvenido, {u}!")
        self.login_attempts += 1
        self.login_error = (
            f"Credenciales inválidas. Intento #{self.login_attempts}."
        )

    @rx.event
    def do_register(self):
        if not self.username_valid_format:
            self.reg_error = "Usuario inválido. Usá 3-20 caracteres alfanuméricos o guión bajo."
            return
        if not self.username_available:
            self.reg_error = "Ese nombre de usuario ya existe. Probá otro."
            return
        if self.password_score < 60:
            self.reg_error = "La contraseña aún es débil. Seguí las sugerencias para fortalecerla."
            return
        if self.reg_password != self.reg_confirm:
            self.reg_error = "Las contraseñas no coinciden."
            return
        self.users[self.reg_username] = self.reg_password
        _persist_users_to_csv(self.users)
        self.reg_success = f"Cuenta creada para '{self.reg_username}'. Ya podés iniciar sesión."
        self.reg_error = ""
        new_user = self.reg_username
        self.reg_username = ""
        self.reg_password = ""
        self.reg_confirm = ""
        self.login_username = new_user
        self.view = "login"
        return rx.toast.success("Registro exitoso. Iniciá sesión.")

    @rx.event
    def logout(self):
        self.current_user = ""
        self.view = "menu"
        self.section = "menu"
        return rx.toast.info("Sesión cerrada.")

    @rx.event
    def reset_login_form(self):
        self.login_username = ""
        self.login_password = ""
        self.login_error = ""