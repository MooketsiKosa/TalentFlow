from __future__ import annotations

from dataclasses import dataclass, field

STAGES = ["Applied", "Screening", "Interview", "Offer", "Hired", "Rejected"]
FORWARD_STAGES = STAGES[:5]


def _to_int(value, default: int = 0, minimum: int = 0) -> int:
    """Convert API values (which may be strings) to a non-negative int."""
    try:
        return max(minimum, int(float(value)))
    except (TypeError, ValueError):
        return default


@dataclass
class Candidate:
    name: str
    email: str = ""
    role: str = ""
    location: str = ""
    skills: list[str] = field(default_factory=list)
    stage: str = "Applied"
    rating: int = 0
    notes: str = ""
    id: str | None = None

    @classmethod
    def from_api(cls, data: dict) -> "Candidate":
        """Build a Candidate from a MockAPI record; skills may arrive as text or a list."""
        raw = data.get("skills", "")
        if isinstance(raw, str):
            skills = [s.strip() for s in raw.split(",") if s.strip()]
        elif isinstance(raw, list):
            skills = [str(s).strip() for s in raw if str(s).strip()]
        else:
            skills = []
        stage = data.get("stage")
        return cls(
            id=str(data["id"]) if data.get("id") is not None else None,
            name=str(data.get("name", "")),
            email=str(data.get("email", "")),
            role=str(data.get("role", "")),
            location=str(data.get("location", "")),
            skills=skills,
            stage=stage if stage in STAGES else "Applied",
            rating=min(5, _to_int(data.get("rating"))),
            notes=str(data.get("notes", "")),
        )

    def to_payload(self) -> dict:
        """Fields to send to MockAPI (skills are stored as comma-separated text)."""
        return {
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "location": self.location,
            "skills": ", ".join(self.skills),
            "stage": self.stage,
            "rating": self.rating,
            "notes": self.notes,
        }

    @property
    def next_stage(self) -> str | None:
        if self.stage in FORWARD_STAGES:
            i = FORWARD_STAGES.index(self.stage)
            if i + 1 < len(FORWARD_STAGES):
                return FORWARD_STAGES[i + 1]
        return None

    def matches(self, query: str) -> bool:
        """True if every word in the query appears somewhere in the candidate's details."""
        haystack = " ".join(
            [self.name, self.email, self.role, self.location, *self.skills]
        ).lower()
        return all(term in haystack for term in query.lower().split())


@dataclass
class Job:
    title: str
    department: str = ""
    location: str = ""
    openings: int = 1
    status: str = "open"
    id: str | None = None

    @classmethod
    def from_api(cls, data: dict) -> "Job":
        """Build a Job from a MockAPI record."""
        status = str(data.get("status", "open")).lower()
        return cls(
            id=str(data["id"]) if data.get("id") is not None else None,
            title=str(data.get("title", "")),
            department=str(data.get("department", "")),
            location=str(data.get("location", "")),
            openings=_to_int(data.get("openings"), default=1),
            status="closed" if status == "closed" else "open",
        )

    def to_payload(self) -> dict:
        return {
            "title": self.title,
            "department": self.department,
            "location": self.location,
            "openings": self.openings,
            "status": self.status,
        }

    @property
    def is_open(self) -> bool:
        return self.status == "open"
