import reflex as rx


def about_item(icon: str, title: str, body: str) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.icon(icon, class_name="h-5 w-5 text-sky-600"),
            class_name="bg-sky-50 rounded-lg p-2 w-fit shrink-0",
        ),
        rx.el.div(
            rx.el.p(title, class_name="text-sm font-bold text-slate-900"),
            rx.el.p(
                body,
                class_name="text-xs text-slate-600 mt-1 leading-relaxed",
            ),
        ),
        class_name="flex items-start gap-3 p-4 bg-white border border-slate-200 rounded-xl",
    )


def about_section() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.icon("info", class_name="h-5 w-5 text-sky-600"),
                class_name="bg-sky-50 rounded-lg p-2",
            ),
            rx.el.div(
                rx.el.h2(
                    "Acerca de GuardiánClima ITBA",
                    class_name="text-lg font-bold text-slate-900",
                ),
                rx.el.p(
                    "Descripción completa del proyecto, instrucciones de uso, comportamiento interno y créditos.",
                    class_name="text-xs text-slate-600",
                ),
            ),
            class_name="flex items-center gap-3 mb-4",
        ),
        rx.el.div(
            rx.el.p(
                "Descripción del proyecto",
                class_name="text-sm font-bold text-slate-900 mb-2",
            ),
            rx.el.p(
                "GuardiánClima ITBA es una aplicación full-stack desarrollada como challenge académico del Instituto "
                "Tecnológico de Buenos Aires. Su objetivo es integrar de forma práctica los seis ejes del desafío: "
                "programación, ciberseguridad, análisis de datos, inteligencia artificial, cloud computing y "
                "conectividad. La aplicación permite a un usuario registrado iniciar sesión, consultar el clima en "
                "cualquier ciudad del mundo en tiempo real, mantener un historial global de consultas en formato CSV, "
                "explorar estadísticas agregadas, exportar reportes y solicitar un consejo de vestimenta personalizado "
                "generado por inteligencia artificial sobre la base del último clima consultado.",
                class_name="text-xs text-slate-700 leading-relaxed mb-4",
            ),
            class_name="bg-sky-50/40 border border-sky-200 rounded-xl p-4 mb-4",
        ),
        rx.el.div(
            about_item(
                "log-in",
                "Flujo de acceso (registro e inicio de sesión)",
                "Al abrir la app, el usuario llega al menú de acceso con dos opciones: 'Iniciar Sesión' (para usuarios "
                "ya registrados) y 'Registrarse' (para crear una nueva cuenta). En el registro se valida que el nombre "
                "de usuario tenga 3-20 caracteres alfanuméricos o guión bajo y que esté disponible. La contraseña se "
                "evalúa con un puntaje 0-100 según longitud, mayúsculas, minúsculas, dígitos, caracteres especiales y "
                "no estar en la lista de contraseñas comunes. Solo se acepta si el puntaje supera 60 y coincide con la "
                "confirmación. Una vez creada, queda persistida en los CSV y puede usarse para iniciar sesión.",
            ),
            about_item(
                "list-ordered",
                "Opción 1 — Consultar Clima Actual",
                "Permite buscar una ciudad por nombre. La app llama primero al endpoint de geocoding de Open-Meteo "
                "para obtener latitud, longitud, país y zona horaria, y luego al endpoint /v1/forecast para recuperar "
                "temperatura, sensación térmica, humedad relativa, velocidad y dirección del viento, ráfagas, código "
                "WMO (que se traduce a una descripción legible en español) e indicador día/noche. Cada consulta exitosa "
                "se agrega automáticamente al historial global persistido en historial_global.csv.",
            ),
            about_item(
                "user-search",
                "Opción 2 — Mi Historial Personal por Ciudad",
                "Filtra el historial global mostrando únicamente las consultas del usuario autenticado. Permite "
                "buscar por nombre de ciudad o dejar el filtro vacío para ver todo. La fuente de datos es el mismo "
                "archivo historial_global.csv, garantizando coherencia entre vistas.",
            ),
            about_item(
                "chart-column",
                "Opción 3 — Estadísticas Globales y Exportación CSV",
                "Calcula en tiempo real métricas agregadas sobre todo el historial: total de consultas, usuarios y "
                "ciudades únicas, temperatura promedio/mínima/máxima, humedad media y viento medio. Genera un ranking "
                "de las ciudades más consultadas (GROUP BY + ORDER BY) y la distribución/moda de condiciones climáticas. "
                "Permite exportar tanto el historial completo "
                "como un reporte de estadísticas en formato CSV listo para abrirse en Excel, pandas o cualquier "
                "herramienta de BI para preparar gráficos.",
            ),
            about_item(
                "sparkles",
                "Opción 4 — Consejo IA (Google Gemini)",
                "Construye un prompt en español rioplatense con los datos meteorológicos exactos de la última consulta "
                "(ciudad, temperatura, sensación, condición, humedad, viento, día/noche) y lo envía al modelo "
                "gemini-1.5-flash mediante el SDK google-generativeai. La IA devuelve un consejo de vestimenta práctico "
                "en viñetas con prendas, calzado, accesorios y advertencias de salud si corresponde. Si no hay clave de "
                "API válida en variables de entorno, el botón se bloquea con un mensaje claro y NO se generan "
                "respuestas falsas ni simuladas. La sesión del usuario permanece activa y puede seguir usando el resto "
                "de las opciones sin problemas.",
            ),
            about_item(
                "info",
                "Opción 5 — Acerca De",
                "Esta misma sección. Reúne instrucciones, comportamiento interno, advertencia de seguridad, créditos "
                "y descripción técnica del proyecto para fines pedagógicos.",
            ),
            about_item(
                "log-out",
                "Opción 6 — Cerrar Sesión",
                "Cierra la sesión únicamente cuando el usuario lo confirma de forma explícita haciendo clic en el "
                "botón 'Sí, cerrar sesión'. La navegación entre el resto de las opciones (incluida la de IA sin clave) "
                "nunca cierra la sesión automáticamente. Al confirmar, vuelve al menú de acceso inicial y los datos "
                "del historial global permanecen guardados en disco.",
            ),
            about_item(
                "cog",
                "Comportamiento interno: usuarios y validación",
                "Las credenciales simuladas se persisten en tres archivos CSV: usuarios_simulados.csv (lista de "
                "nombres), passwords_simulados.csv (lista de contraseñas) y username,password_simulada.csv "
                "(combinación autoritativa). Al arrancar, la app inicializa los archivos con los usuarios demo "
                "(demo/Demo1234! e itba/Guardian2024@) si no existen, y luego carga todos los usuarios persistidos. "
                "Cada nuevo registro reescribe los tres CSV para mantener coherencia.",
            ),
            about_item(
                "shield-alert",
                "Advertencia de seguridad y hashing",
                "ATENCIÓN: el almacenamiento de contraseñas en texto plano dentro de archivos CSV es exclusivamente "
                "didáctico y NO debe replicarse en producción bajo ningún concepto. En un sistema real las "
                "contraseñas deben pasar por una función de hashing con sal como bcrypt, argon2 o scrypt antes de "
                "persistirse, y los secretos (claves de API, tokens) deben gestionarse mediante servicios cloud como "
                "AWS KMS, Google Secret Manager o HashiCorp Vault. En esta app las claves de IA nunca están "
                "hardcodeadas: se leen únicamente de las variables de entorno GEMINI_API_KEY, GOOGLE_API_KEY o "
                "GOOGLE_GENERATIVE_AI_API_KEY.",
            ),
            about_item(
                "cloud-sun",
                "Comportamiento interno: clima y CSV global",
                "Cada consulta de clima invoca dos endpoints de Open-Meteo (geocoding-api y api.open-meteo.com) sin "
                "necesidad de API key. La respuesta se persiste como una fila en historial_global.csv con las "
                "columnas exactas requeridas por el challenge: NombreDeUsuario, Ciudad, FechaHora, Temperatura_C, "
                "Condicion_Clima, Humedad_Porcentaje y Viento_kmh. La fecha y hora se generan localmente al momento "
                "del registro en formato YYYY-MM-DD HH:MM:SS.",
            ),
            about_item(
                "chart-pie",
                "Análisis de datos y preparación de gráficos",
                "Las estadísticas se calculan sobre el dataset completo cargado desde historial_global.csv. Se "
                "implementan agregaciones tipo SQL (COUNT, AVG, MIN, MAX, GROUP BY, ORDER BY) en Python puro. La "
                "exportación a CSV produce dos archivos: historial_guardianclima.csv (registros crudos) y "
                "estadisticas_guardianclima.csv (métricas agregadas + ranking de ciudades + distribución de "
                "condiciones), ambos listos para alimentar gráficos en pandas/matplotlib, Excel o Power BI.",
            ),
            about_item(
                "wand-sparkles",
                "Interacción con Google Gemini",
                "El SDK google-generativeai se inicializa con genai.configure(api_key=...) usando exclusivamente la "
                "clave leída de variables de entorno. Se instancia GenerativeModel('gemini-1.5-flash') y se invoca "
                "generate_content(prompt) de forma síncrona dentro de un evento background para no bloquear la UI. "
                "El prompt construido se muestra al usuario en un panel desplegable para total transparencia. Si la "
                "respuesta es vacía o falla la llamada, se muestra el error real sin inventar contenido.",
            ),
            about_item(
                "users",
                "Grupo y desarrolladores",
                "Grupo: GuardiánClima ITBA. Desarrolladores: Equipo Challenge Tecnología ITBA — estudiantes del "
                "Instituto Tecnológico de Buenos Aires que integraron los seis ejes técnicos del desafío en una "
                "única aplicación funcional, modular y con interfaz moderna.",
            ),
            about_item(
                "cloud",
                "Stack tecnológico",
                "Python 3.13 + Reflex 0.9 (frontend + backend en un solo lenguaje), httpx (HTTP asíncrono), "
                "Open-Meteo (geocoding + forecast sin API key), google-generativeai (Gemini), TailwindCSS para "
                "estilos utilitarios, módulo csv de la stdlib para persistencia y rx.download para exportación de "
                "archivos directamente al navegador del usuario.",
            ),
            class_name="grid grid-cols-1 md:grid-cols-2 gap-3",
        ),
        class_name="bg-white border border-slate-200 rounded-2xl p-5",
    )