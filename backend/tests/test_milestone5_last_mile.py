"""Automated tests for Milestone 5: Last-Mile Directions & Doorstep Assistance."""
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

BASE_JOURNEY_ARILOVA = {
    "origin": {"id": "rajahmundry", "name_en": "Rajahmundry", "name_te": "రాజమండ్రి", "code": "RJY"},
    "destination": {
        "id": "apollo_hospital_vizag",
        "name_en": "Apollo Hospital, Visakhapatnam",
        "name_te": "అపోలో హాస్పిటల్, విశాఖపట్నం",
        "nearest_station": "VSKP",
        "branch_id": "apollo_arilova",
        "branch_name_en": "Apollo Health City, Arilova",
        "branch_name_te": "అపోలో హెల్త్ సిటీ, అరిలోవ",
    },
    "selected_branch": "apollo_arilova",
    "selected_train": {
        "id": "demo_train_a",
        "train_number": "DEMO-01",
        "name_en": "Demo Express A (Fictional)",
        "name_te": "డెమో ఎక్స్‌ప్రెస్ ఎ (కల్పితం)",
        "origin_code": "RJY",
        "destination_code": "VSKP",
        "departure_time": "08:15 (Simulated)",
        "arrival_time": "12:30 (Simulated)",
        "duration": "4h 15m (Simulated)",
        "data_status": "demo",
    },
}

BASE_JOURNEY_RAM_NAGAR = {
    "origin": {"id": "rajahmundry", "name_en": "Rajahmundry", "name_te": "రాజమండ్రి", "code": "RJY"},
    "destination": {
        "id": "apollo_hospital_vizag",
        "name_en": "Apollo Hospital, Visakhapatnam",
        "name_te": "అపోలో హాస్పిటల్, విశాఖపట్నం",
        "nearest_station": "VSKP",
        "branch_id": "apollo_ram_nagar",
        "branch_name_en": "Apollo Hospitals, Ram Nagar",
        "branch_name_te": "అపోలో హాస్పిటల్స్, రామ్ నగర్",
    },
    "selected_branch": "apollo_ram_nagar",
    "selected_train": {
        "id": "demo_train_a",
        "train_number": "DEMO-01",
        "name_en": "Demo Express A (Fictional)",
        "name_te": "డెమో ఎక్స్‌ప్రెస్ ఎ (కల్పితం)",
        "origin_code": "RJY",
        "destination_code": "VSKP",
        "departure_time": "08:15 (Simulated)",
        "arrival_time": "12:30 (Simulated)",
        "duration": "4h 15m (Simulated)",
        "data_status": "demo",
    },
}


def test_train_selection_advances_to_guide():
    """1. Train selection advances to guide with last-mile options."""
    train_payload = {
        "text": "demo_train_a",
        "action": "select_train",
        "stage": "train",
        "language": "en",
        "journey": {
            "origin": {"id": "rajahmundry", "name_en": "Rajahmundry", "code": "RJY"},
            "destination": {
                "id": "apollo_hospital_vizag",
                "branch_id": "apollo_arilova",
                "branch_name_en": "Apollo Health City, Arilova",
            },
            "selected_branch": "apollo_arilova",
        },
    }
    resp = client.post("/api/turn", json=train_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["stage"] == "guide"
    assert data["status"] == "ok"
    assert "last_mile" in data
    assert data["last_mile"]["arrival_station_en"] == "Visakhapatnam Railway Station (VSKP)"
    assert "Apollo Health City, Arilova" in data["last_mile"]["destination_branch_en"]
    assert "Illustrative Schedule" in data["display_text"]


def test_exact_apollo_arilova_branch_is_preserved():
    """2. Exact Apollo Arilova branch is preserved through guide and done."""
    guide_payload = {
        "text": "auto",
        "action": "select_transport",
        "stage": "guide",
        "language": "en",
        "journey": BASE_JOURNEY_ARILOVA,
    }
    resp = client.post("/api/turn", json=guide_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["stage"] == "done"
    assert data["journey"]["selected_branch"] == "apollo_arilova"
    assert data["journey"]["destination"]["branch_name_en"] == "Apollo Health City, Arilova"
    assert data["last_mile"]["destination_branch_en"] == "Apollo Health City, Arilova"


def test_exact_apollo_ram_nagar_branch_is_preserved():
    """3. Exact Apollo Ram Nagar branch is preserved through guide and done."""
    guide_payload = {
        "text": "cab",
        "action": "select_transport",
        "stage": "guide",
        "language": "en",
        "journey": BASE_JOURNEY_RAM_NAGAR,
    }
    resp = client.post("/api/turn", json=guide_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["stage"] == "done"
    assert data["journey"]["selected_branch"] == "apollo_ram_nagar"
    assert data["journey"]["destination"]["branch_name_en"] == "Apollo Hospitals, Ram Nagar"
    assert data["last_mile"]["destination_branch_en"] == "Apollo Hospitals, Ram Nagar"


def test_transport_choices_displayed_appropriately():
    """4. Transport choices: Arilova has Auto/Cab; Ram Nagar has Auto/Cab/Walking."""
    # Arilova (~13 km): Walking is not an appropriate option
    resp_arilova = client.post("/api/turn", json={
        "action": "repeat",
        "stage": "guide",
        "language": "en",
        "journey": BASE_JOURNEY_ARILOVA,
    })
    data_arilova = resp_arilova.json()
    allowed_arilova = data_arilova["last_mile"]["allowed_transports"]
    assert "auto" in allowed_arilova
    assert "cab" in allowed_arilova
    assert "walking" not in allowed_arilova

    # Ram Nagar (~2.5 km): Walking is offered
    resp_ram_nagar = client.post("/api/turn", json={
        "action": "repeat",
        "stage": "guide",
        "language": "en",
        "journey": BASE_JOURNEY_RAM_NAGAR,
    })
    data_ram_nagar = resp_ram_nagar.json()
    allowed_ram_nagar = data_ram_nagar["last_mile"]["allowed_transports"]
    assert "auto" in allowed_ram_nagar
    assert "cab" in allowed_ram_nagar
    assert "walking" in allowed_ram_nagar


def test_invalid_transport_choice_is_rejected():
    """5. Invalid transport choice is rejected safely without losing journey."""
    # Walking requested for Arilova -> Rejected with safety explanation
    walk_arilova_payload = {
        "text": "walking on foot",
        "stage": "guide",
        "language": "en",
        "journey": BASE_JOURNEY_ARILOVA,
    }
    resp_walk = client.post("/api/turn", json=walk_arilova_payload)
    assert resp_walk.status_code == 200
    data_walk = resp_walk.json()
    assert data_walk["stage"] == "guide"
    assert data_walk["status"] == "need_clarification"
    assert "walking is not appropriate" in data_walk["display_text"]
    assert data_walk["journey"]["selected_branch"] == "apollo_arilova"

    # Nonsense input -> Clarification prompt
    nonsense_payload = {
        "text": "helicopter flight",
        "stage": "guide",
        "language": "en",
        "journey": BASE_JOURNEY_ARILOVA,
    }
    resp_non = client.post("/api/turn", json=nonsense_payload)
    assert resp_non.status_code == 200
    data_non = resp_non.json()
    assert data_non["stage"] == "guide"
    assert data_non["status"] == "need_clarification"
    assert "Auto-rickshaw or Cab" in data_non["display_text"]


def test_selecting_transport_preserves_journey_context():
    """6. Selecting transport preserves full journey context (origin, dest, branch, train, transport)."""
    select_payload = {
        "text": "auto",
        "action": "select_transport",
        "stage": "guide",
        "language": "en",
        "journey": BASE_JOURNEY_ARILOVA,
    }
    resp = client.post("/api/turn", json=select_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["stage"] == "done"
    journey = data["journey"]
    assert journey["origin"]["name_en"] == "Rajahmundry"
    assert journey["destination"]["name_en"] == "Apollo Hospital, Visakhapatnam"
    assert journey["selected_branch"] == "apollo_arilova"
    assert journey["selected_train"]["train_number"] == "DEMO-01"
    assert journey["selected_transport"] == "auto"


def test_google_maps_link_points_to_correct_branch():
    """7 & 8. Google Maps link points to correct branch; structured as Directions URL."""
    # Arilova (driving mode)
    resp_arilova = client.post("/api/turn", json={
        "text": "cab",
        "action": "select_transport",
        "stage": "guide",
        "language": "en",
        "journey": BASE_JOURNEY_ARILOVA,
    })
    maps_arilova = resp_arilova.json()["last_mile"]["maps_url"]
    assert "https://www.google.com/maps/dir/?api=1" in maps_arilova
    assert "origin=Visakhapatnam+Railway+Station" in maps_arilova
    assert "530004" in maps_arilova
    assert "Apollo+Health+City" in maps_arilova
    assert "Chinagadali" in maps_arilova
    assert "530040" in maps_arilova
    assert "travelmode=driving" in maps_arilova

    # Ram Nagar (walking mode)
    resp_ram_nagar = client.post("/api/turn", json={
        "text": "walking",
        "action": "select_transport",
        "stage": "guide",
        "language": "en",
        "journey": BASE_JOURNEY_RAM_NAGAR,
    })
    maps_ram_nagar = resp_ram_nagar.json()["last_mile"]["maps_url"]
    assert "origin=Visakhapatnam+Railway+Station" in maps_ram_nagar
    assert "530004" in maps_ram_nagar
    assert "Apollo+Hospitals" in maps_ram_nagar
    assert "Ram+Nagar" in maps_ram_nagar
    assert "Waltair+Main+Road" in maps_ram_nagar or "Waltair" in maps_ram_nagar
    assert "530002" in maps_ram_nagar
    assert "travelmode=walking" in maps_ram_nagar


def test_repeat_instructions_work_in_guide_and_done():
    """9. Repeat instructions work without state corruption."""
    # In guide stage
    resp_guide_repeat = client.post("/api/turn", json={
        "text": "repeat instructions",
        "action": "repeat",
        "stage": "guide",
        "language": "en",
        "journey": BASE_JOURNEY_ARILOVA,
    })
    assert resp_guide_repeat.status_code == 200
    data_gr = resp_guide_repeat.json()
    assert data_gr["stage"] == "guide"
    assert data_gr["status"] == "ok"
    assert "Visakhapatnam Railway Station" in data_gr["display_text"]

    # In done stage
    journey_done = dict(BASE_JOURNEY_ARILOVA)
    journey_done["selected_transport"] = "auto"
    resp_done_repeat = client.post("/api/turn", json={
        "text": "say again",
        "action": "repeat",
        "stage": "done",
        "language": "en",
        "journey": journey_done,
    })
    assert resp_done_repeat.status_code == 200
    data_dr = resp_done_repeat.json()
    assert data_dr["stage"] == "done"
    assert data_dr["status"] == "ok"
    assert "Directions from Visakhapatnam Railway Station" in data_dr["display_text"]


def test_back_retry_and_restart_from_last_mile():
    """10. Back, Retry, and Restart actions from guide and done stages."""
    journey_done = dict(BASE_JOURNEY_ARILOVA)
    journey_done["selected_transport"] = "auto"

    # Back from done returns to guide
    resp_back = client.post("/api/turn", json={
        "action": "back",
        "stage": "done",
        "previous_stage": "guide",
        "language": "en",
        "journey": journey_done,
    })
    assert resp_back.status_code == 200
    assert resp_back.json()["stage"] == "guide"

    # Back from guide returns to train
    resp_back_train = client.post("/api/turn", json={
        "action": "back",
        "stage": "guide",
        "previous_stage": "train",
        "language": "en",
        "journey": BASE_JOURNEY_ARILOVA,
    })
    assert resp_back_train.status_code == 200
    assert resp_back_train.json()["stage"] == "train"

    # Restart clears journey
    resp_restart = client.post("/api/turn", json={
        "action": "restart",
        "stage": "done",
        "language": "en",
        "journey": journey_done,
    })
    assert resp_restart.status_code == 200
    assert resp_restart.json()["stage"] == "listen"
    assert resp_restart.json()["journey"] == {}


def test_telugu_and_english_last_mile_instructions():
    """11. Telugu and English instructions and disclaimers are accurate."""
    # English
    resp_en = client.post("/api/turn", json={
        "text": "auto",
        "action": "select_transport",
        "stage": "guide",
        "language": "en",
        "journey": BASE_JOURNEY_ARILOVA,
    })
    data_en = resp_en.json()
    assert "station exit signage" in data_en["display_text"]
    assert "Not a vehicle booking service" in data_en["display_text"]

    # Telugu
    resp_te = client.post("/api/turn", json={
        "text": "ఆటో",
        "action": "select_transport",
        "stage": "guide",
        "language": "te",
        "journey": BASE_JOURNEY_ARILOVA,
    })
    data_te = resp_te.json()
    assert "స్టేషన్ నిష్క్రమణ బోర్డులను" in data_te["display_text"]
    assert "వాహన బుకింగ్ సేవ కాదు" in data_te["display_text"]


def test_regression_rajahmundry_to_vskp_arilova_to_guide():
    """Regression: Rajahmundry -> Visakhapatnam -> Apollo Health City, Arilova -> Train -> GUIDE."""
    # 1. Listen stage: Rajahmundry to Apollo Hospital in Visakhapatnam
    resp1 = client.post("/api/turn", json={
        "text": "Rajahmundry to Apollo Hospital in Visakhapatnam",
        "language": "en",
        "stage": "listen"
    })
    assert resp1.status_code == 200
    d1 = resp1.json()
    assert d1["stage"] == "branch"
    assert d1["status"] == "need_clarification"

    # 2. Branch stage: Select Apollo Health City, Arilova
    resp2 = client.post("/api/turn", json={
        "text": "Apollo Health City, Arilova",
        "action": "apollo_arilova",
        "language": "en",
        "stage": d1["stage"],
        "journey": d1["journey"],
        "previous_stage": "listen"
    })
    assert resp2.status_code == 200
    d2 = resp2.json()
    assert d2["stage"] == "confirm"
    assert d2["status"] == "ok"
    assert d2["journey"]["selected_branch"] == "apollo_arilova"
    assert d2["journey"]["destination"]["branch_id"] == "apollo_arilova"

    # 3. Confirm stage: Confirm journey
    resp3 = client.post("/api/turn", json={
        "text": "yes",
        "action": "confirm",
        "language": "en",
        "stage": d2["stage"],
        "journey": d2["journey"],
        "previous_stage": "branch"
    })
    assert resp3.status_code == 200
    d3 = resp3.json()
    assert d3["stage"] == "train"
    assert d3["status"] == "ok"
    assert len(d3["train_options"]) >= 2

    # 4. Train stage: Select Demo Express A (DEMO-01)
    resp4 = client.post("/api/turn", json={
        "text": "demo_train_a",
        "action": "select_train",
        "stage": d3["stage"],
        "language": "en",
        "journey": d3["journey"],
        "previous_stage": "confirm"
    })
    assert resp4.status_code == 200, f"Expected 200 OK, got {resp4.status_code}: {resp4.text}"
    d4 = resp4.json()
    assert d4["stage"] == "guide"
    assert d4["status"] == "ok"
    assert d4["journey"]["selected_branch"] == "apollo_arilova"
    assert d4["journey"]["destination"]["branch_id"] == "apollo_arilova"
    assert "Apollo Health City, Arilova" in d4["display_text"]
    assert d4["last_mile"] is not None
    assert d4["last_mile"]["allowed_transports"] == ["auto", "cab"]


def test_regression_rajahmundry_to_vskp_ram_nagar_to_guide():
    """Regression: Rajahmundry -> Visakhapatnam -> Apollo Hospitals, Ram Nagar -> Train -> GUIDE."""
    # 1. Listen stage
    resp1 = client.post("/api/turn", json={
        "text": "Rajahmundry to Apollo Hospital in Visakhapatnam",
        "language": "en",
        "stage": "listen"
    })
    assert resp1.status_code == 200
    d1 = resp1.json()
    assert d1["stage"] == "branch"

    # 2. Branch stage: Select Ram Nagar
    resp2 = client.post("/api/turn", json={
        "text": "Apollo Hospitals, Ram Nagar",
        "action": "apollo_ram_nagar",
        "language": "en",
        "stage": d1["stage"],
        "journey": d1["journey"],
        "previous_stage": "listen"
    })
    assert resp2.status_code == 200
    d2 = resp2.json()
    assert d2["stage"] == "confirm"
    assert d2["journey"]["selected_branch"] == "apollo_ram_nagar"

    # 3. Confirm stage
    resp3 = client.post("/api/turn", json={
        "text": "yes",
        "action": "confirm",
        "language": "en",
        "stage": d2["stage"],
        "journey": d2["journey"],
        "previous_stage": "branch"
    })
    assert resp3.status_code == 200
    d3 = resp3.json()
    assert d3["stage"] == "train"

    # 4. Train stage: Select Demo Express B (DEMO-02)
    resp4 = client.post("/api/turn", json={
        "text": "demo_train_b",
        "action": "select_train",
        "stage": d3["stage"],
        "language": "en",
        "journey": d3["journey"],
        "previous_stage": "confirm"
    })
    assert resp4.status_code == 200, f"Expected 200 OK, got {resp4.status_code}: {resp4.text}"
    d4 = resp4.json()
    assert d4["stage"] == "guide"
    assert d4["status"] == "ok"
    assert d4["journey"]["selected_branch"] == "apollo_ram_nagar"
    assert "Apollo Hospitals, Ram Nagar" in d4["display_text"]
    assert d4["last_mile"] is not None
    assert "walking" in d4["last_mile"]["allowed_transports"]


def test_regression_missing_or_invalid_branch_produces_safe_response():
    """Regression: Missing, None, or invalid branch data produces safe 200 response without 500 error."""
    # Case A: Journey to Visakhapatnam city directly (destination has branches: None)
    resp_city = client.post("/api/turn", json={
        "text": "Rajahmundry to Visakhapatnam",
        "language": "en",
        "stage": "listen"
    })
    assert resp_city.status_code == 200
    d_city = resp_city.json()
    assert d_city["stage"] == "confirm"

    # Confirm city journey
    resp_conf = client.post("/api/turn", json={
        "text": "yes",
        "action": "confirm",
        "language": "en",
        "stage": "confirm",
        "journey": d_city["journey"]
    })
    assert resp_conf.status_code == 200
    d_conf = resp_conf.json()
    assert d_conf["stage"] == "train"

    # Select train on city journey (where branches is None and selected_branch is None)
    resp_train = client.post("/api/turn", json={
        "text": "demo_train_a",
        "action": "select_train",
        "stage": "train",
        "language": "en",
        "journey": d_conf["journey"]
    })
    assert resp_train.status_code == 200, f"Expected safe 200, got {resp_train.status_code}: {resp_train.text}"
    d_train = resp_train.json()
    assert d_train["stage"] == "guide"
    assert d_train["status"] == "ok"
    assert "Visakhapatnam" in d_train["display_text"]
    assert d_train["last_mile"] is not None

    # Case B: Corrupted/invalid branch id in journey
    corrupted_journey = {
        "origin": {"id": "rajahmundry", "name_en": "Rajahmundry", "code": "RJY"},
        "destination": {
            "id": "visakhapatnam",
            "name_en": "Visakhapatnam",
            "nearest_station": "VSKP",
            "branches": None,
            "branch_id": "nonexistent_branch_xyz"
        },
        "selected_branch": "nonexistent_branch_xyz"
    }
    resp_invalid = client.post("/api/turn", json={
        "text": "demo_train_a",
        "action": "select_train",
        "stage": "train",
        "language": "en",
        "journey": corrupted_journey
    })
    assert resp_invalid.status_code == 200, f"Expected safe 200, got {resp_invalid.status_code}: {resp_invalid.text}"
    d_invalid = resp_invalid.json()
    assert d_invalid["stage"] == "guide"
    assert d_invalid["status"] == "ok"
    assert d_invalid["last_mile"] is not None


def test_unsupported_route_recovery_options_telugu_and_english():
    """Verify that unsupported routes (Secunderabad -> Vizag) provide recovery options and no Auto/Cab or train cards."""
    # 1. Telugu turn
    sc_te_journey = {
        "origin": {"id": "secunderabad", "name_en": "Secunderabad", "name_te": "సికింద్రాబాద్", "code": "SC"},
        "destination": {
            "id": "visakhapatnam",
            "branch_id": "apollo_health_city_arilova",
            "name_en": "Apollo Hospital, Visakhapatnam",
            "name_te": "అపోలో హాస్పిటల్, విశాఖపట్నం",
            "branch_name_en": "Apollo Health City, Arilova",
            "branch_name_te": "అపోలో హెల్త్ సిటీ, అరిలోవ"
        },
        "selected_branch": "apollo_health_city_arilova"
    }
    resp_te = client.post("/api/turn", json={
        "text": "అవును",
        "action": "confirm",
        "stage": "confirm",
        "language": "te",
        "journey": sc_te_journey
    })
    assert resp_te.status_code == 200
    data_te = resp_te.json()
    assert data_te["stage"] == "confirm"
    assert data_te["status"] == "need_clarification"
    assert data_te.get("train_options") is None
    assert data_te.get("last_mile") is None
    assert "రాజమండ్రి (RJY) నుండి విశాఖపట్నం (VSKP)" in data_te["display_text"]
    assert len(data_te["options"]) == 2
    assert data_te["options"][0]["id"] == "btn_plan_supported"
    assert data_te["options"][0]["value"] == "plan_supported"
    assert "మద్దతు ఉన్న ప్రయాణం" in data_te["options"][0]["label_te"]
    assert data_te["options"][1]["id"] == "confirm_retry"
    assert data_te["options"][1]["value"] == "retry"
    assert "మార్గాన్ని మార్చండి" in data_te["options"][1]["label_te"]

    # 2. English turn
    resp_en = client.post("/api/turn", json={
        "text": "yes",
        "action": "confirm",
        "stage": "confirm",
        "language": "en",
        "journey": sc_te_journey
    })
    assert resp_en.status_code == 200
    data_en = resp_en.json()
    assert data_en["stage"] == "confirm"
    assert data_en["status"] == "need_clarification"
    assert data_en.get("train_options") is None
    assert data_en.get("last_mile") is None
    assert "No demo trains found for route" in data_en["display_text"]
    assert "Rajahmundry (RJY) to Visakhapatnam (VSKP)" in data_en["display_text"]
    assert len(data_en["options"]) == 2
    assert data_en["options"][0]["id"] == "btn_plan_supported"
    assert data_en["options"][0]["value"] == "plan_supported"
    assert data_en["options"][0]["label_en"] == "Plan Supported Journey (Rajahmundry → Vizag)"
    assert data_en["options"][1]["id"] == "confirm_retry"
    assert data_en["options"][1]["label_en"] == "Change Route / Retry"


def test_plan_supported_journey_flow_arilova():
    """Button 1: Secunderabad -> Vizag (Arilova) -> Plan Supported Journey -> RJY confirmation -> Trains -> Guide."""
    # 1. State: Confirm on unsupported route Secunderabad -> Apollo Arilova
    sc_arilova_journey = {
        "origin": {"id": "secunderabad", "name_en": "Secunderabad", "name_te": "సికింద్రాబాద్", "code": "SC"},
        "destination": {
            "id": "apollo_hospital_vizag",
            "branch_id": "apollo_arilova",
            "name_en": "Apollo Hospital, Visakhapatnam",
            "name_te": "అపోలో హాస్పిటల్, విశాఖపట్నం",
            "branch_name_en": "Apollo Health City, Arilova",
            "branch_name_te": "అపోలో హెల్త్ సిటీ, అరిలోవ"
        },
        "selected_branch": "apollo_arilova"
    }
    
    # 2. Click Button 1: Plan Supported Journey (Rajahmundry -> Vizag)
    resp_plan = client.post("/api/turn", json={
        "text": "plan_supported",
        "action": "plan_supported",
        "stage": "confirm",
        "language": "en",
        "journey": sc_arilova_journey
    })
    assert resp_plan.status_code == 200
    d_plan = resp_plan.json()
    assert d_plan["stage"] == "confirm"
    assert d_plan["journey"]["origin"]["code"] == "RJY"
    assert d_plan["journey"]["origin"]["name_en"] == "Rajahmundry"
    assert d_plan["journey"]["selected_branch"] == "apollo_arilova"
    assert "Rajahmundry" in d_plan["display_text"]
    assert "Apollo Health City, Arilova" in d_plan["display_text"]

    # 3. Confirm the supported journey
    resp_conf = client.post("/api/turn", json={
        "text": "yes",
        "action": "confirm",
        "stage": d_plan["stage"],
        "language": "en",
        "journey": d_plan["journey"]
    })
    assert resp_conf.status_code == 200
    d_conf = resp_conf.json()
    assert d_conf["stage"] == "train"
    assert len(d_conf["train_options"]) >= 2
    assert d_conf["journey"]["selected_branch"] == "apollo_arilova"

    # 4. Select train DEMO-01 -> advances to guide stage
    resp_train = client.post("/api/turn", json={
        "text": "demo_train_a",
        "action": "select_train",
        "stage": d_conf["stage"],
        "language": "en",
        "journey": d_conf["journey"]
    })
    assert resp_train.status_code == 200
    d_train = resp_train.json()
    assert d_train["stage"] == "guide"
    assert d_train["journey"]["selected_branch"] == "apollo_arilova"
    assert d_train["last_mile"] is not None
    assert "auto" in d_train["last_mile"]["allowed_transports"]
    assert "cab" in d_train["last_mile"]["allowed_transports"]
    assert "walking" not in d_train["last_mile"]["allowed_transports"]

    # 5. Select transport (Auto) -> advances to done stage
    resp_trans = client.post("/api/turn", json={
        "text": "auto",
        "action": "select_transport",
        "stage": d_train["stage"],
        "language": "en",
        "journey": d_train["journey"]
    })
    assert resp_trans.status_code == 200
    d_trans = resp_trans.json()
    assert d_trans["stage"] == "done"
    assert "Apollo+Health+City" in d_trans["last_mile"]["maps_url"]


def test_plan_supported_journey_flow_ram_nagar():
    """Button 1: Secunderabad -> Vizag (Ram Nagar) -> Plan Supported Journey -> RJY confirmation -> Trains -> Guide."""
    sc_ram_nagar_journey = {
        "origin": {"id": "secunderabad", "name_en": "Secunderabad", "name_te": "సికింద్రాబాద్", "code": "SC"},
        "destination": {
            "id": "apollo_hospital_vizag",
            "branch_id": "apollo_ram_nagar",
            "name_en": "Apollo Hospital, Visakhapatnam",
            "name_te": "అపోలో హాస్పిటల్, విశాఖపట్నం",
            "branch_name_en": "Apollo Hospitals, Ram Nagar",
            "branch_name_te": "అపోలో హాస్పిటల్స్, రామ్ నగర్"
        },
        "selected_branch": "apollo_ram_nagar"
    }

    # Click Button 1: Plan Supported Journey
    resp_plan = client.post("/api/turn", json={
        "text": "plan_supported",
        "action": "plan_supported",
        "stage": "confirm",
        "language": "te",
        "journey": sc_ram_nagar_journey
    })
    assert resp_plan.status_code == 200
    d_plan = resp_plan.json()
    assert d_plan["stage"] == "confirm"
    assert d_plan["journey"]["origin"]["code"] == "RJY"
    assert d_plan["journey"]["selected_branch"] == "apollo_ram_nagar"
    assert "రాజమండ్రి" in d_plan["display_text"]
    assert "రామ్ నగర్" in d_plan["display_text"]

    # Confirm the supported journey in Telugu
    resp_conf = client.post("/api/turn", json={
        "text": "అవును",
        "action": "confirm",
        "stage": d_plan["stage"],
        "language": "te",
        "journey": d_plan["journey"]
    })
    assert resp_conf.status_code == 200
    d_conf = resp_conf.json()
    assert d_conf["stage"] == "train"
    assert len(d_conf["train_options"]) >= 2
    assert d_conf["journey"]["selected_branch"] == "apollo_ram_nagar"

    # Select train DEMO-02 -> advances to guide stage
    resp_train = client.post("/api/turn", json={
        "text": "demo_train_b",
        "action": "select_train",
        "stage": d_conf["stage"],
        "language": "te",
        "journey": d_conf["journey"]
    })
    assert resp_train.status_code == 200
    d_train = resp_train.json()
    assert d_train["stage"] == "guide"
    assert d_train["journey"]["selected_branch"] == "apollo_ram_nagar"
    assert d_train["last_mile"] is not None
    assert "walking" in d_train["last_mile"]["allowed_transports"]
    assert "auto" in d_train["last_mile"]["allowed_transports"]
    assert "cab" in d_train["last_mile"]["allowed_transports"]

    # Select transport (Walking) -> advances to done stage
    resp_trans = client.post("/api/turn", json={
        "text": "walking",
        "action": "select_transport",
        "stage": d_train["stage"],
        "language": "te",
        "journey": d_train["journey"]
    })
    assert resp_trans.status_code == 200
    d_trans = resp_trans.json()
    assert d_trans["stage"] == "done"
    assert "Ram+Nagar" in d_trans["last_mile"]["maps_url"]


def test_change_route_retry_clears_journey_state():
    """Button 2: Change Route / Retry resets to listen with a completely clean journey state."""
    stale_journey = {
        "origin": {"id": "secunderabad", "name_en": "Secunderabad", "code": "SC"},
        "destination": {"id": "visakhapatnam", "branch_id": "apollo_arilova"},
        "selected_branch": "apollo_arilova"
    }

    resp_retry = client.post("/api/turn", json={
        "text": "retry",
        "action": "retry",
        "stage": "confirm",
        "language": "en",
        "journey": stale_journey
    })
    assert resp_retry.status_code == 200
    d_retry = resp_retry.json()
    assert d_retry["stage"] == "listen"
    assert d_retry["status"] == "ok"
    assert d_retry["journey"] == {}
    assert d_retry.get("train_options") is None
    assert d_retry.get("last_mile") is None
