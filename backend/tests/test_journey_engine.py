"""Automated tests for Journey Understanding and Conversation Engine."""
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_telugu_origin_and_destination_extraction():
    """Verify Telugu extraction with standard delimiter 'నుండి'."""
    payload = {
        "text": "సికింద్రాబాద్ నుండి విశాఖపట్నం",
        "language": "te",
        "stage": "listen",
    }
    resp = client.post("/api/turn", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["stage"] == "confirm"
    journey = data["journey"]
    assert journey["origin"]["id"] == "secunderabad"
    assert journey["destination"]["id"] == "visakhapatnam"
    assert "సికింద్రాబాద్" in data["display_text"]
    assert "విశాఖపట్నం" in data["display_text"]


def test_english_origin_and_destination_extraction():
    """Verify English extraction with 'from ... to ...'."""
    payload = {
        "text": "I want to travel from Secunderabad to Visakhapatnam",
        "language": "en",
        "stage": "listen",
    }
    resp = client.post("/api/turn", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["stage"] == "confirm"
    journey = data["journey"]
    assert journey["origin"]["id"] == "secunderabad"
    assert journey["destination"]["id"] == "visakhapatnam"
    assert "Secunderabad" in data["display_text"]
    assert "Visakhapatnam" in data["display_text"]


def test_city_aliases():
    """Verify alias handling: Vizag -> Visakhapatnam, Rajamahendravaram -> Rajahmundry."""
    # Test Rajahmundry alias Rajamahendravaram to Vizag
    payload = {
        "text": "రాజమహేంద్రవరం నుండి వైజాగ్",
        "language": "te",
        "stage": "listen",
    }
    resp = client.post("/api/turn", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    journey = data["journey"]
    assert journey["origin"]["id"] == "rajahmundry"
    assert journey["destination"]["id"] == "visakhapatnam"

    # English aliases: Rajamahendravaram to Vizag
    payload_en = {
        "text": "Rajamahendravaram to Vizag",
        "language": "en",
        "stage": "listen",
    }
    resp_en = client.post("/api/turn", json=payload_en)
    assert resp_en.status_code == 200
    data_en = resp_en.json()
    assert data_en["journey"]["origin"]["id"] == "rajahmundry"
    assert data_en["journey"]["destination"]["id"] == "visakhapatnam"


def test_ambiguous_apollo_destination():
    """Verify Apollo Hospital triggers branch clarification stage."""
    payload = {
        "text": "Secunderabad to Apollo Hospital in Vizag",
        "language": "en",
        "stage": "listen",
    }
    resp = client.post("/api/turn", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["stage"] == "branch"
    assert data["status"] == "need_clarification"
    assert len(data["options"]) == 2
    option_ids = [opt["id"] for opt in data["options"]]
    assert "apollo_arilova" in option_ids
    assert "apollo_ram_nagar" in option_ids
    assert "Apollo Health City" in data["display_text"]

    # Now simulate user selecting Arilova branch in next turn
    branch_payload = {
        "text": "Arilova",
        "language": "en",
        "stage": "branch",
        "journey": data["journey"],
    }
    branch_resp = client.post("/api/turn", json=branch_payload)
    assert branch_resp.status_code == 200
    branch_data = branch_resp.json()
    assert branch_data["stage"] == "confirm"
    assert branch_data["journey"]["selected_branch"] == "apollo_arilova"
    assert "Arilova" in branch_data["display_text"]


def test_missing_origin():
    """Verify system detects missing origin and asks user for starting station."""
    payload = {
        "text": "విశాఖపట్నం వెళ్ళాలి",
        "language": "te",
        "stage": "listen",
    }
    resp = client.post("/api/turn", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "need_clarification"
    assert data["stage"] == "listen"
    assert "విశాఖపట్నం" in data["display_text"]
    assert "బయలుదేరుతున్నారో" in data["display_text"]
    assert data["journey"]["destination"]["id"] == "visakhapatnam"


def test_unsupported_destination():
    """Verify unknown/unsupported location is safely handled without error."""
    payload = {
        "text": "I want to go to Paris from London",
        "language": "en",
        "stage": "listen",
    }
    resp = client.post("/api/turn", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "error"
    assert "not currently supported" in data["display_text"]


def test_confirmation_and_retry():
    """Verify confirm stage transitions: 'yes' -> train, 'retry' -> listen."""
    base_journey = {
        "origin": {"id": "rajahmundry", "name_en": "Rajahmundry", "name_te": "రాజమండ్రి", "code": "RJY"},
        "destination": {"id": "visakhapatnam", "name_en": "Visakhapatnam", "name_te": "విశాఖపట్నం", "nearest_station": "VSKP"},
    }

    # User confirms with 'yes'
    confirm_payload = {
        "text": "yes confirm",
        "language": "en",
        "stage": "confirm",
        "journey": base_journey,
    }
    resp = client.post("/api/turn", json=confirm_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["stage"] == "train"
    assert data["status"] == "ok"

    # User declines with 'retry' / 'no'
    retry_payload = {
        "text": "no change it",
        "language": "en",
        "stage": "confirm",
        "journey": base_journey,
    }
    resp_retry = client.post("/api/turn", json=retry_payload)
    assert resp_retry.status_code == 200
    data_retry = resp_retry.json()
    assert data_retry["stage"] == "listen"
    assert data_retry["journey"] == {}


def test_back_and_restart_actions():
    """Verify universal actions: back and restart."""
    # Restart
    restart_payload = {
        "text": "",
        "action": "restart",
        "stage": "confirm",
        "language": "te",
        "journey": {"origin": {"name_te": "సికింద్రాబాద్"}},
    }
    resp = client.post("/api/turn", json=restart_payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["stage"] == "listen"
    assert data["journey"] == {}

    # Back
    back_payload = {
        "text": "",
        "action": "back",
        "stage": "confirm",
        "previous_stage": "branch",
        "language": "en",
    }
    resp_back = client.post("/api/turn", json=back_payload)
    assert resp_back.status_code == 200
    data_back = resp_back.json()
    assert data_back["stage"] == "branch"


def test_invalid_conversation_state():
    """Verify that an invalid stage is gracefully reset to 'listen'."""
    payload = {
        "text": "hello",
        "stage": "unknown_invalid_stage_xyz",
        "language": "en",
    }
    resp = client.post("/api/turn", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["stage"] == "listen"
    assert data["status"] == "error"
    assert "Invalid stage" in data["error"]
