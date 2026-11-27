import io
import os
from flask import Flask, render_template, request, jsonify, send_file
from gtts import gTTS
from agri_engine import process_voice_query, MANDI_DATA, SUPPORTED_STATES, check_optional_ai_key

app = Flask(__name__)

TTS_LANG_MAP = {
    "te-IN": "te",
    "hi-IN": "hi",
    "ta-IN": "ta",
    "en-IN": "en",
}


@app.route("/", methods=["GET"])
def index():
    key_status = check_optional_ai_key()
    default_markets = [
        {
            "crop": info["crop_en"],
            "mandi": f"{info['markets'][0]['mandi']}, {info['markets'][0]['state']}",
            "price": info["markets"][0]["modal_price"],
            "trend": info["markets"][0]["trend"],
        }
        for info in MANDI_DATA.values()
    ]
    return render_template(
        "index.html",
        key_status=key_status,
        default_markets=default_markets,
        states=SUPPORTED_STATES,
    )


@app.route("/api/voice-query", methods=["POST"])
def voice_query():
    payload = request.get_json(silent=True) or {}
    transcript = str(payload.get("transcript", "")).strip()
    lang = str(payload.get("lang", "te-IN")).strip() or "te-IN"
    state = str(payload.get("state", "All India")).strip() or "All India"
    simulated_noise = bool(payload.get("simulated_noise", False))

    result = process_voice_query(
        transcript=transcript,
        lang=lang,
        state=state,
        simulated_noise=simulated_noise,
    )
    return jsonify(result), 200


@app.route("/api/tts", methods=["POST"])
def text_to_speech():
    payload = request.get_json(silent=True) or {}
    text = str(payload.get("text", "")).strip()
    lang = str(payload.get("lang", "te-IN")).strip() or "te-IN"

    if not text:
        return jsonify({"error": "No text provided"}), 400

    tts_lang = TTS_LANG_MAP.get(lang, "en")
    try:
        mp3_fp = io.BytesIO()
        tts = gTTS(text=text, lang=tts_lang, slow=False)
        tts.write_to_fp(mp3_fp)
        mp3_fp.seek(0)
        return send_file(mp3_fp, mimetype="audio/mpeg")
    except Exception as exc:
        return jsonify({"error": str(exc)}), 503


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "KrishiSahayak"}), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
