# KrishiSahayak (Prototype)

Voice-first farmer assistant prototype for checking multi-state mandi prices and basic crop care advice in **Telugu (`te-IN`)**, **Hindi (`hi-IN`)**, **Tamil (`ta-IN`)**, and **English (`en-IN`)**.

## Prototype Mode & Data Source
- **Zero-key prototype snapshot (default):** When `DATA_GOV_API_KEY` is not set, `agri_engine.py` uses a built-in static reference snapshot (`MANDI_DATA`) so the app runs reliably without external API keys or live network dependencies.
- **Optional live Agmarknet integration:** Setting `DATA_GOV_API_KEY` enables live `data.gov.in` Agmarknet lookups with automatic fallback to the reference snapshot if no live records are returned or the API is unreachable.

## Setup & Run Locally

```bash
git clone [https://github.com/YASWANTH1976/krishisahayak-voice.git](https://github.com/YASWANTH1976/krishisahayak-voice.git)
cd krishisahayak-voice
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python test_engine.py
python app.py
