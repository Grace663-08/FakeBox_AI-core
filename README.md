# FakeBox Core

Private, local AI-media provenance checker. No sign-in, email, password, database, or cloud API is used. A visitor selects an image, video, or audio file and receives one of three results:

- **Likely AI-generated**
- **Likely human-created**
- **Uncertain**

## How detection works

The app is a lightweight FastAPI interface around [ForensiX](https://github.com/anas-rz/ForensiX), an open-source local media-forensics toolkit.

| Upload type | Default open-source detector | Scope |
| --- | --- | --- |
| Image | `commfor` (MIT) | Fully synthetic-image signals |
| Video | `dfdc-selim` | Manipulated-face / deepfake video signals |
| Audio | `nes2net-x-itw` (Apache-2.0) | Synthetic or spoofed speech signals |

The system reports **uncertain** if a compatible model is not installed, the file has insufficient analyzable content, or its score falls in the uncertainty band. It never treats a score as proof.

## Setup (Windows)

The project includes a local Python environment. From `backend`:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8002
```

If the dependencies were installed before this README update, rerun the same command with `--force-reinstall` before starting the app.

Then open `http://localhost:8002`.

To enable actual image, video, and audio checks, install the large open-source model runtime in the same terminal before starting the server:

```powershell
.\.venv\Scripts\python.exe -m pip install -r model-requirements.txt
```

The first analysis also downloads the selected model weights to the local model cache; this can take time and disk space. CPU works but is slow, especially for video. Set `FAKEBOX_DEVICE=cuda` before starting the server if an NVIDIA GPU is configured.

Git is not required: the requirements file downloads a pinned source archive directly.

## Privacy

Uploads are written to a temporary file only while a detector runs, then deleted. FakeBox stores no results and makes no external inference call. Model weights may be downloaded once from their public open-source distribution when the detector is first used.

## Important limits

Detection is probabilistic and model-specific. An image detector is not proof of authorship. Video detection is strongest for face-manipulation/deepfake scenarios, and audio detection is strongest for speech/voice synthesis rather than music or ambient sound. Use the result as a lead, not legal proof.

