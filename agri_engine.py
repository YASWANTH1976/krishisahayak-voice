import os
import re
from datetime import datetime
from typing import Dict, Any, List, Tuple
import requests

AGMARKNET_RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"

SUPPORTED_STATES = [
    "All India",
    "Andhra Pradesh",
    "Telangana",
    "Tamil Nadu",
    "Maharashtra",
    "Uttar Pradesh",
]

COMMODITY_API_MAP = {
    "cotton": "Cotton",
    "paddy": "Paddy(Dhan)(Common)",
    "tomato": "Tomato",
    "chilli": "Dry Chillies",
    "onion": "Onion",
    "wheat": "Wheat",
}

MANDI_DATA: Dict[str, Dict[str, Any]] = {
    "cotton": {
        "crop_en": "Cotton (Kapas)",
        "crop_te": "పత్తి",
        "crop_hi": "कपास",
        "crop_ta": "பருத்தி",
        "msp_note": "MSP ₹7,121/qtl",
        "local_names": ["cotton", "patti", "kapas", "paruthi", "పత్తి", "कपास", "பருத்தி"],
        "markets": [
            {"mandi": "Guntur", "state": "Andhra Pradesh", "modal_price": "₹7,250 / quintal", "trend": "Above MSP"},
            {"mandi": "Warangal", "state": "Telangana", "modal_price": "₹7,180 / quintal", "trend": "Above MSP"},
            {"mandi": "Akola", "state": "Maharashtra", "modal_price": "₹7,310 / quintal", "trend": "+₹140 today"},
            {"mandi": "Coimbatore", "state": "Tamil Nadu", "modal_price": "₹7,200 / quintal", "trend": "Stable"},
        ],
        "advice_en": "Keep cotton moisture below 10 percent before bringing it to the mandi so you get a fair rate.",
        "advice_te": "తేమ శాతం పది శాతం కంటే తక్కువ ఉండేలా ఆరబెట్టి మార్కెట్‌కు తీసుకెళ్తే మంచి ధర వస్తుంది.",
        "advice_hi": "मंडी ले जाने से पहले कपास की नमी दस प्रतिशत से कम रखें ताकि अच्छा भाव मिले।",
        "advice_ta": "சந்தைக்கு கொண்டு செல்லும் முன் பருத்தியின் ஈரப்பதம் பத்து சதவீதத்திற்கும் குறைவாக இருக்க வேண்டும்.",
    },
    "paddy": {
        "crop_en": "Paddy (Dhan / Vari)",
        "crop_te": "వరి",
        "crop_hi": "धान",
        "crop_ta": "நெல்",
        "msp_note": "MSP ₹2,300/qtl",
        "local_names": ["paddy", "rice", "vari", "dhan", "nellu", "వరి", "धान", "நெல்"],
        "markets": [
            {"mandi": "Nellore", "state": "Andhra Pradesh", "modal_price": "₹2,340 / quintal", "trend": "Above MSP"},
            {"mandi": "Thanjavur", "state": "Tamil Nadu", "modal_price": "₹2,320 / quintal", "trend": "Above MSP"},
            {"mandi": "Nizamabad", "state": "Telangana", "modal_price": "₹2,350 / quintal", "trend": "+₹50 today"},
            {"mandi": "Lucknow", "state": "Uttar Pradesh", "modal_price": "₹2,315 / quintal", "trend": "MSP Active"},
        ],
        "advice_en": "Keep 2 to 3 centimeters of standing water during panicle formation and avoid heavy late urea.",
        "advice_te": "పొట్ట దశలో రెండు నుండి మూడు సెంటీమీటర్ల నీరు ఉంచి చివరి దశలో ఎక్కువ యూరియా వేయవద్దు.",
        "advice_hi": "बालियां निकलते समय खेत में दो से तीन सेंटीमीटर पानी रखें और देर से ज्यादा यूरिया न डालें।",
        "advice_ta": "கதிர் உருவாகும் பருவத்தில் இரண்டு முதல் மூன்று சென்டிமீட்டர் நீர் நிறுத்தி தாமதமாக யூரியா தவிர்க்கவும்.",
    },
    "tomato": {
        "crop_en": "Tomato",
        "crop_te": "టమాటా",
        "crop_hi": "टमाटर",
        "crop_ta": "தக்காளி",
        "msp_note": "Market Driven",
        "local_names": ["tomato", "tamata", "tamatar", "thakkali", "టమాటా", "టమోటా", "टमाटर", "தக்காளி"],
        "markets": [
            {"mandi": "Madanapalle", "state": "Andhra Pradesh", "modal_price": "₹1,850 / quintal", "trend": "+₹200 today"},
            {"mandi": "Vellore", "state": "Tamil Nadu", "modal_price": "₹1,820 / quintal", "trend": "Stable"},
            {"mandi": "Nashik", "state": "Maharashtra", "modal_price": "₹1,910 / quintal", "trend": "High Demand"},
            {"mandi": "Agra", "state": "Uttar Pradesh", "modal_price": "₹1,760 / quintal", "trend": "+₹90 today"},
        ],
        "advice_en": "Harvest at breaker stage for distant markets and check lower leaves for early blight spots.",
        "advice_te": "దూర మార్కెట్లకు దోరగా ఉన్నప్పుడే కోసి కింది ఆకులపై మచ్చ తెగులు ఉందేమో చూడండి.",
        "advice_hi": "दूर की मंडी के लिए हल्के लाल टमाटर तोड़ें और निचली पत्तियों पर झुलसा रोग देखें।",
        "advice_ta": "தொலைதூர சந்தைக்கு செங்காய் பருவத்தில் அறுவடை செய்து கீழ் இலைகளில் நோய் உள்ளதா என பார்க்கவும்.",
    },
    "chilli": {
        "crop_en": "Red Chilli (Mirchi)",
        "crop_te": "మిరప",
        "crop_hi": "मिर्च",
        "crop_ta": "மிளகாய்",
        "msp_note": "High Value Crop",
        "local_names": ["chilli", "mirchi", "mirapa", "milagai", "మిరప", "మిర్చి", "मिर्च", "மிளகாய்"],
        "markets": [
            {"mandi": "Guntur", "state": "Andhra Pradesh", "modal_price": "₹16,400 / quintal", "trend": "+₹350 today"},
            {"mandi": "Khammam", "state": "Telangana", "modal_price": "₹15,900 / quintal", "trend": "+₹200 today"},
            {"mandi": "Ramanathapuram", "state": "Tamil Nadu", "modal_price": "₹15,500 / quintal", "trend": "Stable"},
        ],
        "advice_en": "Watch for leaf curl and thrips during dry spells and use sticky traps early.",
        "advice_te": "ఎండల సమయంలో ముడత తెగులు, తామర పురుగులను గమనించి ముందుగా జిగురు అట్టలు పెట్టండి.",
        "advice_hi": "सूखे मौसम में पत्ती मरोड़ और थ्रिप्स पर ध्यान दें और पहले चिपचिपे ट्रैप लगाएं।",
        "advice_ta": "வறண்ட காலத்தில் இலைச் சுருள் மற்றும் பூச்சிகளை கவனித்து முன்கூட்டியே ஒட்டும் பொறி வைக்கவும்.",
    },
    "onion": {
        "crop_en": "Onion (Pyaz / Ullipaya)",
        "crop_te": "ఉల్లిపాయ",
        "crop_hi": "प्याज",
        "crop_ta": "வெங்காயம்",
        "msp_note": "Market Driven",
        "local_names": ["onion", "pyaz", "pyaaz", "kanda", "ullipaya", "vengayam", "ఉల్లి", "प्याज", "வெங்காயம்"],
        "markets": [
            {"mandi": "Lasalgaon", "state": "Maharashtra", "modal_price": "₹2,450 / quintal", "trend": "+₹180 today"},
            {"mandi": "Kurnool", "state": "Andhra Pradesh", "modal_price": "₹2,280 / quintal", "trend": "Stable"},
            {"mandi": "Kanpur", "state": "Uttar Pradesh", "modal_price": "₹2,320 / quintal", "trend": "+₹110 today"},
        ],
        "advice_en": "Cure harvested onions in shade for 10 to 15 days before storage to prevent neck rot.",
        "advice_te": "నిల్వ చేసే ముందు ఉల్లిపాయలను నీడలో పది నుండి పదిహేను రోజులు ఆరబెట్టండి.",
        "advice_hi": "भंडारण से पहले प्याज को छांव में दस से पंद्रह दिन सुखाएं ताकि सड़न न हो।",
        "advice_ta": "சேமிப்பதற்கு முன் வெங்காயத்தை நிழலில் பத்து முதல் பதினைந்து நாட்கள் உலர்த்தவும்.",
    },
    "wheat": {
        "crop_en": "Wheat (Gehun)",
        "crop_te": "గోధుమ",
        "crop_hi": "गेहूं",
        "crop_ta": "கோதுமை",
        "msp_note": "MSP ₹2,275/qtl",
        "local_names": ["wheat", "gehun", "gehu", "godhuma", "gothumai", "గోధుమ", "गेहूं", "கோதுமை"],
        "markets": [
            {"mandi": "Meerut", "state": "Uttar Pradesh", "modal_price": "₹2,410 / quintal", "trend": "Above MSP"},
            {"mandi": "Pune", "state": "Maharashtra", "modal_price": "₹2,480 / quintal", "trend": "+₹65 today"},
            {"mandi": "Varanasi", "state": "Uttar Pradesh", "modal_price": "₹2,380 / quintal", "trend": "Above MSP"},
        ],
        "advice_en": "Give the first critical irrigation at crown root initiation stage, about 21 days after sowing.",
        "advice_te": "విత్తిన ఇరవై ఒక్క రోజులకు మొదటి తడి నీరు అందించడం వల్ల దిగుబడి పెరుగుతుంది.",
        "advice_hi": "बुवाई के लगभग इक्कीस दिन बाद पहली सिंचाई जरूर करें, इससे दाने अच्छे बनते हैं।",
        "advice_ta": "விதைத்த இருபத்தொரு நாட்களில் முதல் நீர்ப்பாசனம் செய்வது நல்ல மகசூல் தரும்.",
    },
}

CROP_CARE_KB: List[Dict[str, Any]] = [
    {
        "keywords": ["urea", "fertilizer", "khat", "khad", "yeruvu", "uram", "యూరియా", "ఎరువు", "यूरिया", "खाद", "யூரியா", "உரம்"],
        "title": "Balanced Urea & Nitrogen Application",
        "summary_en": "Apply urea in 2 to 3 split doses rather than all at once. For paddy, use 25 to 30 kg per acre at tillering.",
        "summary_te": "యూరియాను ఒకేసారి కాకుండా రెండు మూడు దఫాలుగా వేయండి. వరికి దుబ్బు దశలో ఎకరాకు ఇరవై ఐదు నుండి ముప్పై కిలోలు వేయండి.",
        "summary_hi": "यूरिया एक साथ न डालकर दो से तीन बार में डालें। धान में कल्ले निकलते समय प्रति एकड़ पच्चीस से तीस किलो दें।",
        "summary_ta": "யூரியாவை ஒரே நேரத்தில் இடாமல் இரண்டு முதல் மூன்று தவணைகளாக இடவும். நெல்லுக்கு ஏக்கருக்கு இருபத்தைந்து முதல் முப்பது கிலோ இடவும்.",
    },
    {
        "keywords": ["pest", "worm", "purugu", "keeda", "poochi", "leaf", "blight", "curl", "పురుగు", "తెగులు", "कीड़ा", "रोग", "பூச்சி", "நோய்"],
        "title": "Early Pest & Leaf Spot Management",
        "summary_en": "Check under leaves in the morning. Start with neem oil at 3 ml per liter of water for mild pests.",
        "summary_te": "ఉదయాన్నే ఆకుల కింద చూడండి. రసం పీల్చే పురుగులకు లీటరు నీటికి మూడు మిల్లీలీటర్ల వేప నూనె వాడండి.",
        "summary_hi": "सुबह पत्तियों के नीचे देखें। शुरुआती कीटों के लिए एक लीटर पानी में तीन मिलीलीटर नीम तेल मिलाएं।",
        "summary_ta": "காலையில் இலைகளுக்கு அடியில் பார்க்கவும். ஆரம்ப பூச்சிகளுக்கு ஒரு லிட்டர் நீரில் மூன்று மில்லி வேப்ப எண்ணெய் பயன்படுத்தவும்.",
    },
    {
        "keywords": ["water", "rain", "irrigation", "neeru", "paani", "thanni", "నీరు", "వర్షం", "पानी", "सिंचाई", "நீர்", "மழை"],
        "title": "Field Moisture & Drainage Advisory",
        "summary_en": "Keep drainage channels clear before rain so water does not stagnate around crop roots.",
        "summary_te": "వర్షానికి ముందు పంట మొదళ్లలో నీరు నిలవకుండా కాలువలు శుభ్రంగా ఉంచండి.",
        "summary_hi": "बारिश से पहले फसलों की जड़ों के पास पानी न रुके, इसलिए नालियां साफ रखें।",
        "summary_ta": "மழைக்கு முன் பயிர் வேர்களில் நீர் தேங்காமல் வடிகால் வாய்க்கால்களை சுத்தமாக வைக்கவும்.",
    },
]

PRICE_KEYWORDS = [
    "price", "rate", "mandi", "market", "cost", "bhav", "dhara", "vilai", "entha", "kitna", "enna",
    "ధర", "మార్కెట్", "మండి", "भाव", "मंडी", "रेट", "விலை", "சந்தை"
]
CARE_KEYWORDS = [
    "care", "fertilizer", "urea", "pest", "disease", "spray", "crop", "sowing",
    "ఎరువు", "పురుగు", "తెగులు", "పంట", "खाद", "कीड़ा", "फसल", "உரம்", "பூச்சி", "பயிர்"
]


def check_optional_ai_key() -> Dict[str, str]:
    data_key = os.getenv("DATA_GOV_API_KEY", "").strip()
    if data_key:
        return {"configured": "true", "message": "Prototype mode with live Agmarknet (data.gov.in) API connected."}
    return {
        "configured": "false",
        "message": "Prototype mode (DATA_GOV_API_KEY not set) — using built-in reference snapshot data.",
    }


def fetch_live_mandi_prices(crop_key: str, state: str = "All India") -> Tuple[List[Dict[str, str]], str, str]:
    api_key = os.getenv("DATA_GOV_API_KEY", "").strip()
    now_str = datetime.now().strftime("%d %b %Y, %I:%M %p")
    all_cached = MANDI_DATA[crop_key]["markets"]

    if state and state != "All India":
        filtered_cached = [m for m in all_cached if m["state"].lower() == state.lower()]
        fallback_markets = filtered_cached if filtered_cached else all_cached
    else:
        fallback_markets = all_cached

    formatted_fallback = [
        {"mandi": f"{m['mandi']}, {m['state']}", "modal_price": m["modal_price"], "trend": m["trend"]}
        for m in fallback_markets
    ]

    if not api_key:
        return formatted_fallback, "Prototype Reference Snapshot (no API key required)", now_str

    commodity_name = COMMODITY_API_MAP.get(crop_key, "Cotton")
    url = f"https://api.data.gov.in/resource/{AGMARKNET_RESOURCE_ID}"
    params: Dict[str, Any] = {
        "api-key": api_key,
        "format": "json",
        "limit": 4,
        "filters[commodity]": commodity_name,
    }
    if state and state != "All India":
        params["filters[state]"] = state

    try:
        resp = requests.get(url, params=params, timeout=4)
        resp.raise_for_status()
        records = resp.json().get("records", [])
        if not records:
            return formatted_fallback, f"Prototype Reference Snapshot (No live {state} records today)", now_str

        live_markets = []
        for rec in records:
            market_name = f"{rec.get('market', 'Local Mandi')}, {rec.get('state', state)}".strip(", ")
            modal_val = rec.get("modal_price", "0")
            arrival = rec.get("arrival_date", "Today")
            live_markets.append({
                "mandi": market_name,
                "modal_price": f"₹{modal_val} / quintal",
                "trend": f"Live · {arrival}",
            })
        return live_markets, "Live Agmarknet (data.gov.in)", now_str
    except Exception:
        return formatted_fallback, "Prototype Reference Snapshot (Live API unreachable — fallback active)", now_str


def extract_numeric_price(price_str: str) -> str:
    digits = re.sub(r"[^\d]", "", price_str)
    return digits if digits else "0"


def localize_text(lang: str, en: str, te: str, hi: str, ta: str) -> str:
    if lang == "te-IN":
        return te
    if lang == "hi-IN":
        return hi
    if lang == "ta-IN":
        return ta
    return en


def detect_noise_or_unclear(text: str, lang: str) -> Tuple[bool, str]:
    cleaned = text.strip()
    if not cleaned or len(cleaned) < 2:
        return True, localize_text(
            lang,
            "I could not catch any clear words. Please tap and speak closer to the microphone.",
            "సరిగ్గా వినిపించలేదు. దయచేసి మైక్ నొక్కి స్పష్టంగా మళ్ళీ అడగండి.",
            "आपकी आवाज़ साफ नहीं आई। कृपया माइक दबाकर फिर से बोलें।",
            "உங்கள் குரல் தெளிவாகக் கேட்கவில்லை. தயவுசெய்து மைக்கை அழுத்தி மீண்டும் பேசுங்கள்.",
        )
    if re.fullmatch(r"[\W_0-9]+", cleaned) or re.search(r"(.)\1{4,}", cleaned):
        return True, localize_text(
            lang,
            "Background noise made that unclear. Please tap and repeat your question.",
            "పొలంలో శబ్దం వల్ల సరిగ్గా వినిపించలేదు. దయచేసి మళ్ళీ అడగండి.",
            "शोर के कारण आवाज़ साफ नहीं आई। कृपया फिर से पूछें।",
            "சத்தத்தால் சரியாகக் கேட்கவில்லை. தயவுசெய்து மீண்டும் கேளுங்கள்.",
        )
    noise_markers = ["[noise]", "[inaudible]", "static", "buzz", "unintelligible", "tractor wind"]
    if any(marker in cleaned.lower() for marker in noise_markers):
        return True, localize_text(
            lang,
            "Background noise masked your voice. Please tap and speak clearly again.",
            "పొలంలో శబ్దం వల్ల సరిగ్గా వినిపించలేదు. దయచేసి మైక్ నొక్కి మళ్ళీ అడగండి.",
            "खेत के शोर के कारण आवाज़ साफ नहीं आई। कृपया माइक दबाकर फिर से पूछें।",
            "வயல் சத்தத்தால் சரியாகக் கேட்கவில்லை. தயவுசெய்து மைக்கை அழுத்தி மீண்டும் கேளுங்கள்.",
        )
    return False, ""


def process_voice_query(
    transcript: str,
    lang: str = "te-IN",
    state: str = "All India",
    simulated_noise: bool = False,
) -> Dict[str, Any]:
    key_status = check_optional_ai_key()
    display_heard = transcript.strip() if transcript and transcript.strip() else "No clear speech captured (mic or noise)"

    if simulated_noise:
        fallback_msg = localize_text(
            lang,
            "I could not catch your voice clearly because of background noise. Please tap and speak again.",
            "పొలంలో శబ్దం వల్ల సరిగ్గా వినిపించలేదు. దయచేసి మైక్ నొక్కి మళ్ళీ అడగండి.",
            "खेत के शोर के कारण आवाज़ साफ नहीं आई। कृपया माइक दबाकर फिर से पूछें।",
            "வயல் சத்தத்தால் சரியாகக் கேட்கவில்லை. தயவுசெய்து மைக்கை அழுத்தி மீண்டும் கேளுங்கள்.",
        )
        return {
            "status": "retry_noise",
            "recognized_text": display_heard,
            "intent": "noise_recovery",
            "spoken_reply": fallback_msg,
            "reply_lang": lang,
            "mandi_card": None,
            "care_card": None,
            "ai_key_status": key_status,
        }

    is_unclear, noise_reason = detect_noise_or_unclear(transcript, lang)
    if is_unclear:
        return {
            "status": "retry_noise",
            "recognized_text": display_heard,
            "intent": "unclear_input",
            "spoken_reply": noise_reason,
            "reply_lang": lang,
            "mandi_card": None,
            "care_card": None,
            "ai_key_status": key_status,
        }

    lower_q = transcript.lower()

    detected_state = state
    for s in SUPPORTED_STATES:
        if s != "All India" and s.lower() in lower_q:
            detected_state = s
            break

    matched_crop_key = None
    for crop_key, crop_info in MANDI_DATA.items():
        if any(alias.lower() in lower_q for alias in crop_info["local_names"]):
            matched_crop_key = crop_key
            break

    matched_care = None
    for item in CROP_CARE_KB:
        if any(kw.lower() in lower_q for kw in item["keywords"]):
            matched_care = item
            break

    has_price_intent = any(pk.lower() in lower_q for pk in PRICE_KEYWORDS)
    has_care_intent = any(ck.lower() in lower_q for ck in CARE_KEYWORDS) or matched_care is not None

    if not matched_crop_key and not has_price_intent and not has_care_intent:
        guide_msg = localize_text(
            lang,
            "I help with mandi prices and crop care across India. Try asking about cotton, paddy, onion, wheat, or urea fertilizer.",
            "నేను మండి ధరలు మరియు పంట సంరక్షణ సలహాలతో సహాయం చేయగలను. పత్తి, వరి, ఉల్లి లేదా యూరియా గురించి అడగండి.",
            "मैं मंडी भाव और फसल देखभाल में मदद करता हूँ। कपास, धान, प्याज, गेहूं या यूरिया के बारे में पूछें।",
            "நான் சந்தை விலைகள் மற்றும் பயிர் பராமரிப்புக்கு உதவுகிறேன். பருத்தி, நெல், வெங்காயம் அல்லது யூரியா பற்றி கேளுங்கள்.",
        )
        return {
            "status": "out_of_scope",
            "recognized_text": display_heard,
            "intent": "out_of_scope_redirect",
            "spoken_reply": guide_msg,
            "reply_lang": lang,
            "mandi_card": None,
            "care_card": None,
            "ai_key_status": key_status,
        }

    active_crop_key = matched_crop_key or "paddy"
    crop_record = MANDI_DATA[active_crop_key]
    live_markets, data_source, updated_at = fetch_live_mandi_prices(active_crop_key, detected_state)
    top_market = live_markets[0]
    price_num = extract_numeric_price(top_market["modal_price"])
    mandi_city = top_market["mandi"].split(",")[0].strip()

    mandi_card = {
        "crop": crop_record["crop_en"],
        "msp_note": crop_record["msp_note"],
        "state": detected_state,
        "markets": live_markets,
        "source": data_source,
        "updated_at": updated_at,
    }

    if matched_care:
        care_title = matched_care["title"]
        care_summary = localize_text(
            lang,
            matched_care["summary_en"],
            matched_care["summary_te"],
            matched_care["summary_hi"],
            matched_care["summary_ta"],
        )
    else:
        care_title = f"{crop_record['crop_en']} Field Tip"
        care_summary = localize_text(
            lang,
            crop_record["advice_en"],
            crop_record["advice_te"],
            crop_record["advice_hi"],
            crop_record["advice_ta"],
        )

    care_card = {
        "title": care_title,
        "summary": care_summary,
    }

    if has_care_intent and not has_price_intent and not matched_crop_key:
        spoken_reply = care_summary
        intent_label = "crop_care"
    else:
        spoken_reply = localize_text(
            lang,
            f"In {mandi_city}, {crop_record['crop_en']} is {price_num} rupees per quintal. {care_summary}",
            f"{mandi_city} మార్కెట్‌లో {crop_record['crop_te']} ధర క్వింటాలుకు {price_num} రూపాయలు ఉంది. {care_summary}",
            f"{mandi_city} मंडी में {crop_record['crop_hi']} का भाव {price_num} रुपये प्रति क्विंटल है। {care_summary}",
            f"{mandi_city} சந்தையில் {crop_record['crop_ta']} விலை குவிண்டாலுக்கு {price_num} ரூபாய் ஆகும். {care_summary}",
        )
        intent_label = "mandi_price" if not has_care_intent else "combined_advisory"

    return {
        "status": "success",
        "recognized_text": display_heard,
        "intent": intent_label,
        "spoken_reply": spoken_reply,
        "reply_lang": lang,
        "mandi_card": mandi_card,
        "care_card": care_card,
        "ai_key_status": key_status,
    }