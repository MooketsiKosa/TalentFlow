from __future__ import annotations

import asyncio
from dataclasses import dataclass

import config
from talentflow.models import STAGES, Candidate, Job


@dataclass
class DashboardStats:
    total_candidates: int
    open_jobs: int
    interviews: int
    hires: int
    pipeline: dict[str, int]


class TalentService:
    """Holds cached candidates and jobs and wraps every API call the UI needs."""

    def __init__(self, client):
        self._client = client
        self._candidates: list[Candidate] = []
        self._jobs: list[Job] = []
        self.loaded = False

    async def load(self, force: bool = False) -> None:
        """Fetch both resources once; pass force=True to reload."""
        if self.loaded and not force:
            return
        raw_candidates, raw_jobs = await asyncio.gather(
            self._client.get_all(config.CANDIDATES_RESOURCE),
            self._client.get_all(config.JOBS_RESOURCE),
        )
        self._candidates = [Candidate.from_api(r) for r in raw_candidates]
        self._jobs = [Job.from_api(r) for r in raw_jobs]
        self.loaded = True

    @property
    def candidates(self) -> list[Candidate]:
        return list(self._candidates)

    @property
    def jobs(self) -> list[Job]:
        return list(self._jobs)

    def search_candidates(self, query: str = "", stage: str = "All") -> list[Candidate]:
        """Filter by stage first, then by search text."""
        results = self._candidates
        if stage != "All":
            results = [c for c in results if c.stage == stage]
        if query.strip():
            results = [c for c in results if c.matches(query)]
        return list(results)

    async def add_candidate(self, candidate: Candidate) -> Candidate:
        data = await self._client.create(config.CANDIDATES_RESOURCE, candidate.to_payload())
        created = Candidate.from_api(data)
        self._candidates.append(created)
        return created

    async def update_candidate(self, candidate: Candidate) -> Candidate:
        data = await self._client.update(
            config.CANDIDATES_RESOURCE, candidate.id, candidate.to_payload()
        )
        updated = Candidate.from_api(data)
        self._replace(self._candidates, updated)
        return updated

    async def delete_candidate(self, candidate_id: str) -> None:
        await self._client.delete(config.CANDIDATES_RESOURCE, candidate_id)
        self._candidates = [c for c in self._candidates if c.id != candidate_id]

    async def advance_candidate(self, candidate_id: str) -> Candidate:
        """Move a candidate to the next pipeline stage."""
        current = next((c for c in self._candidates if c.id == candidate_id), None)
        if current is None or current.next_stage is None:
            raise ValueError("This candidate cannot be advanced any further.")
        moved = Candidate(**{**current.__dict__, "stage": current.next_stage})
        return await self.update_candidate(moved)

    def filter_jobs(self, status: str = "All") -> list[Job]:
        if status == "All":
            return list(self._jobs)
        return [j for j in self._jobs if j.status == status.lower()]

    async def add_job(self, job: Job) -> Job:
        data = await self._client.create(config.JOBS_RESOURCE, job.to_payload())
        created = Job.from_api(data)
        self._jobs.append(created)
        return created

    async def update_job(self, job: Job) -> Job:
        data = await self._client.update(config.JOBS_RESOURCE, job.id, job.to_payload())
        updated = Job.from_api(data)
        self._replace(self._jobs, updated)
        return updated

    async def delete_job(self, job_id: str) -> None:
        await self._client.delete(config.JOBS_RESOURCE, job_id)
        self._jobs = [j for j in self._jobs if j.id != job_id]

    async def set_job_open(self, job_id: str, is_open: bool) -> Job:
        current = next((j for j in self._jobs if j.id == job_id), None)
        if current is None:
            raise ValueError("Job not found.")
        changed = Job(**{**current.__dict__, "status": "open" if is_open else "closed"})
        return await self.update_job(changed)

    def applicant_count(self, job: Job) -> int:
        """Applicants are candidates whose role matches the job title."""
        title = job.title.strip().lower()
        return sum(1 for c in self._candidates if c.role.strip().lower() == title)

    def stats(self) -> DashboardStats:
        """Totals and per-stage counts for the dashboard."""
        pipeline = {stage: 0 for stage in STAGES}
        for c in self._candidates:
            pipeline[c.stage] += 1
        return DashboardStats(
            total_candidates=len(self._candidates),
            open_jobs=sum(1 for j in self._jobs if j.is_open),
            interviews=pipeline["Interview"],
            hires=pipeline["Hired"],
            pipeline=pipeline,
        )

    @staticmethod
    def _replace(items: list, updated) -> None:
        for i, item in enumerate(items):
            if item.id == updated.id:
                items[i] = updated
                return
        items.append(updated)
