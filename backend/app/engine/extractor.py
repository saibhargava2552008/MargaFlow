"""Rule-Based Journey Extraction Engine.

Extracts origin, destination, destination type, and ambiguity status
from Telugu and English passenger input without relying on an LLM.
"""
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from backend.app.models.journey import PlaceMatch

DATA_DIR = Path(__file__).resolve().parent.parent.parent.parent / "data"
PLACES_FILE = DATA_DIR / "places.json"


def load_places_data() -> List[Dict]:
    """Loads place and station data from local JSON."""
    if not PLACES_FILE.exists():
        return []
    with open(PLACES_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("places", [])


class JourneyExtractor:
    def __init__(self):
        self.places = load_places_data()

    def normalize(self, text: str) -> str:
        """Normalizes input text for resilient matching."""
        if not text:
            return ""
        # Lowercase and remove punctuation except hyphens
        text = text.lower()
        text = re.sub(r"[?!.,;:।\n\r\t]", " ", text)
        return " ".join(text.split())

    def match_place(self, segment: str) -> Optional[Tuple[PlaceMatch, str]]:
        """Matches a segment of text against known place aliases.
        
        Returns (PlaceMatch, matched_alias) or None.
        """
        normalized_segment = self.normalize(segment)
        if not normalized_segment:
            return None

        best_match = None
        longest_alias_len = 0

        for place in self.places:
            for alias in place.get("aliases", []):
                norm_alias = self.normalize(alias)
                # Word boundary or substring match
                pattern = r"(?:^|\s)" + re.escape(norm_alias) + r"(?:$|\s|కి|కు|లోని|లొ)"
                if re.search(pattern, normalized_segment) or norm_alias in normalized_segment:
                    if len(norm_alias) > longest_alias_len:
                        longest_alias_len = len(norm_alias)
                        
                        # Check if specific branch is already mentioned
                        matched_branch = None
                        if place.get("is_ambiguous") and place.get("branches"):
                            for br in place["branches"]:
                                for br_alias in br.get("aliases", []):
                                    norm_br_alias = self.normalize(br_alias)
                                    if norm_br_alias in normalized_segment:
                                        matched_branch = br
                                        break
                                if matched_branch:
                                    break

                        if matched_branch:
                            match = PlaceMatch(
                                id=place["id"],
                                name_en=place["name_en"],
                                name_te=place["name_te"],
                                type=place["type"],
                                code=place.get("code"),
                                nearest_station=place.get("nearest_station"),
                                city_id=place.get("city_id"),
                                is_ambiguous=False,
                                branch_id=matched_branch["id"],
                                branch_name_en=matched_branch["name_en"],
                                branch_name_te=matched_branch["name_te"],
                                branches=place.get("branches"),
                            )
                        else:
                            match = PlaceMatch(
                                id=place["id"],
                                name_en=place["name_en"],
                                name_te=place["name_te"],
                                type=place["type"],
                                code=place.get("code"),
                                nearest_station=place.get("nearest_station"),
                                city_id=place.get("city_id"),
                                is_ambiguous=place.get("is_ambiguous", False),
                                branches=place.get("branches"),
                            )
                        best_match = (match, norm_alias)

        return best_match

    def match_branch_only(self, text: str, branches: Optional[List[Dict]]) -> Optional[Dict]:
        """Matches user input specifically against branch options (e.g. Arilova vs Ram Nagar)."""
        if not text or not branches or not isinstance(branches, list):
            return None
        norm = self.normalize(text)
        
        # Check numerical index (e.g. '1', '2', 'first', 'second')
        if norm in ["1", "one", "first", "ఒకటి", "మొదటిది"]:
            return branches[0] if len(branches) > 0 else None
        if norm in ["2", "two", "second", "రెండు", "రెండవది"]:
            return branches[1] if len(branches) > 1 else None

        for br in branches:
            if not isinstance(br, dict):
                continue
            for alias in br.get("aliases", []):
                norm_alias = self.normalize(alias)
                if norm_alias in norm:
                    return br
        return None

    def extract(self, text: str) -> Dict[str, Optional[PlaceMatch]]:
        """Extracts origin and destination from Telugu or English text."""
        norm_text = self.normalize(text)
        origin_match: Optional[PlaceMatch] = None
        destination_match: Optional[PlaceMatch] = None

        # 1. Check Telugu Delimiters: నుండి / నుంచి (From)
        te_delimiters = ["నుండి", "నుంచి", "నుండీ", "నుంచీ"]
        found_te_delim = None
        for delim in te_delimiters:
            if delim in norm_text:
                found_te_delim = delim
                break

        if found_te_delim:
            parts = norm_text.split(found_te_delim, 1)
            left_part = parts[0].strip()
            right_part = parts[1].strip()

            m_origin = self.match_place(left_part)
            if m_origin:
                origin_match = m_origin[0]

            m_dest = self.match_place(right_part)
            if m_dest:
                destination_match = m_dest[0]

            # If destination not in right_part, check whole text
            if not destination_match:
                m_all = self.match_place(norm_text)
                if m_all and (not origin_match or m_all[0].id != origin_match.id):
                    destination_match = m_all[0]

            return {
                "origin": origin_match,
                "destination": destination_match,
                "destination_type": destination_match.type if destination_match else None,
            }

        # 2. English Patterns using regex
        # Pattern A: from <X> to <Y> (e.g. "I want to travel from Secunderabad to Visakhapatnam")
        m_from_to = re.search(r"\bfrom\s+(.+?)\s+\bto\s+(.+)$", norm_text)
        if m_from_to:
            orig_candidate = m_from_to.group(1).strip()
            dest_candidate = m_from_to.group(2).strip()
            m_orig = self.match_place(orig_candidate)
            m_dest = self.match_place(dest_candidate)
            if m_orig:
                origin_match = m_orig[0]
            if m_dest:
                destination_match = m_dest[0]
            if origin_match or destination_match:
                return {
                    "origin": origin_match,
                    "destination": destination_match,
                    "destination_type": destination_match.type if destination_match else None,
                }

        # Pattern B: to <Y> from <X> (e.g. "I want to go to Vizag from Secunderabad")
        m_to_from = re.search(r"\bto\s+(.+?)\s+\bfrom\s+(.+)$", norm_text)
        if m_to_from:
            dest_candidate = m_to_from.group(1).strip()
            orig_candidate = m_to_from.group(2).strip()
            m_orig = self.match_place(orig_candidate)
            m_dest = self.match_place(dest_candidate)
            if m_orig:
                origin_match = m_orig[0]
            if m_dest:
                destination_match = m_dest[0]
            if origin_match or destination_match:
                return {
                    "origin": origin_match,
                    "destination": destination_match,
                    "destination_type": destination_match.type if destination_match else None,
                }

        # Pattern C: <X> to <Y> (e.g. "Secunderabad to Vizag")
        m_x_to_y = re.search(r"^(.+?)\s+\bto\s+(.+)$", norm_text)
        if m_x_to_y:
            orig_candidate = m_x_to_y.group(1).strip()
            dest_candidate = m_x_to_y.group(2).strip()
            m_orig = self.match_place(orig_candidate)
            m_dest = self.match_place(dest_candidate)
            if m_orig:
                origin_match = m_orig[0]
            if m_dest:
                destination_match = m_dest[0]
            if origin_match or destination_match:
                return {
                    "origin": origin_match,
                    "destination": destination_match,
                    "destination_type": destination_match.type if destination_match else None,
                }

        # Pattern D: to <Y> (missing origin, e.g. "to Vizag")
        m_to_only = re.search(r"\bto\s+(.+)$", norm_text)
        if m_to_only:
            dest_candidate = m_to_only.group(1).strip()
            m_dest = self.match_place(dest_candidate)
            if m_dest:
                destination_match = m_dest[0]
                return {
                    "origin": None,
                    "destination": destination_match,
                    "destination_type": destination_match.type,
                }

        # Pattern E: from <X> (missing destination, e.g. "from Secunderabad")
        m_from_only = re.search(r"\bfrom\s+(.+)$", norm_text)
        if m_from_only:
            orig_candidate = m_from_only.group(1).strip()
            m_orig = self.match_place(orig_candidate)
            if m_orig:
                origin_match = m_orig[0]
                return {
                    "origin": origin_match,
                    "destination": None,
                    "destination_type": None,
                }

        # 3. Positional scan across entire text
        # If user speaks without prepositions e.g. "Secunderabad Vizag" or "విశాఖపట్నం వెళ్ళాలి"
        found_matches: List[Tuple[int, PlaceMatch]] = []
        for place in self.places:
            for alias in place.get("aliases", []):
                norm_alias = self.normalize(alias)
                idx = norm_text.find(norm_alias)
                if idx != -1:
                    match_obj = self.match_place(norm_alias)
                    if match_obj:
                        found_matches.append((idx, match_obj[0]))
                    break

        # Sort matches by position in text
        found_matches.sort(key=lambda x: x[0])
        unique_matches: List[PlaceMatch] = []
        seen_ids = set()
        for _, p in found_matches:
            if p.id not in seen_ids:
                seen_ids.add(p.id)
                unique_matches.append(p)

        if len(unique_matches) >= 2:
            origin_match = unique_matches[0]
            destination_match = unique_matches[1]
        elif len(unique_matches) == 1:
            destination_match = unique_matches[0]

        return {
            "origin": origin_match,
            "destination": destination_match,
            "destination_type": destination_match.type if destination_match else None,
        }


# Singleton instance
extractor = JourneyExtractor()
