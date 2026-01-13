GD Analyzer (FastAPI + React + Gemini)
======================================
 This is the project Group Discussion analyzer. Upload audio, transcribe (Vosk offline by default), analyze with Gemini, and download PDF reports.

Backend (FastAPI)
-----------------

1) Set environment variables

Copy `backend/.env.example` to `backend/.env` and fill values:

- `GEMINI_API_KEY`: Google AI Studio API key (optional, otherwise stubbed analysis is used)
- Vosk (offline) is default for transcription. Optional vars:
  - `VOSK_MODEL_NAME` (default: `vosk-model-small-en-us-0.15`)
  - `VOSK_MODEL_URL` (override download URL if needed)

2) Install and run

```
cd backend
python -m venv .venv && .venv/Scripts/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

The API runs at `http://localhost:8000`.

Endpoints:
- `POST /upload_audio` (multipart files)
- `POST /process` (JSON: { files: [paths from upload], topic })
- `GET /report/{filename}` (download PDF)

Frontend (React + Vite + Tailwind)
----------------------------------

```
cd frontend
npm install
npm run dev
```

Frontend dev server: `http://localhost:5173`.

Configuration
-------------

- Frontend uses `VITE_BACKEND_URL` (optional). Defaults to `http://localhost:8000`.
- Backend CORS allows `http://localhost:5173`.

Notes
-----

- Diarization is lightweight: WebRTC VAD estimates multiple speakers on single-file input. For production diarization, integrate a proper diarizer.
- Transcription uses Vosk (offline, CPU-only). Ensure audio is mono 16-bit PCM WAV 16kHz for best results.
- Gemini calls use the `generateContent` REST API. If `GEMINI_API_KEY` is empty, backend returns stubbed scores for local testing.

Run Commands
------------

Backend:
```
cd backend && pip install -r requirements.txt && uvicorn app:app --reload
```

Frontend:
```
cd frontend && npm install && npm run dev
```

