# AI 3D Model Builder + Voice Studio

Two tools in one app:

- **AI 3D Model Builder** (`/`) — generate editable 3D models from natural language, rendered live with Three.js, exportable as STL/3MF/STEP/GLB.
- **AI Voice Studio** (`/voice`) — text-to-speech, voice cloning, and speech-to-speech (voice conversion) powered by ElevenLabs.

## How it works

1. Describe a 3D model in plain English ("a flanged cylinder 60 mm tall with a 5 mm wall")
2. Claude generates [CadQuery](https://cadquery.readthedocs.io/) Python code for the model
3. The model renders live in the browser (Three.js viewer)
4. Refine it conversationally ("add a 2 mm fillet to the top edges")
5. Download as **STL** or **3MF**

CadQuery is an open-source parametric CAD library built on OpenCASCADE — no AutoCAD license needed. The exported DXF/STEP/STL files open in AutoCAD, Fusion 360, or any slicer.

## Setup

```bash
# 1. Clone and install dependencies
pip install -r requirements.txt

# 2. Set your API keys
cp .env.example .env
# ANTHROPIC_API_KEY  — required for the 3D builder
# ELEVENLABS_API_KEY — required for the Voice Studio (optional if you only use 3D)

# 3. Start the server
ANTHROPIC_API_KEY=sk-ant-... ELEVENLABS_API_KEY=sk_... python app.py
```

Then open http://localhost:5000 in your browser.
- 3D Model Builder → http://localhost:5000/
- Voice Studio → http://localhost:5000/voice

## Deploy to Railway

```bash
npm install -g @railway/cli   # if you don't have it
railway login
railway init                  # or: railway link, if the project already exists
railway variables --set ANTHROPIC_API_KEY=sk-ant-...
railway variables --set ELEVENLABS_API_KEY=sk_...
railway up
```

Railway auto-detects `railway.toml` and builds from the `Dockerfile`. It
injects its own `PORT` env var at runtime, which `app.py` already reads
(`os.environ.get("PORT", 5000)`), and serves the app over HTTPS by default —
required for installing it as a PWA on your phone. Once deployed, open the
generated `*.up.railway.app` URL on your phone and use "Add to Home Screen".

## Deploy with Docker (any host)

```bash
docker build -t ai3d-builder .
docker run -p 5000:5000 \
  -e ANTHROPIC_API_KEY=sk-ant-... \
  -e ELEVENLABS_API_KEY=sk_... \
  ai3d-builder
```

This runs the app behind gunicorn. Deploy the image to any Docker-capable
host (Render, Fly.io, a VPS, etc.) and set `ANTHROPIC_API_KEY` as a runtime
environment variable/secret on that platform.

## Example prompts

- `A 50×30×20 mm rectangular box with a 10 mm through-hole and 2 mm edge fillets`
- `A flanged pipe fitting: 80 mm tall, 30 mm OD, 4 mm wall, 60 mm circular flange`
- `A mounting bracket: L-shaped, 40×40 mm arms, 5 mm thick, four M4 counterbored holes`
- `A hexagonal nut M10, standard dimensions`

Follow-up refinements work too: *"Make the hole bigger"*, *"Add a chamfer to the bottom"*.

## Tech stack

| Layer | Library |
|-------|---------|
| 3D AI | [Anthropic Claude](https://anthropic.com) (claude-opus-4-8) |
| Voice AI | [ElevenLabs](https://elevenlabs.io) (TTS, IVC, STS) |
| CAD engine | [CadQuery 2.x](https://cadquery.readthedocs.io/) / OpenCASCADE |
| 3MF conversion | [trimesh](https://trimesh.org/) |
| Web server | Flask |
| 3D preview | Three.js (STL Loader) |

## Voice Studio routes

| Method | Path | Description |
|--------|------|-------------|
| GET | `/voice` | Voice Studio UI |
| GET | `/voice/voices` | List all available voices |
| POST | `/voice/tts` | Text → speech (JSON: `{text, voice_id}`) |
| POST | `/voice/clone` | Upload sample → clone voice (multipart: `{name, audio}`) |
| POST | `/voice/speech-to-speech` | Convert speech to another voice (multipart: `{voice_id, audio}`) |
| GET | `/voice/audio/<id>.mp3` | Stream generated audio |
| GET | `/voice/download/<id>` | Download generated audio |
| DELETE | `/voice/voices/<id>` | Delete a cloned voice |

## Running tests

```bash
pip install pytest
pytest test_app.py -v
```

## Security notes

- The 3D builder executes AI-generated Python code in a restricted sandbox (limited builtins, CadQuery only).
- The Voice Studio validates uploaded audio type and size before forwarding to ElevenLabs; API keys never reach the browser.
- Both tools are intended for personal/local use. Do not expose to the public internet without additional hardening.
