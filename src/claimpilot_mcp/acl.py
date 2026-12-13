"""Anti-corruption layer: SinistraNet (French legacy schema) -> ClaimPilot domain model.

Every decision here traces back to a finding in claimpilot-discovery/findings/api-gap-report.md:
- dd/mm/yyyy dates           -> ISO 8601                 (format mismatch, high)
- French field names         -> English domain names
- iban_tiers, titulaire      -> dropped                   (personal data, minimisation)
- enums drift over time      -> open enums: unknown values kept, flagged, never crash
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

KNOWN_LOSS_TYPES = {"COLLISION", "STATIONNEMENT", "BRIS_DE_GLACE", "VOL", "INCENDIE", "CATASTROPHE_NATURELLE"}
LOSS_TYPE_EN = {"COLLISION": "collision", "STATIONNEMENT": "parking_damage", "BRIS_DE_GLACE": "glass_breakage",
                "VOL": "theft", "INCENDIE": "fire", "CATASTROPHE_NATURELLE": "natural_disaster"}
STATUS_EN = {"OUVERT": "open", "EN_EXPERTISE": "under_assessment", "CLOS": "closed", "REFUSE": "rejected"}
FORMULA_EN = {"TIERS": "third_party", "TIERS_PLUS": "third_party_plus", "TOUS_RISQUES": "comprehensive"}
DROPPED_FIELDS = {"iban_tiers", "titulaire"}


class Claim(BaseModel):
    claim_id: str
    policy_id: str
    loss_date: str = Field(description="ISO 8601 date")
    reported_date: str = Field(description="ISO 8601 date")
    loss_type: str = Field(description="collision, parking_damage, glass_breakage, theft, fire, natural_disaster, "
                                       "or unknown:<LEGACY_VALUE>")
    legacy_loss_type: str
    circumstances: str
    estimated_amount_eur: float
    settled_amount_eur: float | None = None
    status: str
    garage_id: str | None = None
    attachments: list[str] = []
    warnings: list[str] = []


class Policy(BaseModel):
    policy_id: str
    start_date: str
    formula: str
    legacy_formula: str
    deductible_eur: int
    options: list[str]
    vehicle: str
    bonus_malus: float
    status: str
    warnings: list[str] = []


class Garage(BaseModel):
    garage_id: str
    name: str
    city: str
    labour_rate_eur: int
    approved: bool
    weekly_capacity: int


def iso(fr_date: str | None) -> str | None:
    if not fr_date:
        return None
    return datetime.strptime(fr_date, "%d/%m/%Y").date().isoformat()


def _open_enum(value: str, mapping: dict[str, str], name: str, warnings: list[str]) -> str:
    if value in mapping:
        return mapping[value]
    warnings.append(f"Unknown {name} value '{value}' from legacy system; passed through unmapped.")
    return f"unknown:{value}"


def to_claim(raw: dict[str, Any]) -> Claim:
    w: list[str] = []
    return Claim(
        claim_id=raw["num_sinistre"],
        policy_id=raw["num_police"],
        loss_date=iso(raw["date_survenance"]),
        reported_date=iso(raw["date_declaration"]),
        loss_type=_open_enum(raw["type_sinistre"], LOSS_TYPE_EN, "loss type", w),
        legacy_loss_type=raw["type_sinistre"],
        circumstances=raw.get("circonstances", ""),
        estimated_amount_eur=raw["montant_estime_eur"],
        settled_amount_eur=raw.get("montant_regle_eur"),
        status=_open_enum(raw["statut"], STATUS_EN, "status", w),
        garage_id=raw.get("garage_id"),
        attachments=list(raw.get("pieces") or []),
        warnings=w,
    )


def to_policy(raw: dict[str, Any]) -> Policy:
    w: list[str] = []
    return Policy(
        policy_id=raw["num_police"],
        start_date=iso(raw["date_effet"]),
        formula=_open_enum(raw["formule"], FORMULA_EN, "formula", w),
        legacy_formula=raw["formule"],
        deductible_eur=raw["franchise_eur"],
        options=list(raw.get("options") or []),
        vehicle=raw.get("vehicule", ""),
        bonus_malus=raw.get("bonus_malus", 1.0),
        status="active" if raw.get("statut") == "ACTIVE" else ("terminated" if raw.get("statut") == "RESILIEE"
                                                                else f"unknown:{raw.get('statut')}"),
        warnings=w,
    )


def to_garage(raw: dict[str, Any]) -> Garage:
    return Garage(garage_id=raw["garage_id"], name=raw["nom"], city=raw["ville"],
                  labour_rate_eur=raw["taux_horaire_eur"], approved=raw["agree"],
                  weekly_capacity=raw["capacite_semaine"])
