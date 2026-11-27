"""Automated tests for Milestone 4: Railway Journey Cards and Schedule Data Layer."""
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_confirming_journey_displays_fictional_demo_train_options():
    """1. Confirming journey displays fictional demo options for Rajahmundry to Visakhapatnam."""
    confirm_payload = {
        "text": "yes confirm",
        "action": "confirm",
        "stage": "confirm",
        "language": "en",
        "journey": {
            "origin": {"id": "rajahmundry", "name_en": "Rajahmundry", "name_te": "రాజమండ్రి", "code": "RJY"},
            "destination": {"id": "visakhapatnam", "name_en": "Visakhapatnam", "name_te": "విశాఖపట్నం", "nearest_station": "VSKP"},
        },
    }
    resp = client.post("/api/turn", json=confirm_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["stage"] == "train"
    assert data["status"] == "ok"
    assert "train_options" in data
    assert len(data["train_options"]) == 2

    # Verify fictional identifiers Demo Express A and B
    train_names = [t["name_en"] for t in data["train_options"]]
    train_numbers = [t["train_number"] for t in data["train_options"]]

    assert any("Demo Express A" in name for name in train_names)
    assert any("Demo Express B" in name for name in train_names)
    assert "DEMO-01" in train_numbers
    assert "DEMO-02" in train_numbers

    # Verify NO real train names or 5-digit real train numbers exist
    for name in train_names:
        for real_name in ["Godavari", "Janmabhoomi", "Garibrath", "Satavahana", "Coromandel"]:
            assert real_name not in name


def test_demo_data_is_visibly_identified_as_demo_and_times_are_simulated():
    """2. Demo data is visibly identified as demo, times carry simulated indication."""
    confirm_payload = {
        "text": "yes",
        "action": "confirm",
        "stage": "confirm",
        "language": "te",
        "journey": {
            "origin": {"id": "rajahmundry", "name_te": "రాజమండ్రి", "code": "RJY"},
            "destination": {"id": "visakhapatnam", "name_te": "విశాఖపట్నం", "nearest_station": "VSKP"},
        },
    }
    resp = client.post("/api/turn", json=confirm_payload)
    assert resp.status_code == 200
    data = resp.json()
    for train in data["train_options"]:
        assert train["data_status"] == "demo"
        assert "DEMO DATA" in train["demo_disclaimer_en"]
        assert "డెమో సమాచారం" in train["demo_disclaimer_te"]
        assert "Illustrative Fictional Demo Dataset" in train["data_source"]
        # Simulated indications on times and duration
        assert "(Simulated)" in train["departure_time"]
        assert "(Simulated)" in train["arrival_time"]
        assert "(Simulated)" in train["duration"]


def test_selecting_journey_stores_correct_selection_and_preserves_origin_dest():
    """3 & 4. Selecting fictional train stores correct selection, origin & destination remain unchanged."""
    base_journey = {
        "origin": {"id": "rajahmundry", "name_en": "Rajahmundry", "name_te": "రాజమండ్రి", "code": "RJY"},
        "destination": {"id": "visakhapatnam", "name_en": "Visakhapatnam", "name_te": "విశాఖపట్నం", "nearest_station": "VSKP"},
    }
    select_payload = {
        "text": "demo_train_a",
        "action": "select_train",
        "stage": "train",
        "language": "en",
        "journey": base_journey,
    }
    resp = client.post("/api/turn", json=select_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["stage"] == "guide"
    assert data["status"] == "ok"
    # Origin and destination preserved
    assert data["journey"]["origin"]["id"] == "rajahmundry"
    assert data["journey"]["destination"]["id"] == "visakhapatnam"
    # Train is stored
    assert data["journey"]["selected_train"]["id"] == "demo_train_a"
    assert data["journey"]["selected_train"]["train_number"] == "DEMO-01"
    assert "Demo Express A" in data["journey"]["selected_train"]["name_en"]


def test_apollo_branch_remains_unchanged_on_train_selection():
    """5. Apollo branch remains unchanged when fictional journey card is selected."""
    apollo_journey = {
        "origin": {"id": "rajahmundry", "name_en": "Rajahmundry", "name_te": "రాజమండ్రి", "code": "RJY"},
        "destination": {
            "id": "apollo_hospital_vizag",
            "name_en": "Apollo Hospital, Visakhapatnam",
            "name_te": "అపోలో హాస్పిటల్, విశాఖపట్నం",
            "city_id": "visakhapatnam",
            "branch_id": "apollo_arilova",
            "branch_name_en": "Apollo Health City, Arilova",
            "branch_name_te": "అపోలో హెల్త్ సిటీ, అరిలోవ",
        },
        "selected_branch": "apollo_arilova",
    }
    select_payload = {
        "text": "1",  # Spoken "1" or option 1 (Demo Express A)
        "stage": "train",
        "language": "en",
        "journey": apollo_journey,
    }
    resp = client.post("/api/turn", json=select_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["stage"] == "guide"
    assert data["journey"]["selected_branch"] == "apollo_arilova"
    assert data["journey"]["destination"]["branch_id"] == "apollo_arilova"
    assert data["journey"]["destination"]["branch_name_en"] == "Apollo Health City, Arilova"
    assert data["journey"]["selected_train"]["train_number"] == "DEMO-01"


def test_invalid_journey_selection_is_rejected():
    """6. Invalid train selection is rejected with need_clarification."""
    base_journey = {
        "origin": {"id": "rajahmundry", "code": "RJY"},
        "destination": {"id": "visakhapatnam", "code": "VSKP"},
    }
    invalid_payload = {
        "text": "train 99 not existing",
        "stage": "train",
        "language": "en",
        "journey": base_journey,
    }
    resp = client.post("/api/turn", json=invalid_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["stage"] == "train"
    assert data["status"] == "need_clarification"
    assert "Please choose one of the available demo train options" in data["display_text"]
    assert "train_options" in data


def test_back_retry_and_restart_from_train_stage():
    """7. Back, Retry, and Restart still work from train stage."""
    base_journey = {
        "origin": {"id": "rajahmundry", "name_en": "Rajahmundry", "code": "RJY"},
        "destination": {"id": "visakhapatnam", "name_en": "Visakhapatnam", "code": "VSKP"},
    }

    # Back from train stage -> returns to confirm stage
    back_payload = {
        "action": "back",
        "stage": "train",
        "previous_stage": "confirm",
        "language": "en",
        "journey": base_journey,
    }
    resp_back = client.post("/api/turn", json=back_payload)
    assert resp_back.status_code == 200
    assert resp_back.json()["stage"] == "confirm"

    # Retry from train stage -> clears and returns to listen
    retry_payload = {
        "action": "retry",
        "stage": "train",
        "language": "en",
        "journey": base_journey,
    }
    resp_retry = client.post("/api/turn", json=retry_payload)
    assert resp_retry.status_code == 200
    assert resp_retry.json()["stage"] == "listen"
    assert resp_retry.json()["journey"] == {}

    # Restart from train stage -> resets to listen
    restart_payload = {
        "action": "restart",
        "stage": "train",
        "language": "en",
        "journey": base_journey,
    }
    resp_restart = client.post("/api/turn", json=restart_payload)
    assert resp_restart.status_code == 200
    assert resp_restart.json()["stage"] == "listen"
    assert resp_restart.json()["journey"] == {}


def test_telugu_and_english_labels_are_correct():
    """8. Bilingual labels in Telugu and English for fictional train cards."""
    te_payload = {
        "action": "confirm",
        "stage": "confirm",
        "language": "te",
        "journey": {
            "origin": {"id": "rajahmundry", "name_te": "రాజమండ్రి", "code": "RJY"},
            "destination": {"id": "visakhapatnam", "name_te": "విశాఖపట్నం", "code": "VSKP"},
        },
    }
    resp_te = client.post("/api/turn", json=te_payload)
    assert resp_te.status_code == 200
    data_te = resp_te.json()
    assert "రాజమండ్రి" in data_te["display_text"]
    assert "విశాఖపట్నం" in data_te["display_text"]
    assert "డెమో రైలు" in data_te["display_text"]
    for t in data_te["train_options"]:
        assert "డెమో ఎక్స్‌ప్రెస్" in t["name_te"]
        assert "DEMO-" in t["train_number"]


def test_secondary_routes_do_not_produce_train_cards_in_mvp():
    """Issue 2: Restrict passenger MVP - secondary route SC -> BZA does not show demo train cards."""
    sc_payload = {
        "action": "confirm",
        "stage": "confirm",
        "language": "en",
        "journey": {
            "origin": {"id": "secunderabad", "name_en": "Secunderabad", "code": "SC"},
            "destination": {"id": "vijayawada", "name_en": "Vijayawada", "code": "BZA"},
        },
    }
    resp_sc = client.post("/api/turn", json=sc_payload)
    assert resp_sc.status_code == 200
    data_sc = resp_sc.json()
    # Should report no demo trains found for this route in the restricted MVP
    assert data_sc["status"] == "need_clarification"
    assert "No demo trains found" in data_sc["display_text"]
    assert data_sc.get("train_options") is None
