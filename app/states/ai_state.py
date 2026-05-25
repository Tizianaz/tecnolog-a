import reflex as rx
import os
import logging


class AIState(rx.State):
    is_loading: bool = False
    error_message: str = ""
    advice: str = ""
    prompt_used: str = ""
    last_city: str = ""
    last_generated_at: str = ""
    model_name: str = "gemini-2.5-flash-lite"

    @rx.var
    def api_key_configured(self) -> bool:
        for k in (
            "GEMINI_API_KEY",
            "GOOGLE_API_KEY",
            "GOOGLE_GENERATIVE_AI_API_KEY",
        ):
            v = os.getenv(k)
            if v and v.strip():
                return True
        return False

    @rx.var
    def has_advice(self) -> bool:
        return self.advice != ""

    def _get_api_key(self) -> str:
        for k in (
            "GEMINI_API_KEY",
            "GOOGLE_API_KEY",
            "GOOGLE_GENERATIVE_AI_API_KEY",
        ):
            v = os.getenv(k)
            if v and v.strip():
                return v.strip()
        return ""

    @rx.event
    def clear_advice(self):
        self.advice = ""
        self.error_message = ""
        self.prompt_used = ""

    @rx.event(background=True)
    async def generate_advice(self):
        from app.states.weather_state import WeatherState
        from datetime import datetime

        async with self:
            if not self.api_key_configured:
                self.error_message = (
                    "No hay clave de API configurada. Definí GEMINI_API_KEY (o GOOGLE_API_KEY, "
                    "o GOOGLE_GENERATIVE_AI_API_KEY) en variables de entorno para habilitar el consejo IA."
                )
                return
            weather = await self.get_state(WeatherState)
            if not weather.has_result:
                self.error_message = "Primero realizá una consulta de clima para generar consejo."
                return
            city = weather.result_city
            country = weather.result_country
            temp = weather.result_temperature
            feels = weather.result_feels_like
            cond = weather.result_condition
            hum = weather.result_humidity
            wind = weather.result_wind
            is_day = weather.result_is_day

            prompt = (
                f"Sos un asistente de moda y bienestar. En español rioplatense, dame un consejo "
                f"de vestimenta práctico y conciso (máximo 6 viñetas) para hoy en {city}"
                f"{', ' + country if country else ''}. Considerá:\n"
                f"- Temperatura: {temp:.1f}°C (sensación {feels:.1f}°C)\n"
                f"- Condición: {cond}\n"
                f"- Humedad: {hum:.0f}%\n"
                f"- Viento: {wind:.1f} km/h\n"
                f"- Periodo: {'día' if is_day == 1 else 'noche'}\n\n"
                f"Incluí: prendas recomendadas, calzado, accesorios (paraguas, abrigo, protector solar) "
                f"y una breve advertencia de salud si corresponde. No inventes datos meteorológicos."
            )
            self.prompt_used = prompt
            self.is_loading = True
            self.error_message = ""
            self.advice = ""
            self.last_city = city
            api_key = self._get_api_key()
            model_name = self.model_name

        text = ""
        user_error = ""
        try:
            from google import genai
            from google.genai import errors as genai_errors

            try:
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                text = (getattr(response, "text", "") or "").strip()
            except genai_errors.ClientError as e:
                code = getattr(e, "code", 0) or 0
                message = ""
                try:
                    raw_msg = getattr(e, "message", "") or ""
                    message = str(raw_msg)
                except Exception:
                    logging.exception("Unexpected error")
                    message = ""
                msg_lower = message.lower()
                is_invalid_key = code == 400 and (
                    "api_key_invalid" in msg_lower
                    or "api key not valid" in msg_lower
                    or "api key" in msg_lower
                )
                if is_invalid_key:
                    logging.warning(
                        "Gemini client error: invalid API key (400)"
                    )
                    user_error = (
                        "La clave de API de Gemini configurada no es válida. "
                        "Reemplazá GOOGLE_API_KEY o GEMINI_API_KEY por una clave activa "
                        "obtenida en Google AI Studio (https://aistudio.google.com/app/apikey) "
                        "y reiniciá la aplicación. La sesión sigue activa y podés seguir "
                        "usando el resto de las opciones."
                    )
                elif code == 403:
                    logging.warning("Gemini client error: 403 forbidden")
                    user_error = (
                        "La clave de API no tiene permisos suficientes para usar el modelo. "
                        "Revisá la configuración de la cuenta en Google AI Studio."
                    )
                elif code == 404:
                    logging.warning("Gemini client error: 404 not found")
                    user_error = (
                        f"El modelo '{model_name}' no está disponible para esta clave. "
                        "Probá con otra clave o esperá a que se actualice el catálogo."
                    )
                elif code == 429:
                    logging.warning("Gemini client error: 429 rate limit")
                    user_error = (
                        "Se alcanzó el límite de uso de la API de Gemini. Esperá unos minutos "
                        "y volvé a intentar."
                    )
                else:
                    logging.warning(f"Gemini client error: status {code}")
                    user_error = (
                        "La API de Gemini rechazó la solicitud. Verificá la clave configurada y "
                        "volvé a intentar."
                    )
            except genai_errors.ServerError as e:
                logging.exception("Unexpected error")
                code = getattr(e, "code", 0) or 0
                logging.warning(f"Gemini server error: status {code}")
                user_error = (
                    "El servicio de Gemini está temporalmente no disponible. Intentá nuevamente "
                    "en unos minutos."
                )
            except genai_errors.APIError as e:
                logging.exception("Unexpected error")
                code = getattr(e, "code", 0) or 0
                logging.warning(f"Gemini API error: status {code}")
                user_error = "Ocurrió un error al comunicarse con la API de Gemini. Intentá nuevamente."
        except ImportError:
            logging.warning("google-genai SDK no está disponible.")
            user_error = (
                "El SDK 'google-genai' no está instalado en el entorno. Instalá la dependencia "
                "para habilitar el consejo IA."
            )
        except Exception as e:
            logging.exception("Unexpected error")
            logging.warning(f"Gemini unexpected error type: {type(e).__name__}")
            user_error = (
                "Ocurrió un error inesperado al generar el consejo IA. La sesión sigue activa; "
                "podés intentar nuevamente o usar el resto de las opciones."
            )

        async with self:
            self.is_loading = False
            if user_error:
                self.error_message = user_error
                return
            if not text:
                self.error_message = "La IA no devolvió contenido. Intentá nuevamente en unos segundos."
                return
            self.advice = text
            self.last_generated_at = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )