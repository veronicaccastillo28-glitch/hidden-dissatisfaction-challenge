# The Hidden Dissatisfaction Challenge

Presentación interactiva de nuestro proyecto *Identifying Hidden Customer Dissatisfaction through
Sentiment Analysis and Customer Segmentation* (Omnichannel Retail, Grupo 01).

- **Público:** escanea el QR y vota desde el móvil. No tiene que instalar nada.
- **Presentador:** abre la misma web con una clave secreta en el portátil que se proyecta y controla las rondas.

La app **no vuelve a ejecutar el análisis**. Las tres reseñas y sus puntuaciones de RoBERTa (`data/reviews.json`)
se copiaron de los resultados guardados en `PROYECTO_JP.ipynb`, y las cifras de la investigación vienen del report.

Todo lo que se ve en la app está en inglés. Solo este README está en español.

---

## Qué hay en la carpeta

| Archivo | Para qué sirve |
|---|---|
| `app.py` | La app de Streamlit (pantallas del presentador y del móvil) |
| `game_state.py` | Guarda los votos y la pantalla actual en la memoria del servidor |
| `data/reviews.json` | Las 3 reseñas reales con su etiqueta y puntuación de RoBERTa |
| `.streamlit/config.toml` | Colores (azul marino y coral) |
| `requirements.txt` | Librerías de Python que Render instala |
| `render.yaml` | Configuración para Render |
| `tests/test_app.py` | Pruebas automáticas (votos, revelar respuesta, navegación, QR) |

---

## Paso 1: subir la carpeta a GitHub

Render publica la app a partir de un repositorio de GitHub, así que primero hay que subirla allí.

1. Crea una cuenta en <https://github.com> si no tienes.
2. Arriba a la derecha pulsa **+ → New repository**.
   - Nombre: por ejemplo `hidden-dissatisfaction-challenge`.
   - Puede ser **Public** o **Private** (Render funciona con los dos).
   - Pulsa **Create repository**.
3. En la página del repositorio vacío pulsa **uploading an existing file**.
4. Abre la carpeta `presentation_app` en tu ordenador, **selecciona todo su contenido** y arrástralo a la web.
   - Importante: tiene que quedar `app.py`, `render.yaml`, `requirements.txt`, etc. **directamente en la raíz**
     del repositorio, no dentro de otra carpeta.
   - La carpeta `.streamlit` empieza por punto y Windows a veces la oculta. Si no se sube, crea el archivo a mano
     en GitHub: **Add file → Create new file**, escribe el nombre `.streamlit/config.toml` y pega su contenido.
     Sin ese archivo la app funciona igual, pero con los colores por defecto.
5. Pulsa **Commit changes**.

## Paso 2: publicar en Render

1. Crea una cuenta en <https://render.com>. Lo más fácil es entrar con **Sign in with GitHub**.
2. En el panel (<https://dashboard.render.com>) pulsa **New → Blueprint**.
3. Conecta tu cuenta de GitHub si te lo pide y elige el repositorio del paso 1.
4. Render lee el archivo `render.yaml` y te pide un valor para **`PRESENTER_KEY`**.
   Escribe una palabra que solo sepa el grupo, por ejemplo `jp-grupo01`. Es la clave para abrir la vista del presentador.
5. Pulsa **Apply / Deploy** y espera unos minutos hasta que el servicio salga como **Live**.
6. Arriba verás la dirección pública, parecida a `https://hidden-dissatisfaction-challenge.onrender.com`.

Si prefieres no usar Blueprint: **New → Web Service**, elige el repositorio y rellena:
- Runtime: **Python**
- Build Command: `pip install -r requirements.txt`
- Start Command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
- Instance type: **Free**
- En *Environment Variables* añade `PRESENTER_KEY` con tu clave y `PYTHON_VERSION` = `3.12.7`.

El QR usa la dirección pública automáticamente (Render la da en la variable `RENDER_EXTERNAL_URL`).
No hay que configurar nada más. La app nunca genera un QR con `localhost`.

## Paso 3: comprobar que funciona

1. Abre en el portátil: `https://TU-APP.onrender.com/?presenter=TU_CLAVE`
2. Escanea el QR con tu móvil: debe salir "You're in!" y en el portátil el contador de *players joined* sube a 1.
3. Pulsa **Next ▶**, vota en el móvil y pulsa **Reveal answer** en el portátil.
4. Vuelve con **◀ Back** al inicio y pulsa **🔄 Start fresh for a new group** para borrar tu voto de prueba.

---

## Cada vez que hagáis la presentación (varios grupos)

Los votos **no se guardan en una base de datos**. Están en la memoria del servidor de Render y los ve todo el mundo
conectado. Para que cada grupo empiece de cero:

1. **5 minutos antes**, abre la web una vez. El plan gratuito de Render "se duerme" tras 15 minutos sin visitas
   y tarda alrededor de un minuto en despertar.
2. Abre la vista del presentador: `https://TU-APP.onrender.com/?presenter=TU_CLAVE`
3. En la pantalla de bienvenida pulsa **🔄 Start fresh for a new group (clear all votes)**.
   Esto borra **todos los votos, el contador de jugadores y las respuestas reveladas**, y vuelve a la pantalla del QR.
   (También está en **Presenter tools → Reset game**, en cualquier pantalla.)
4. El público escanea el QR. Verás cuántos se han unido.
5. Avanza con **Next ▶**, revela con **Reveal answer**, retrocede con **◀ Back**.
   Los móviles siguen al presentador solos (se actualizan cada 2 segundos).
6. Al terminar con un grupo, vuelve al inicio con **◀ Back** y pulsa otra vez **Start fresh** antes del siguiente grupo.

En **Presenter tools** se ve el número de presentación (*Presentation #2*, *#3*…), así sabes que el borrado se hizo.

Orden de pantallas: Bienvenida + QR → Ronda 1 → Ronda 2 → Ronda 3 → Resultado de la sala contra RoBERTa →
Cifras de la investigación → Segmento clave → Recomendaciones → Frase final.

## Cómo actualizar la app cuando cambie algún archivo

Render vuelve a publicar la app sola cada vez que guardáis un cambio en GitHub (*auto-deploy*).

1. Entra en tu repositorio de GitHub.
2. Para **cambiar un archivo que ya existe** (por ejemplo `app.py`): ábrelo, pulsa el lápiz ✏️ (*Edit*),
   borra todo, pega el contenido nuevo y pulsa **Commit changes**.
   O bien: **Add file → Upload files**, arrastra los archivos nuevos con el mismo nombre y pulsa **Commit changes**
   (GitHub sustituye los antiguos).
3. Para **añadir una carpeta nueva** (por ejemplo `assets`): **Add file → Upload files** y arrastra la carpeta entera.
4. En <https://dashboard.render.com>, abre el servicio y mira **Events**: aparece un deploy nuevo.
   Espera a que salga **Live** (2-5 minutos). Si no empieza solo, pulsa **Manual Deploy → Deploy latest commit**.
5. Abre la web, recarga la página y comprueba los cambios.

## Cosas a tener en cuenta

- Si Render reinicia el servicio (por ejemplo, si subís cambios a GitHub), los votos también se borran.
  **No subáis cambios durante una presentación.**
- Mantened el servicio en **1 sola instancia** (es lo que viene por defecto en el plan gratuito).
  Con varias, cada una tendría sus propios votos.
- Cada móvil tiene un voto por ronda y puede cambiarlo hasta que pulséis *Reveal answer*.
  Si alguien recarga la página cuenta como jugador nuevo. Para una clase no es un problema.
- Quien no tenga la clave del presentador solo ve la vista del móvil.

## Probarla en tu ordenador (opcional)

```
pip install -r requirements.txt
streamlit run app.py
```
Vista del presentador: <http://localhost:8501/?presenter=group01> (es la clave por defecto si no defines `PRESENTER_KEY`).
Los móviles no pueden entrar a `localhost`, por eso el QR solo aparece cuando está en Render.

Pruebas automáticas (necesitan `opencv-python` para comprobar el QR): `python tests/test_app.py`
