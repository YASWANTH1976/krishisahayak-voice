from app import app
from agri_engine import process_voice_query


def run_tests():
    # 1. Multi-state & code-switched mandi price queries
    res_ap = process_voice_query("Guntur lo cotton mandi price entha?", lang="te-IN", state="Andhra Pradesh")
    assert res_ap["status"] == "success", "AP cotton query failed"
    assert res_ap["mandi_card"]["crop"] == "Cotton (Kapas)"
    assert res_ap["mandi_card"]["state"] == "Andhra Pradesh"

    res_mh = process_voice_query("Maharashtra onion mandi bhav kya hai?", lang="hi-IN", state="Maharashtra")
    assert res_mh["status"] == "success", "MH onion query failed"
    assert res_mh["mandi_card"]["crop"] == "Onion (Pyaz / Ullipaya)"

    res_up = process_voice_query("Uttar Pradesh wheat rate aur urea advice", lang="hi-IN", state="Uttar Pradesh")
    assert res_up["status"] == "success", "UP wheat + urea query failed"
    assert res_up["care_card"]["title"] == "Balanced Urea & Nitrogen Application"

    res_tn = process_voice_query("Thakkali leaf pest control enna pannalam?", lang="ta-IN", state="Tamil Nadu")
    assert res_tn["status"] == "success", "TN tomato pest query failed"
    assert res_tn["mandi_card"]["crop"] == "Tomato"

    # 2. Native script checks (Telugu, Hindi, Tamil)
    res_te_native = process_voice_query("పత్తి ధర ఎంత", lang="te-IN", state="Andhra Pradesh")
    assert res_te_native["status"] == "success", "Telugu native script failed"

    res_hi_native = process_voice_query("धान के लिए यूरिया खाद", lang="hi-IN", state="Uttar Pradesh")
    assert res_hi_native["status"] == "success", "Hindi native script failed"

    res_ta_native = process_voice_query("தக்காளி விலை என்ன", lang="ta-IN", state="Tamil Nadu")
    assert res_ta_native["status"] == "success", "Tamil native script failed"

    # 3. Noise recovery & empty input
    res_noise = process_voice_query("[noise] tractor wind", lang="te-IN", simulated_noise=True)
    assert res_noise["status"] == "retry_noise", "Noise recovery failed"
    assert res_noise["recognized_text"] != "", "Heard text should never be blank"

    res_empty = process_voice_query("", lang="en-IN", simulated_noise=False)
    assert res_empty["status"] == "retry_noise", "Empty input recovery failed"

    # 4. Out-of-scope redirect
    res_off = process_voice_query("Cricket score kya hai?", lang="hi-IN")
    assert res_off["status"] == "out_of_scope", "Off-topic redirect failed"

    # 5. Flask API & health endpoint checks
    client = app.test_client()
    health = client.get("/health")
    assert health.status_code == 200, "Health endpoint failed"

    api_res = client.post("/api/voice-query", json={"transcript": "Mirchi rate in Guntur", "lang": "en-IN", "state": "Andhra Pradesh"})
    assert api_res.status_code == 200, "API voice-query endpoint failed"
    assert api_res.get_json()["mandi_card"]["crop"] == "Red Chilli (Mirchi)"

    print("ALL 12 TESTS PASSED: Multi-state, native scripts, noise recovery, off-topic, and Flask API are working.")


if __name__ == "__main__":
    run_tests()