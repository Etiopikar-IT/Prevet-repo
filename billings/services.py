# billings/services.py
from django.db import transaction

from accounts.models import JobSeekerProfile
from jobs.models import Job
from .models import ApplicantRequest


EXPERIENCE_ORDER = {
    "INTERN": 0,
    "JUNIOR": 1,
    "MID": 2,
    "SENIOR": 3,
    "LEAD": 4,
    "PRINCIPAL": 5,
}


def _experience_at_least(level: str) -> list[str]:
    if not level or level not in EXPERIENCE_ORDER:
        return list(EXPERIENCE_ORDER.keys())
    min_rank = EXPERIENCE_ORDER[level]
    return [lvl for lvl, rank in EXPERIENCE_ORDER.items() if rank >= min_rank]


def _parse_skills(raw: str) -> list[str]:
    if not raw:
        return []
    return [s.strip().lower() for s in raw.split(",") if s.strip()]


def _matches(profile: JobSeekerProfile, req: ApplicantRequest) -> bool:
    """Hard filter — all non-empty requirement fields must match."""
    if req.required_category and profile.category != req.required_category:
        return False
    if req.required_sector and profile.sector != req.required_sector:
        return False
    if req.required_role and profile.role != req.required_role:
        return False
    if req.required_work_mode and profile.work_mode != req.required_work_mode:
        return False
    if req.required_career_status and profile.career_status != req.required_career_status:
        return False
    if req.required_location and profile.location != req.required_location:
        return False
    if req.min_experience_level:
        allowed = set(_experience_at_least(req.min_experience_level))
        if profile.experience_level not in allowed:
            return False

    required_skills = _parse_skills(req.required_skills)
    if required_skills:
        candidate_skills = _parse_skills(profile.skills)
        if not all(skill in candidate_skills for skill in required_skills):
            return False

    return True


def _score(profile: JobSeekerProfile, req: ApplicantRequest) -> int:
    """Soft score — free-text keyword matches. Only used for ordering."""
    if not req.requirements:
        return 0
    tokens = [
        t.strip().lower()
        for t in req.requirements.replace(",", " ").split()
        if len(t.strip()) > 2
    ]
    if not tokens:
        return 0
    haystack = " ".join([
        profile.professional_title or "",
        profile.role or "",
        profile.skills or "",
        profile.about or "",
        profile.experience or "",
        profile.education or "",
    ]).lower()
    return sum(1 for t in tokens if t in haystack)


def _base_pool():
    """
    The pool of candidates eligible to be sold:
    - JobSeekerProfile with approval_status=APPROVED
    - Excludes anyone already attached to an APPROVED request
    """
    already_released = (
        JobSeekerProfile.objects
        .filter(released_to_requests__status="APPROVED")
        .values_list("id", flat=True)
    )
    return (
        JobSeekerProfile.objects
        .filter(approval_status="APPROVED")
        .exclude(id__in=already_released)
    )


def available_shortlisted_count(job=None, req=None) -> int:
    """
    Count APPROVED candidates not yet sold that match `req`'s filters.
    `job` kept in signature for API compatibility — not used anymore.
    """
    pool = _base_pool()
    if req is None:
        return pool.count()
    return sum(1 for p in pool if _matches(p, req))


def release_applicants(req: ApplicantRequest):
    """
    Pick up to `req.applicant_count` approved candidates that match
    `req`'s requirements, best-matching first. Excludes candidates
    already released to other approved requests. Returns the list
    of JobSeekerProfile objects attached.
    """
    pool = list(_base_pool())
    matching = [p for p in pool if _matches(p, req)]
    matching.sort(key=lambda p: (-_score(p, req), p.created_at))

    picked = matching[: req.applicant_count]

    with transaction.atomic():
        req.released_applicants.set(picked)

    return picked