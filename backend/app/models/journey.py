"""Data models for Journey Understanding and Turn Engine."""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class PlaceMatch(BaseModel):
    id: str
    name_en: str
    name_te: str
    type: str  # station | city | hospital | landmark
    code: Optional[str] = None
    nearest_station: Optional[str] = None
    city_id: Optional[str] = None
    branch_id: Optional[str] = None
    branch_name_en: Optional[str] = None
    branch_name_te: Optional[str] = None
    is_ambiguous: bool = False
    branches: Optional[List[Dict[str, Any]]] = None

    def display_name(self, lang: str = "te") -> str:
        base = self.name_te if lang == "te" else self.name_en
        if self.branch_name_en or self.branch_name_te:
            br = self.branch_name_te if lang == "te" else self.branch_name_en
            return f"{base} ({br})"
        return base


class TrainOption(BaseModel):
    id: str
    train_number: str
    name_en: str
    name_te: str
    origin_code: str
    origin_name_en: str
    origin_name_te: str
    destination_code: str
    destination_name_en: str
    destination_name_te: str
    departure_time: str
    arrival_time: str
    duration: str
    data_status: str = "demo"  # 'demo' | 'verified'
    data_source: str
    last_verified: str
    demo_disclaimer_en: str = "DEMO DATA — NOT LIVE RAILWAY INFORMATION"
    demo_disclaimer_te: str = "డెమో సమాచారం — లైవ్ రైల్వే సమాచారం కాదు"
    frequency: Optional[str] = "Daily"
    aliases: Optional[List[str]] = None


class JourneyData(BaseModel):
    origin: Optional[PlaceMatch] = None
    destination: Optional[PlaceMatch] = None
    destination_type: Optional[str] = None
    selected_branch: Optional[str] = None
    selected_train: Optional[Dict[str, Any]] = None
    is_ambiguous: bool = False


class TurnOption(BaseModel):
    id: str
    label_en: str
    label_te: str
    value: str


class TurnRequest(BaseModel):
    text: str = ""
    language: str = "te"  # 'te' or 'en'
    stage: str = "listen"  # 'listen' | 'confirm' | 'branch' | 'train' | 'guide' | 'done'
    action: Optional[str] = None  # 'confirm' | 'retry' | 'back' | 'restart' | 'repeat' | 'select_train' | 'select_transport'
    journey: Optional[Dict[str, Any]] = None
    previous_stage: Optional[str] = None


class TurnResponse(BaseModel):
    stage: str
    status: str  # 'ok' | 'need_clarification' | 'error'
    speech_text: str
    display_text: str
    language: str
    journey: Optional[Dict[str, Any]] = None
    options: Optional[List[Dict[str, Any]]] = None
    train_options: Optional[List[Dict[str, Any]]] = None
    last_mile: Optional[Dict[str, Any]] = None
    previous_stage: Optional[str] = None
    error: Optional[str] = None
