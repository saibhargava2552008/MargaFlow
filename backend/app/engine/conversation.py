"""Conversation Engine and State Machine.

Manages conversational stages: listen -> confirm | branch -> train -> guide -> done
Handles user actions: confirm, retry, back, restart, select_train.
Bilingual prompt formatting in Telugu and English.
Integrates illustrative demo railway schedule data layer.
"""
import json
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional
from backend.app.engine.extractor import extractor
from backend.app.models.journey import PlaceMatch, TrainOption, TurnRequest, TurnResponse

DATA_DIR = Path(__file__).resolve().parent.parent.parent.parent / "data"
PROMPTS_FILE = DATA_DIR / "prompts.json"
TRAINS_FILE = DATA_DIR / "trains.json"
PLACES_FILE = DATA_DIR / "places.json"

VALID_STAGES = {"listen", "confirm", "branch", "train", "guide", "done"}
AFFIRMATIVE_WORDS = {
    "yes", "yeah", "yep", "sure", "ok", "okay", "confirm", "proceed",
    "అవును", "సరే", "నిర్ధారించు", "ముందుకు సాగండి", "ఖరారు", "హా"
}
NEGATIVE_WORDS = {
    "no", "nope", "cancel", "retry", "change",
    "కాదు", "వద్దు", "రద్దు", "మళ్ళీ", "మార్చు"
}
REPEAT_WORDS = {
    "repeat", "say again", "again", "repeat instructions",
    "మళ్ళీ చెప్పు", "మళ్ళీ వినిపించు", "మళ్ళీ చెప్పండి", "మళ్ళీ చదువు"
}


def load_prompts_data() -> Dict[str, Dict[str, str]]:
    """Loads bilingual prompt templates from local JSON."""
    if not PROMPTS_FILE.exists():
        return {}
    with open(PROMPTS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("prompts", {})


def load_trains_data() -> List[Dict[str, Any]]:
    """Loads illustrative demo railway schedules from local JSON."""
    if not TRAINS_FILE.exists():
        return []
    with open(TRAINS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("trains", [])


def load_places_data() -> List[Dict[str, Any]]:
    """Loads places and hospital branch metadata from local JSON."""
    if not PLACES_FILE.exists():
        return []
    with open(PLACES_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("places", [])


# Verified official station origin address for Google Maps directions
VISAKHAPATNAM_STATION_ORIGIN = (
    "Visakhapatnam Railway Station, Railway Quarters, Railway New Colony, Visakhapatnam, Andhra Pradesh 530004"
)


class ConversationEngine:
    def __init__(self):
        self.prompts = load_prompts_data()
        self.trains = load_trains_data()

    def get_prompt(self, key: str, lang: str = "te", **kwargs) -> str:
        """Retrieves and formats a bilingual prompt."""
        tmpl_dict = self.prompts.get(key, {})
        tmpl = tmpl_dict.get(lang) or tmpl_dict.get("en", "")
        if not tmpl:
            return key
        try:
            return tmpl.format(**kwargs)
        except Exception:
            return tmpl

    def format_place_name(self, place_dict: Optional[Dict[str, Any]], lang: str = "te") -> str:
        """Returns human-readable name for a place dict."""
        if not place_dict:
            return ""
        name = place_dict.get("name_te") if lang == "te" else place_dict.get("name_en")
        branch = place_dict.get("branch_name_te") if lang == "te" else place_dict.get("branch_name_en")
        if branch:
            return f"{name} ({branch})"
        return name or ""

    def get_station_code(self, place_dict: Optional[Dict[str, Any]]) -> Optional[str]:
        """Resolves station code from place dict, nearest_station, or city_id."""
        if not place_dict:
            return None
        code = place_dict.get("code")
        if code:
            return code.upper()
        nearest = place_dict.get("nearest_station")
        if nearest:
            return nearest.upper()
        # Check known mappings
        pid = place_dict.get("id") or ""
        city_id = place_dict.get("city_id") or ""
        if "vskp" in pid or "visakhapatnam" in pid or "vizag" in pid or "apollo" in pid or city_id == "visakhapatnam":
            return "VSKP"
        if "rjy" in pid or "rajahmundry" in pid:
            return "RJY"
        if "sc" in pid or "secunderabad" in pid:
            return "SC"
        if "bza" in pid or "vijayawada" in pid:
            return "BZA"
        if "tpty" in pid or "tirupati" in pid:
            return "TPTY"
        return None

    def find_matching_trains(self, origin_dict: Optional[Dict[str, Any]], dest_dict: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Finds matching demo trains between origin and destination."""
        orig_code = self.get_station_code(origin_dict)
        dest_code = self.get_station_code(dest_dict)

        if not orig_code or not dest_code:
            return []

        # Fresh read of trains data to avoid stale caches
        trains_data = load_trains_data()
        matches = []
        for t in trains_data:
            if t["origin_code"].upper() == orig_code and t["destination_code"].upper() == dest_code:
                matches.append(t)
        return matches

    def match_selected_train(self, user_input: str, trains_list: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Matches user input (number, alias, or ID) to an available train option."""
        norm = user_input.strip().lower()

        # Direct ID match
        for t in trains_list:
            if t["id"].lower() == norm:
                return t

        # Index check (e.g. '1', '2')
        if norm in ["1", "one", "first", "ఆప్షన్ 1", "ఒకటి", "మొదటిది"]:
            return trains_list[0] if len(trains_list) > 0 else None
        if norm in ["2", "two", "second", "ఆప్షన్ 2", "రెండు", "రెండవది"]:
            return trains_list[1] if len(trains_list) > 1 else None

        # Alias check
        for t in trains_list:
            for alias in t.get("aliases", []):
                if alias.lower() in norm or norm in alias.lower():
                    return t
            if t["name_en"].lower() in norm or t["name_te"] in norm:
                return t
        return None

    def get_branch_data(self, journey: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Retrieves confirmed Apollo branch data from places.json or journey."""
        if not journey or not isinstance(journey, dict):
            return None

        dest = journey.get("destination") or {}
        if not isinstance(dest, dict):
            dest = {}

        branch_id = journey.get("selected_branch") or dest.get("branch_id")
        branch_name_en = dest.get("branch_name_en")
        branch_name_te = dest.get("branch_name_te")
        dest_name_en = dest.get("name_en")
        dest_name_te = dest.get("name_te")
        dest_id = dest.get("id")

        places = load_places_data()

        # 1. Match by explicit branch_id against canonical places.json
        if branch_id:
            branch_id_str = str(branch_id).strip()
            for p in places:
                for br in (p.get("branches") or []):
                    if isinstance(br, dict):
                        if (
                            br.get("id") == branch_id_str
                            or br.get("code") == branch_id_str
                            or br.get("id", "").lower() == branch_id_str.lower()
                            or br.get("code", "").lower() == branch_id_str.lower()
                        ):
                            return br

        # 2. Match by destination id if destination itself represents the branch
        if dest_id:
            dest_id_str = str(dest_id).strip()
            for p in places:
                for br in (p.get("branches") or []):
                    if isinstance(br, dict):
                        if (
                            br.get("id") == dest_id_str
                            or br.get("code") == dest_id_str
                            or br.get("id", "").lower() == dest_id_str.lower()
                        ):
                            return br

        # 3. Match by branch name if branch_id was not explicitly stored
        for p in places:
            for br in (p.get("branches") or []):
                if isinstance(br, dict):
                    if branch_name_en and br.get("name_en") == branch_name_en:
                        return br
                    if branch_name_te and br.get("name_te") == branch_name_te:
                        return br
                    if dest_name_en and (br.get("name_en") == dest_name_en or dest_name_en in br.get("aliases", [])):
                        return br
                    if dest_name_te and (br.get("name_te") == dest_name_te or dest_name_te in br.get("aliases", [])):
                        return br

        # 4. Check branches list inside dest if present
        raw_branches = dest.get("branches")
        branches = raw_branches if isinstance(raw_branches, list) else []
        for br in branches:
            if isinstance(br, dict):
                if branch_id:
                    branch_id_str = str(branch_id).strip()
                    if (
                        br.get("id") == branch_id_str
                        or br.get("code") == branch_id_str
                        or br.get("id", "").lower() == branch_id_str.lower()
                    ):
                        return br
                if branch_name_en and br.get("name_en") == branch_name_en:
                    return br
                if branch_name_te and br.get("name_te") == branch_name_te:
                    return br

        return None

    def get_transport_choice(self, user_input: str) -> Optional[str]:
        """Matches user input to onward transport mode: auto | cab | walking."""
        norm = (user_input or "").strip().lower()
        if not norm:
            return None

        # Walking (checked before other words to avoid collision)
        if any(w in norm for w in ["walking", "walk", "on foot", "foot", "కాలినడక", "నడక", "నడిచి"]):
            return "walking"
        # Auto
        if any(w in norm for w in ["auto", "autorickshaw", "auto-rickshaw", "auto rickshaw", "ఆటో", "ఆటో-రిక్షా", "ఆటోరిక్షా"]):
            return "auto"
        # Cab
        if any(w in norm for w in ["cab", "taxi", "car", "uber", "ola", "క్యాబ్", "ట్యాక్సీ", "టాక్సీ", "కారు"]):
            return "cab"

        # Index / Option matching
        if norm in ["1", "option 1", "ఆప్షన్ 1", "ఒకటి"]:
            return "auto"
        if norm in ["2", "option 2", "ఆప్షన్ 2", "రెండు"]:
            return "cab"
        if norm in ["3", "option 3", "ఆప్షన్ 3", "మూడు"]:
            return "walking"

        return None

    def build_last_mile(self, journey: Dict[str, Any], lang: str, selected_transport: Optional[str] = None) -> Dict[str, Any]:
        """Builds structured last-mile information for the confirmed branch."""
        branch = self.get_branch_data(journey)
        dest = journey.get("destination") or {}
        if not isinstance(dest, dict):
            dest = {}

        branch_name_en = (branch.get("name_en") if branch else None) or dest.get("branch_name_en") or dest.get("name_en") or "Visakhapatnam"
        branch_name_te = (branch.get("name_te") if branch else None) or dest.get("branch_name_te") or dest.get("name_te") or "విశాఖపట్నం"
        
        # Resolve exact verified destination address
        if branch and branch.get("maps_destination"):
            maps_dest = branch["maps_destination"]
        elif journey.get("selected_branch") == "apollo_arilova" or "arilova" in branch_name_en.lower():
            maps_dest = "Apollo Health City, Arilova, Plot No: 1, Chinagadali, Visakhapatnam, Andhra Pradesh - 530040"
        elif journey.get("selected_branch") == "apollo_ram_nagar" or "ram" in branch_name_en.lower():
            maps_dest = "Apollo Hospitals, Ram Nagar, Door No. 10, Executive Court, 50-80, Waltair Main Road, opposite Daspalla, Ram Nagar, Visakhapatnam, Andhra Pradesh - 530002"
        else:
            maps_dest = f"{branch_name_en}, Visakhapatnam, Andhra Pradesh"

        allowed_transports = (branch.get("allowed_transports") if branch else None) or ["auto", "cab"]

        transport_labels = {
            "auto": {"en": "Auto-rickshaw", "te": "ఆటో-రిక్షా"},
            "cab": {"en": "Cab / Taxi", "te": "క్యాబ్ / ట్యాక్సీ"},
            "walking": {"en": "Walking (Light Luggage)", "te": "కాలినడక (తక్కువ లగేజ్)"},
        }

        transport_options = [
            {
                "id": t,
                "label_en": transport_labels.get(t, {}).get("en", t.title()),
                "label_te": transport_labels.get(t, {}).get("te", t),
                "value": t,
            }
            for t in allowed_transports
        ]

        directions = None
        maps_url = None
        if selected_transport:
            if branch and "directions" in branch and isinstance(branch["directions"], dict) and selected_transport in branch["directions"]:
                mode_dirs = branch["directions"][selected_transport]
                directions = mode_dirs.get(lang) or mode_dirs.get("en", [])
            else:
                if selected_transport == "auto":
                    directions = [
                        "Follow official station exit signage toward the designated auto-rickshaw pickup area.",
                        "Inquire with station helpdesk or authorised railway staff if you need assistance locating the stand.",
                        f"Inform the driver your destination is {branch_name_en}.",
                        "Alight at your destination.",
                    ] if lang == "en" else [
                        "అధికారిక ఆటో-రిక్షా పికప్ ప్రదేశం వైపు స్టేషన్ నిష్క్రమణ బోర్డులను అనుసరించండి.",
                        "స్టాండ్‌ను కనుగొనడంలో సహాయం కావాలంటే స్టేషన్ హెల్ప్‌డెస్క్ లేదా అధీకృత సిబ్బందిని అడగండి.",
                        f"మీ గమ్యస్థానం {branch_name_te} అని డ్రైవర్‌కు చెప్పండి.",
                        "గమ్యస్థానం వద్ద చేరుకుంటారు.",
                    ]
                elif selected_transport == "cab":
                    directions = [
                        "Follow station signage to the designated vehicle and taxi pickup area.",
                        f"Confirm drop location as '{branch_name_en}, Visakhapatnam'.",
                        "Board your vehicle and proceed directly to your destination.",
                    ] if lang == "en" else [
                        "కేటాయించిన వాహన మరియు ట్యాక్సీ పికప్ ప్రదేశం వైపు స్టేషన్ బోర్డులను అనుసరించండి.",
                        f"గమ్యస్థానాన్ని '{branch_name_te}, విశాఖపట్నం' అని నిర్ధారించండి.",
                        "వాహనం ఎక్కి నేరుగా మీ గమ్యస్థానానికి చేరుకోండి.",
                    ]
                elif selected_transport == "walking":
                    directions = [
                        "Exit the station concourse following pedestrian directional signage.",
                        f"Consult station staff or local signage toward {branch_name_en}.",
                        f"Proceed on foot toward {branch_name_en}. (Note: Only suitable if traveling with light luggage).",
                    ] if lang == "en" else [
                        "పాదచారుల దిశా బోర్డులను అనుసరించి స్టేషన్ నుండి బయటకు రండి.",
                        f"{branch_name_te} వైపు మార్గం కోసం స్టేషన్ సిబ్బందిని లేదా బోర్డులను సంప్రదించండి.",
                        f"{branch_name_te} వైపు కాలినడకన కొనసాగండి. (గమనిక: తక్కువ లగేజ్ ఉన్నప్పుడు మాత్రమే అనుకూలం).",
                    ]

            travel_mode = "walking" if selected_transport == "walking" else "driving"
            encoded_origin = urllib.parse.quote_plus(VISAKHAPATNAM_STATION_ORIGIN)
            encoded_dest = urllib.parse.quote_plus(maps_dest)
            maps_url = f"https://www.google.com/maps/dir/?api=1&origin={encoded_origin}&destination={encoded_dest}&travelmode={travel_mode}"

        return {
            "arrival_station_en": "Visakhapatnam Railway Station (VSKP)",
            "arrival_station_te": "విశాఖపట్నం రైల్వే స్టేషన్ (VSKP)",
            "arrival_station": "విశాఖపట్నం రైల్వే స్టేషన్ (VSKP)" if lang == "te" else "Visakhapatnam Railway Station (VSKP)",
            "origin_address": VISAKHAPATNAM_STATION_ORIGIN,
            "destination_branch_en": branch_name_en,
            "destination_branch_te": branch_name_te,
            "destination_branch": branch_name_te if lang == "te" else branch_name_en,
            "maps_origin": VISAKHAPATNAM_STATION_ORIGIN,
            "maps_destination": maps_dest,
            "allowed_transports": allowed_transports,
            "transport_options": transport_options,
            "selected_transport": selected_transport,
            "directions": directions,
            "maps_url": maps_url,
            "disclaimer_en": "Travel choices and directional guidance only. Not a vehicle booking service. Live location is not tracked.",
            "disclaimer_te": "ప్రయాణ ఎంపికలు మరియు దిశానిర్దేశం మాత్రమే. వాహన బుకింగ్ సేవ కాదు. ప్రత్యక్ష లొకేషన్ ట్రాకింగ్ చేయబడదు.",
        }

    def process_turn(self, req: TurnRequest) -> TurnResponse:
        """Main turn processing pipeline. Handles state transitions and actions."""
        lang = "te" if req.language == "te" else "en"
        stage = req.stage if req.stage in VALID_STAGES else "listen"
        action = (req.action or "").strip().lower()
        text = req.text.strip()
        journey = dict(req.journey) if req.journey else {}

        # 1. Handle Invalid State / Safe Recovery
        if req.stage not in VALID_STAGES:
            prompt = self.get_prompt("unrecognized_input", lang)
            return TurnResponse(
                stage="listen",
                status="error",
                speech_text=prompt,
                display_text=prompt,
                language=lang,
                journey={},
                error=f"Invalid stage '{req.stage}'. Reset to 'listen'.",
            )

        # 2. Action: PLAN_SUPPORTED (Set origin to Rajahmundry, preserve Visakhapatnam & Apollo branch, transition to confirm)
        is_plan_supported = (
            action == "plan_supported"
            or text.lower() in [
                "plan_supported",
                "plan supported journey",
                "supported journey",
                "రాజమండ్రి ప్రయాణం",
                "మద్దతు ఉన్న ప్రయాణం",
            ]
            or "plan supported" in text.lower()
            or "మద్దతు ఉన్న" in text.lower()
        )
        if is_plan_supported:
            # 1. Set origin to Rajahmundry (RJY)
            journey["origin"] = {
                "id": "rajahmundry",
                "name_en": "Rajahmundry",
                "name_te": "రాజమండ్రి",
                "type": "city",
                "nearest_station": "RJY",
                "code": "RJY",
            }
            # 2. Preserve already selected Apollo branch if present
            branch_data = self.get_branch_data(journey)
            if branch_data:
                journey["destination"] = {
                    "id": "apollo_hospital_vizag",
                    "name_en": "Apollo Hospital, Visakhapatnam",
                    "name_te": "అపోలో హాస్పిటల్, విశాఖపట్నం",
                    "type": "hospital",
                    "city_id": "visakhapatnam",
                    "nearest_station": "VSKP",
                    "branch_id": branch_data["id"],
                    "branch_name_en": branch_data["name_en"],
                    "branch_name_te": branch_data["name_te"],
                }
                journey["selected_branch"] = branch_data["id"]
            else:
                # If no branch was selected, ensure destination is Visakhapatnam
                if not journey.get("destination") or self.get_station_code(journey.get("destination")) != "VSKP":
                    journey["destination"] = {
                        "id": "visakhapatnam",
                        "name_en": "Visakhapatnam",
                        "name_te": "విశాఖపట్నం",
                        "type": "city",
                        "nearest_station": "VSKP",
                        "code": "VSKP",
                    }

            # 3. Reset stale unsupported-route, train, and last-mile data
            journey.pop("selected_train", None)
            journey.pop("selected_transport", None)

            # 4. Transition into the confirmation stage
            orig_str = self.format_place_name(journey.get("origin"), lang)
            dest_str = self.format_place_name(journey.get("destination"), lang)
            prompt = self.get_prompt("confirm_journey", lang, origin=orig_str, destination=dest_str)
            options = [
                {"id": "confirm_yes", "label_en": "Confirm (Yes)", "label_te": "అవును (నిర్ధారించండి)", "value": "yes"},
                {"id": "confirm_retry", "label_en": "Change Route / Retry", "label_te": "మార్గాన్ని మార్చండి", "value": "retry"},
                {"id": "confirm_back", "label_en": "Back", "label_te": "వెనక్కి", "value": "back"},
            ]
            return TurnResponse(
                stage="confirm",
                status="need_clarification",
                speech_text=prompt,
                display_text=prompt,
                language=lang,
                journey=journey,
                options=options,
                train_options=None,
                last_mile=None,
                previous_stage="confirm",
            )

        # 3. Universal Action: RESTART
        if action == "restart" or text.lower() in ["restart", "reset", "మళ్ళీ ప్రారంభించు", "రీస్టార్ట్"]:
            prompt = self.get_prompt("restart_journey", lang)
            return TurnResponse(
                stage="listen",
                status="ok",
                speech_text=prompt,
                display_text=prompt,
                language=lang,
                journey={},
                previous_stage=stage,
            )

        # 3. Universal Action: RETRY
        if action == "retry" or (stage not in ["confirm", "train", "guide", "done"] and text.lower() in ["retry", "మళ్ళీ"]):
            prompt = self.get_prompt("cancelled_retry", lang)
            return TurnResponse(
                stage="listen",
                status="ok",
                speech_text=prompt,
                display_text=prompt,
                language=lang,
                journey={},
                previous_stage=stage,
            )

        # 4. Universal Action: REPEAT (Repeat instructions for guide or done stages)
        is_repeat = action == "repeat" or any(w in text.lower() for w in REPEAT_WORDS)
        if is_repeat:
            if stage == "guide":
                branch_data = self.get_branch_data(journey)
                branch_id = branch_data["id"] if branch_data else (journey.get("selected_branch") or "")
                if branch_id == "apollo_ram_nagar":
                    prompt = self.get_prompt("guide_intro_ram_nagar", lang)
                elif branch_id == "apollo_arilova":
                    prompt = self.get_prompt("guide_intro_arilova", lang)
                else:
                    dest_name = self.format_place_name(journey.get("destination"), lang)
                    prompt = (
                        f"మీరు విశాఖపట్నం రైల్వే స్టేషన్‌కు చేరుకున్నారు. {dest_name} వైపు ప్రయాణానికి ఆటో లేదా క్యాబ్ ఎంచుకోవచ్చు."
                        if lang == "te"
                        else f"You have reached Visakhapatnam Railway Station. You can choose an auto or cab to continue toward {dest_name}."
                    )
                last_mile = self.build_last_mile(journey, lang)
                options = [
                    {"id": f"transport_{opt['id']}", "label_en": opt["label_en"], "label_te": opt["label_te"], "value": opt["value"]}
                    for opt in last_mile["transport_options"]
                ]
                options.append({"id": "guide_back", "label_en": "Change Train (Back)", "label_te": "రైలు మార్చండి (వెనక్కి)", "value": "back"})
                options.append({"id": "guide_repeat", "label_en": "Repeat Instructions", "label_te": "సూచనలు మళ్ళీ వినండి", "value": "repeat"})
                options.append({"id": "btn_restart", "label_en": "Restart", "label_te": "రీస్టార్ట్", "value": "restart"})

                return TurnResponse(
                    stage="guide",
                    status="ok",
                    speech_text=prompt,
                    display_text=prompt,
                    language=lang,
                    journey=journey,
                    options=options,
                    last_mile=last_mile,
                    previous_stage=req.previous_stage or "train",
                )
            elif stage == "done":
                selected_t = journey.get("selected_transport") or "auto"
                last_mile = self.build_last_mile(journey, lang, selected_t)
                dirs = last_mile.get("directions") or []
                dirs_formatted = "\n".join([f"{idx+1}. {step}" for idx, step in enumerate(dirs)])
                branch_name = last_mile["destination_branch"]
                t_label = selected_t.title() if lang == "en" else ("ఆటో" if selected_t == "auto" else ("క్యాబ్" if selected_t == "cab" else "కాలినడక"))
                display_msg = f"Directions from Visakhapatnam Railway Station to {branch_name} via {t_label}:\n{dirs_formatted}\n\n{last_mile['disclaimer_en' if lang == 'en' else 'disclaimer_te']}"
                speech_msg = f"Repeating directions to {branch_name}. Step 1: {dirs[0] if dirs else ''}. Step 2: {dirs[1] if len(dirs) > 1 else ''}. You can click Open Google Maps to view the route." if lang == "en" else f"{branch_name} మార్గదర్శకాలు: మొదటిగా: {dirs[0] if dirs else ''}. తర్వాత: {dirs[1] if len(dirs) > 1 else ''}."

                options = [
                    {"id": "done_repeat", "label_en": "Repeat Instructions", "label_te": "సూచనలు మళ్ళీ వినండి", "value": "repeat"},
                    {"id": "done_back", "label_en": "Change Transport (Back)", "label_te": "రవాణా మార్చండి (వెనక్కి)", "value": "back"},
                    {"id": "btn_restart", "label_en": "Plan Another Journey (Restart)", "label_te": "మరొక ప్రయాణం (రీస్టార్ట్)", "value": "restart"},
                ]
                return TurnResponse(
                    stage="done",
                    status="ok",
                    speech_text=speech_msg,
                    display_text=display_msg,
                    language=lang,
                    journey=journey,
                    options=options,
                    last_mile=last_mile,
                    previous_stage=req.previous_stage or "guide",
                )

        # 5. Universal Action: BACK
        if action == "back" or text.lower() in ["back", "వెనక్కి", "మునుపటి"]:
            prev = req.previous_stage or "listen"
            prompt = self.get_prompt("back_action", lang)
            options = None
            train_options = None
            last_mile = None

            if prev == "branch":
                dest_dict = journey.get("destination") or {}
                raw_branches = dest_dict.get("branches")
                branches = raw_branches if isinstance(raw_branches, list) else None
                if not branches:
                    places = load_places_data()
                    for p in places:
                        if p.get("id") == dest_dict.get("id") and p.get("branches"):
                            branches = p["branches"]
                            dest_dict["branches"] = branches
                            break
                branches = branches or []
                options = [
                    {
                        "id": br["id"],
                        "label_en": br["name_en"],
                        "label_te": br["name_te"],
                        "value": br["name_en"],
                    }
                    for br in branches
                    if isinstance(br, dict)
                ]
                prompt = self.get_prompt("ambiguous_apollo_vizag", lang)
            elif prev == "confirm":
                orig_str = self.format_place_name(journey.get("origin"), lang)
                dest_str = self.format_place_name(journey.get("destination"), lang)
                prompt = self.get_prompt("confirm_journey", lang, origin=orig_str, destination=dest_str)
                options = [
                    {"id": "confirm_yes", "label_en": "Confirm (Yes)", "label_te": "అవును (నిర్ధారించండి)", "value": "yes"},
                    {"id": "confirm_retry", "label_en": "Retry (No)", "label_te": "మళ్ళీ ప్రయత్నించండి", "value": "retry"},
                    {"id": "confirm_back", "label_en": "Back", "label_te": "వెనక్కి", "value": "back"},
                ]
            elif prev == "train":
                matching = self.find_matching_trains(journey.get("origin"), journey.get("destination"))
                train_options = matching
                options = [
                    {"id": f"train_{idx+1}", "label_en": f"Option {idx+1}: {t['name_en']}", "label_te": f"ఆప్షన్ {idx+1}: {t['name_te']}", "value": t["id"]}
                    for idx, t in enumerate(matching)
                ]
                options.append({"id": "confirm_back", "label_en": "Back", "label_te": "వెనక్కి", "value": "back"})
            elif prev == "guide":
                branch_data = self.get_branch_data(journey)
                branch_id = branch_data["id"] if branch_data else (journey.get("selected_branch") or "")
                if branch_id == "apollo_ram_nagar":
                    prompt = self.get_prompt("guide_intro_ram_nagar", lang)
                elif branch_id == "apollo_arilova":
                    prompt = self.get_prompt("guide_intro_arilova", lang)
                else:
                    dest_name = self.format_place_name(journey.get("destination"), lang)
                    prompt = (
                        f"మీరు విశాఖపట్నం రైల్వే స్టేషన్‌కు చేరుకున్నారు. {dest_name} వైపు ప్రయాణానికి ఆటో లేదా క్యాబ్ ఎంచుకోవచ్చు."
                        if lang == "te"
                        else f"You have reached Visakhapatnam Railway Station. You can choose an auto or cab to continue toward {dest_name}."
                    )
                last_mile = self.build_last_mile(journey, lang)
                options = [
                    {"id": f"transport_{opt['id']}", "label_en": opt["label_en"], "label_te": opt["label_te"], "value": opt["value"]}
                    for opt in last_mile["transport_options"]
                ]
                options.append({"id": "guide_back", "label_en": "Change Train (Back)", "label_te": "రైలు మార్చండి (వెనక్కి)", "value": "back"})
                options.append({"id": "guide_repeat", "label_en": "Repeat Instructions", "label_te": "సూచనలు మళ్ళీ వినండి", "value": "repeat"})
                options.append({"id": "btn_restart", "label_en": "Restart", "label_te": "రీస్టార్ట్", "value": "restart"})

            return TurnResponse(
                stage=prev if prev in VALID_STAGES else "listen",
                status="ok",
                speech_text=prompt,
                display_text=prompt,
                language=lang,
                journey=journey,
                options=options,
                train_options=train_options,
                last_mile=last_mile,
                previous_stage=stage,
            )

        # 6. In CONFIRM/TRAIN/GUIDE/DONE stage: If user speaks a completely new destination/journey, switch to 'listen'
        if stage in ["confirm", "train", "guide", "done"] and text and action not in ["select_train", "select_transport", "repeat"]:
            extracted_check = extractor.extract(text)
            norm_text_check = text.lower()
            is_aff = action == "confirm" or any(w in norm_text_check for w in AFFIRMATIVE_WORDS)
            is_neg = action == "retry" or any(w in norm_text_check for w in NEGATIVE_WORDS)
            is_bck = action == "back" or any(w in norm_text_check for w in ["back", "వెనక్కి"])
            is_trans = self.get_transport_choice(text) is not None
            # Only reset if user explicitly gave a fresh origin or destination phrase and not picking transport
            if not is_aff and not is_neg and not is_bck and not is_trans and not is_repeat and (extracted_check["origin"] or (extracted_check["destination"] and stage == "confirm")):
                stage = "listen"
                journey = {}

        # 6. STAGE: LISTEN (Initial extraction or filling missing origin/destination)
        if stage == "listen":
            extracted = extractor.extract(text)
            origin: Optional[PlaceMatch] = extracted["origin"]
            destination: Optional[PlaceMatch] = extracted["destination"]

            # Merge with existing partial journey if present
            if not origin and journey.get("origin"):
                origin = PlaceMatch(**journey["origin"])
            if not destination and journey.get("destination"):
                destination = PlaceMatch(**journey["destination"])

            # Check if neither was found
            if not origin and not destination:
                prompt = self.get_prompt("unsupported_destination", lang)
                return TurnResponse(
                    stage="listen",
                    status="error",
                    speech_text=prompt,
                    display_text=prompt,
                    language=lang,
                    journey=journey,
                    error="Location not recognized or unsupported in network.",
                )

            # Check if destination found but origin missing
            if destination and not origin:
                dest_str = self.format_place_name(destination.model_dump(), lang)
                prompt = self.get_prompt("missing_origin", lang, destination=dest_str)
                journey["destination"] = destination.model_dump()
                journey["destination_type"] = destination.type
                return TurnResponse(
                    stage="listen",
                    status="need_clarification",
                    speech_text=prompt,
                    display_text=prompt,
                    language=lang,
                    journey=journey,
                    previous_stage="listen",
                )

            # Check if origin found but destination missing
            if origin and not destination:
                orig_str = self.format_place_name(origin.model_dump(), lang)
                prompt = self.get_prompt("missing_destination", lang, origin=orig_str)
                journey["origin"] = origin.model_dump()
                return TurnResponse(
                    stage="listen",
                    status="need_clarification",
                    speech_text=prompt,
                    display_text=prompt,
                    language=lang,
                    journey=journey,
                    previous_stage="listen",
                )

            # Both origin and destination are present!
            journey["origin"] = origin.model_dump()
            journey["destination"] = destination.model_dump()
            journey["destination_type"] = destination.type

            # Check for ambiguity (e.g. Apollo Hospital Vizag)
            if destination.is_ambiguous and destination.branches:
                prompt = self.get_prompt("ambiguous_apollo_vizag", lang)
                options = [
                    {
                        "id": br["id"],
                        "label_en": br["name_en"],
                        "label_te": br["name_te"],
                        "value": br["name_en"],
                    }
                    for br in destination.branches
                ]
                return TurnResponse(
                    stage="branch",
                    status="need_clarification",
                    speech_text=prompt,
                    display_text=prompt,
                    language=lang,
                    journey=journey,
                    options=options,
                    previous_stage="listen",
                )

            # Not ambiguous -> Move to CONFIRM
            orig_str = self.format_place_name(journey["origin"], lang)
            dest_str = self.format_place_name(journey["destination"], lang)
            prompt = self.get_prompt("confirm_journey", lang, origin=orig_str, destination=dest_str)
            options = [
                {"id": "confirm_yes", "label_en": "Confirm (Yes)", "label_te": "అవును (నిర్ధారించండి)", "value": "yes"},
                {"id": "confirm_retry", "label_en": "Retry (No)", "label_te": "మళ్ళీ ప్రయత్నించండి", "value": "retry"},
                {"id": "confirm_back", "label_en": "Back", "label_te": "వెనక్కి", "value": "back"},
            ]
            return TurnResponse(
                stage="confirm",
                status="ok",
                speech_text=prompt,
                display_text=prompt,
                language=lang,
                journey=journey,
                options=options,
                previous_stage="listen",
            )

        # 7. STAGE: BRANCH (Disambiguating branches for hospitals / landmarks)
        if stage == "branch":
            dest_dict = dict(journey.get("destination") or {})
            raw_branches = dest_dict.get("branches")
            branches = raw_branches if isinstance(raw_branches, list) else None
            if not branches:
                places = load_places_data()
                for p in places:
                    if p.get("id") == dest_dict.get("id") and p.get("branches"):
                        branches = p["branches"]
                        dest_dict["branches"] = branches
                        break
            branches = branches or []
            chosen_branch = extractor.match_branch_only(text or action, branches)

            if not chosen_branch:
                # Prompt again with branch options - journey is PRESERVED!
                prompt = self.get_prompt("invalid_branch_choice", lang)
                options = [
                    {
                        "id": br["id"],
                        "label_en": br["name_en"],
                        "label_te": br["name_te"],
                        "value": br["name_en"],
                    }
                    for br in branches
                    if isinstance(br, dict)
                ]
                return TurnResponse(
                    stage="branch",
                    status="need_clarification",
                    speech_text=prompt,
                    display_text=prompt,
                    language=lang,
                    journey=journey,
                    options=options,
                    previous_stage="listen",
                )

            # Branch confirmed! Update destination
            dest_dict["branch_id"] = chosen_branch["id"]
            dest_dict["branch_name_en"] = chosen_branch["name_en"]
            dest_dict["branch_name_te"] = chosen_branch["name_te"]
            dest_dict["is_ambiguous"] = False
            journey["destination"] = dest_dict
            journey["selected_branch"] = chosen_branch["id"]

            orig_str = self.format_place_name(journey.get("origin"), lang)
            dest_str = self.format_place_name(journey.get("destination"), lang)
            prompt = self.get_prompt("confirm_journey", lang, origin=orig_str, destination=dest_str)
            options = [
                {"id": "confirm_yes", "label_en": "Confirm (Yes)", "label_te": "అవును (నిర్ధారించండి)", "value": "yes"},
                {"id": "confirm_retry", "label_en": "Retry (No)", "label_te": "మళ్ళీ ప్రయత్నించండి", "value": "retry"},
                {"id": "confirm_back", "label_en": "Back", "label_te": "వెనక్కి", "value": "back"},
            ]
            return TurnResponse(
                stage="confirm",
                status="ok",
                speech_text=prompt,
                display_text=prompt,
                language=lang,
                journey=journey,
                options=options,
                previous_stage="branch",
            )

        # 8. STAGE: CONFIRM (User confirms journey -> transitions to 'train')
        if stage == "confirm":
            norm_text = text.lower()
            is_affirmative = action == "confirm" or any(w in norm_text for w in AFFIRMATIVE_WORDS)
            is_negative = action == "retry" or any(w in norm_text for w in NEGATIVE_WORDS)

            if is_affirmative:
                orig_str = self.format_place_name(journey.get("origin"), lang)
                dest_str = self.format_place_name(journey.get("destination"), lang)
                
                # Fetch matching illustrative demo train options
                matching_trains = self.find_matching_trains(journey.get("origin"), journey.get("destination"))
                
                if matching_trains:
                    prompt = self.get_prompt("trains_available", lang, origin=orig_str, destination=dest_str)
                    options = [
                        {
                            "id": f"train_{idx+1}",
                            "label_en": f"Option {idx+1}: {t['name_en']}",
                            "label_te": f"ఆప్షన్ {idx+1}: {t['name_te']}",
                            "value": t["id"]
                        }
                        for idx, t in enumerate(matching_trains)
                    ]
                    options.append({"id": "confirm_back", "label_en": "Back", "label_te": "వెనక్కి", "value": "back"})
                    
                    return TurnResponse(
                        stage="train",
                        status="ok",
                        speech_text=prompt,
                        display_text=prompt,
                        language=lang,
                        journey=journey,
                        options=options,
                        train_options=matching_trains,
                        previous_stage="confirm",
                    )
                else:
                    prompt = self.get_prompt("no_trains_found", lang, origin=orig_str, destination=dest_str)
                    options = [
                        {
                            "id": "btn_plan_supported",
                            "label_en": "Plan Supported Journey (Rajahmundry → Vizag)",
                            "label_te": "మద్దతు ఉన్న ప్రయాణం (రాజమండ్రి → వైజాగ్)",
                            "value": "plan_supported",
                        },
                        {
                            "id": "confirm_retry",
                            "label_en": "Change Route / Retry",
                            "label_te": "మార్గాన్ని మార్చండి / మళ్ళీ ప్రయత్నించండి",
                            "value": "retry",
                        },
                    ]
                    return TurnResponse(
                        stage="confirm",
                        status="need_clarification",
                        speech_text=prompt,
                        display_text=prompt,
                        language=lang,
                        journey=journey,
                        options=options,
                        previous_stage="confirm",
                    )

            if is_negative:
                prompt = self.get_prompt("cancelled_retry", lang)
                return TurnResponse(
                    stage="listen",
                    status="ok",
                    speech_text=prompt,
                    display_text=prompt,
                    language=lang,
                    journey={},
                    previous_stage="confirm",
                )

            # Ambiguous reply during confirm -> re-prompt
            orig_str = self.format_place_name(journey.get("origin"), lang)
            dest_str = self.format_place_name(journey.get("destination"), lang)
            matching = self.find_matching_trains(journey.get("origin"), journey.get("destination"))
            if not matching and journey.get("origin") and journey.get("destination"):
                prompt = self.get_prompt("no_trains_found", lang, origin=orig_str, destination=dest_str)
                options = [
                    {
                        "id": "btn_plan_supported",
                        "label_en": "Plan Supported Journey (Rajahmundry → Vizag)",
                        "label_te": "మద్దతు ఉన్న ప్రయాణం (రాజమండ్రి → వైజాగ్)",
                        "value": "plan_supported",
                    },
                    {
                        "id": "confirm_retry",
                        "label_en": "Change Route / Retry",
                        "label_te": "మార్గాన్ని మార్చండి / మళ్ళీ ప్రయత్నించండి",
                        "value": "retry",
                    },
                ]
                return TurnResponse(
                    stage="confirm",
                    status="need_clarification",
                    speech_text=prompt,
                    display_text=prompt,
                    language=lang,
                    journey=journey,
                    options=options,
                    previous_stage="confirm",
                )

            prompt = self.get_prompt("confirm_journey", lang, origin=orig_str, destination=dest_str)
            options = [
                {"id": "confirm_yes", "label_en": "Confirm (Yes)", "label_te": "అవును", "value": "yes"},
                {"id": "confirm_retry", "label_en": "Retry (No)", "label_te": "మళ్ళీ", "value": "retry"},
                {"id": "confirm_back", "label_en": "Back", "label_te": "వెనక్కి", "value": "back"},
            ]
            return TurnResponse(
                stage="confirm",
                status="need_clarification",
                speech_text=prompt,
                display_text=prompt,
                language=lang,
                journey=journey,
                options=options,
                previous_stage=req.previous_stage,
            )

        # 9. STAGE: TRAIN (User selects a railway journey option)
        if stage == "train":
            matching_trains = self.find_matching_trains(journey.get("origin"), journey.get("destination"))
            chosen_train = self.match_selected_train(text or action, matching_trains)

            if not chosen_train:
                # Invalid selection -> Prompt clarification without losing journey
                prompt = self.get_prompt("invalid_train_selection", lang)
                options = [
                    {
                        "id": f"train_{idx+1}",
                        "label_en": f"Option {idx+1}: {t['name_en']}",
                        "label_te": f"ఆప్షన్ {idx+1}: {t['name_te']}",
                        "value": t["id"]
                    }
                    for idx, t in enumerate(matching_trains)
                ]
                options.append({"id": "confirm_back", "label_en": "Back", "label_te": "వెనక్కి", "value": "back"})

                return TurnResponse(
                    stage="train",
                    status="need_clarification",
                    speech_text=prompt,
                    display_text=prompt,
                    language=lang,
                    journey=journey,
                    options=options,
                    train_options=matching_trains,
                    previous_stage="confirm",
                )

            # Valid train selected! Store in journey preserving all existing fields
            journey["selected_train"] = chosen_train
            branch_data = self.get_branch_data(journey)
            branch_id = branch_data["id"] if branch_data else (journey.get("selected_branch") or "")

            if branch_data:
                journey["selected_branch"] = branch_data["id"]
                if "destination" in journey and isinstance(journey["destination"], dict):
                    journey["destination"]["branch_id"] = branch_data["id"]
                    journey["destination"]["branch_name_en"] = branch_data["name_en"]
                    journey["destination"]["branch_name_te"] = branch_data["name_te"]

            last_mile = self.build_last_mile(journey, lang)
            dest_branch_name = last_mile["destination_branch"]

            # Prompt according to branch
            if branch_id == "apollo_ram_nagar":
                prompt = self.get_prompt("guide_intro_ram_nagar", lang)
            elif branch_id == "apollo_arilova":
                prompt = self.get_prompt("guide_intro_arilova", lang)
            else:
                dest_name = self.format_place_name(journey.get("destination"), lang)
                prompt = (
                    f"మీరు విశాఖపట్నం రైల్వే స్టేషన్‌కు చేరుకున్నారు. {dest_name} వైపు ప్రయాణానికి ఆటో లేదా క్యాబ్ ఎంచుకోవచ్చు."
                    if lang == "te"
                    else f"You have reached Visakhapatnam Railway Station. You can choose an auto or cab to continue toward {dest_name}."
                )

            train_name = chosen_train["name_te"] if lang == "te" else chosen_train["name_en"]
            train_note = f"మీరు {train_name} ఎంచుకున్నారు (డెమో షెడ్యూల్). " if lang == "te" else f"You selected {train_name} (Illustrative Schedule). "
            full_display = f"{train_note}{prompt}"

            options = [
                {"id": f"transport_{opt['id']}", "label_en": opt["label_en"], "label_te": opt["label_te"], "value": opt["value"]}
                for opt in last_mile["transport_options"]
            ]
            options.append({"id": "guide_back", "label_en": "Change Train (Back)", "label_te": "రైలు మార్చండి (వెనక్కి)", "value": "back"})
            options.append({"id": "guide_repeat", "label_en": "Repeat Instructions", "label_te": "సూచనలు మళ్ళీ వినండి", "value": "repeat"})
            options.append({"id": "btn_restart", "label_en": "Restart", "label_te": "రీస్టార్ట్", "value": "restart"})

            return TurnResponse(
                stage="guide",
                status="ok",
                speech_text=prompt,
                display_text=full_display,
                language=lang,
                journey=journey,
                options=options,
                train_options=[chosen_train],
                last_mile=last_mile,
                previous_stage="train",
            )

        # 10. STAGE: GUIDE (Onward Last-Mile Transport Selection)
        if stage == "guide":
            branch_data = self.get_branch_data(journey)
            branch_id = branch_data["id"] if branch_data else (journey.get("selected_branch") or "")
            allowed_transports = branch_data.get("allowed_transports", ["auto", "cab"]) if branch_data else ["auto", "cab"]

            matched_transport = self.get_transport_choice(text or action)

            # Check if user asked for walking to Arilova (significant distance)
            if matched_transport == "walking" and "walking" not in allowed_transports:
                prompt = self.get_prompt("walking_not_recommended_arilova", lang)
                last_mile = self.build_last_mile(journey, lang)
                options = [
                    {"id": f"transport_{opt['id']}", "label_en": opt["label_en"], "label_te": opt["label_te"], "value": opt["value"]}
                    for opt in last_mile["transport_options"]
                ]
                options.append({"id": "guide_back", "label_en": "Change Train (Back)", "label_te": "రైలు మార్చండి (వెనక్కి)", "value": "back"})
                options.append({"id": "guide_repeat", "label_en": "Repeat Instructions", "label_te": "సూచనలు మళ్ళీ వినండి", "value": "repeat"})
                options.append({"id": "btn_restart", "label_en": "Restart", "label_te": "రీస్టార్ట్", "value": "restart"})

                return TurnResponse(
                    stage="guide",
                    status="need_clarification",
                    speech_text=prompt,
                    display_text=prompt,
                    language=lang,
                    journey=journey,
                    options=options,
                    last_mile=last_mile,
                    previous_stage="train",
                )

            # Check if transport was unrecognized or not in allowed list
            if not matched_transport or matched_transport not in allowed_transports:
                prompt = self.get_prompt("invalid_transport_selection", lang)
                last_mile = self.build_last_mile(journey, lang)
                options = [
                    {"id": f"transport_{opt['id']}", "label_en": opt["label_en"], "label_te": opt["label_te"], "value": opt["value"]}
                    for opt in last_mile["transport_options"]
                ]
                options.append({"id": "guide_back", "label_en": "Change Train (Back)", "label_te": "రైలు మార్చండి (వెనక్కి)", "value": "back"})
                options.append({"id": "guide_repeat", "label_en": "Repeat Instructions", "label_te": "సూచనలు మళ్ళీ వినండి", "value": "repeat"})
                options.append({"id": "btn_restart", "label_en": "Restart", "label_te": "రీస్టార్ట్", "value": "restart"})

                return TurnResponse(
                    stage="guide",
                    status="need_clarification",
                    speech_text=prompt,
                    display_text=prompt,
                    language=lang,
                    journey=journey,
                    options=options,
                    last_mile=last_mile,
                    previous_stage="train",
                )

            # Valid transport selected! Advance to DONE stage
            journey["selected_transport"] = matched_transport
            if branch_data:
                journey["selected_branch"] = branch_data["id"]
                if "destination" in journey and isinstance(journey["destination"], dict):
                    journey["destination"]["branch_id"] = branch_data["id"]
                    journey["destination"]["branch_name_en"] = branch_data["name_en"]
                    journey["destination"]["branch_name_te"] = branch_data["name_te"]
            last_mile = self.build_last_mile(journey, lang, matched_transport)
            dirs = last_mile.get("directions") or []
            dirs_formatted = "\n".join([f"{idx+1}. {step}" for idx, step in enumerate(dirs)])
            branch_name = last_mile["destination_branch"]
            t_label = matched_transport.title() if lang == "en" else ("ఆటో" if matched_transport == "auto" else ("క్యాబ్" if matched_transport == "cab" else "కాలినడక"))
            disclaimer = last_mile["disclaimer_en"] if lang == "en" else last_mile["disclaimer_te"]

            display_msg = f"Directions from Visakhapatnam Railway Station to {branch_name} via {t_label}:\n\n{dirs_formatted}\n\n⚠️ {disclaimer}"
            speech_msg = (
                f"You selected {t_label}. Directions to {branch_name}: Step 1: {dirs[0] if dirs else ''}. Step 2: {dirs[1] if len(dirs) > 1 else ''}. Select Open Google Maps to view directions."
                if lang == "en"
                else f"మీరు {t_label} ఎంచుకున్నారు. {branch_name} కు మార్గదర్శకాలు: మొదటిగా: {dirs[0] if dirs else ''}. తర్వాత: {dirs[1] if len(dirs) > 1 else ''}. మ్యాప్ చూడటానికి మీరు 'గూగుల్ మ్యాప్స్‌లో తెరవండి' బటన్ నొక్కవచ్చు."
            )

            options = [
                {"id": "done_repeat", "label_en": "Repeat Instructions", "label_te": "సూచనలు మళ్ళీ వినండి", "value": "repeat"},
                {"id": "done_back", "label_en": "Change Transport (Back)", "label_te": "రవాణా మార్చండి (వెనక్కి)", "value": "back"},
                {"id": "btn_restart", "label_en": "Plan Another Journey (Restart)", "label_te": "మరొక ప్రయాణం (రీస్టార్ట్)", "value": "restart"},
            ]

            return TurnResponse(
                stage="done",
                status="ok",
                speech_text=speech_msg,
                display_text=display_msg,
                language=lang,
                journey=journey,
                options=options,
                last_mile=last_mile,
                previous_stage="guide",
            )

        # 11. STAGE: DONE (Journey Completed - Doorstep Directions)
        if stage == "done":
            selected_t = journey.get("selected_transport") or "auto"
            last_mile = self.build_last_mile(journey, lang, selected_t)
            dirs = last_mile.get("directions") or []
            dirs_formatted = "\n".join([f"{idx+1}. {step}" for idx, step in enumerate(dirs)])
            branch_name = last_mile["destination_branch"]
            t_label = selected_t.title() if lang == "en" else ("ఆటో" if selected_t == "auto" else ("క్యాబ్" if selected_t == "cab" else "కాలినడక"))
            disclaimer = last_mile["disclaimer_en"] if lang == "en" else last_mile["disclaimer_te"]

            display_msg = f"Directions from Visakhapatnam Railway Station to {branch_name} via {t_label}:\n\n{dirs_formatted}\n\n⚠️ {disclaimer}"
            speech_msg = (
                f"Directions to {branch_name} are ready. Step 1: {dirs[0] if dirs else ''}. Select Open Google Maps to view the route."
                if lang == "en"
                else f"{branch_name} కు మార్గదర్శకాలు సిద్ధంగా ఉన్నాయి. రూట్ చూడటానికి 'గూగుల్ మ్యాప్స్‌లో తెరవండి' బటన్ నొక్కండి."
            )

            options = [
                {"id": "done_repeat", "label_en": "Repeat Instructions", "label_te": "సూచనలు మళ్ళీ వినండి", "value": "repeat"},
                {"id": "done_back", "label_en": "Change Transport (Back)", "label_te": "రవాణా మార్చండి (వెనక్కి)", "value": "back"},
                {"id": "btn_restart", "label_en": "Plan Another Journey (Restart)", "label_te": "మరొక ప్రయాణం (రీస్టార్ట్)", "value": "restart"},
            ]

            return TurnResponse(
                stage="done",
                status="ok",
                speech_text=speech_msg,
                display_text=display_msg,
                language=lang,
                journey=journey,
                options=options,
                last_mile=last_mile,
                previous_stage="guide",
            )


# Singleton instance
engine = ConversationEngine()
