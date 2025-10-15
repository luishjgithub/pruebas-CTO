# Aplicación de Transcripción con Whisper y FastAPI

Aplicación web ligera que permite subir archivos de audio (MP3, WAV, M4A, OGG), transcribirlos utilizando la API de OpenAI Whisper y descargar el resultado en formato TXT. Todo el frontend está construido con HTML/CSS/JS vanilla y servido directamente desde FastAPI.

## Requisitos

- Python 3.9 o superior
- Una clave válida de la API de OpenAI con acceso al modelo `whisper-1`

## Instalación

1. Clona el repositorio y entra en la carpeta del proyecto.
2. (Opcional pero recomendado) Crea y activa un entorno virtual:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # En Windows usa: .venv\Scripts\activate
   ```

3. Instala las dependencias:

   ```bash
   pip install -r requirements.txt
   ```

4. Configura la variable de entorno con tu clave de OpenAI:

   ```bash
   export OPENAI_API_KEY="tu_clave"
   ```

   En Windows (PowerShell):

   ```powershell
   $env:OPENAI_API_KEY = "tu_clave"
   ```

## Ejecución

Lanza el servidor con:

```bash
python main.py
```

Por defecto la aplicación estará disponible en `http://127.0.0.1:8000`. Al acceder verás la interfaz para subir archivos, seguir el estado de la transcripción y descargar el resultado en TXT.

## Endpoints principales

- `GET /` — Devuelve la interfaz web.
- `POST /api/transcribe` — Recibe un archivo de audio y devuelve el texto transcrito junto con un identificador.
- `GET /api/transcriptions/{id}/download` — Entrega la transcripción asociada al identificador en formato TXT.

## Ajustes adicionales

- Los archivos permitidos son MP3, WAV, M4A y OGG.
- Asegúrate de que tu clave de OpenAI tenga acceso al modelo **whisper-1**.
- Para actualizar los estilos o scripts del frontend, edita los archivos dentro de la carpeta `static/`.

