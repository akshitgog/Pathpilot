"""Unit tests for deterministic skill-gap analysis, Not Assessed vs 0%, and readiness."""

from uuid import uuid4

from app.engine.skill_gap import (
    SkillRequirementInput,
    StudentSkillInput,
    compute_skill_analysis,
)


def test_not_assessed_is_distinct_from_zero_proficiency() -> None:
    req_not_assessed = SkillRequirementInput(
        skill_id="s-unassessed",
        skill_slug="arrays-strings",
        skill_name="Arrays & Strings",
        category="dsa",
        required_level=90,
        priority_weight=0.95,
        is_mandatory=True,
    )
    req_zero = SkillRequirementInput(
        skill_id="s-zero",
        skill_slug="python",
        skill_name="Python",
        category="programming",
        required_level=80,
        priority_weight=0.80,
        is_mandatory=True,
    )

    student_skills = [
        # s-unassessed omitted completely -> treated as not_assessed
        StudentSkillInput(
            skill_id="s-zero",
            proficiency_level=0,
            assessment_status="verified_quiz",
        ),
    ]

    result = compute_skill_analysis([req_not_assessed, req_zero], student_skills)
    by_id = {item.skill_id: item for item in result.items}

    unassessed_item = by_id["s-unassessed"]
    assert unassessed_item.current_level is None
    assert unassessed_item.assessment_status == "not_assessed"
    assert unassessed_item.needs_assessment is True
    assert unassessed_item.skill_gap == 90

    zero_item = by_id["s-zero"]
    assert zero_item.current_level == 0
    assert zero_item.assessment_status == "verified_quiz"
    assert zero_item.needs_assessment is False
    assert zero_item.skill_gap == 80

    assert result.not_assessed_count == 1
    assert result.assessed_count == 1
    assert result.verified_count == 1
    assert result.overall_readiness_percent == 0.0


def test_explicit_not_assessed_status_keeps_current_level_none() -> None:
    req = SkillRequirementInput(
        skill_id=uuid4(),
        skill_slug="sql-dbms",
        skill_name="SQL & DBMS",
        required_level=75,
        priority_weight=0.85,
        is_mandatory=True,
    )
    student = StudentSkillInput(
        skill_id=req.skill_id,
        proficiency_level=0,
        assessment_status="not_assessed",
    )

    result = compute_skill_analysis([req], [student])
    item = result.items[0]
    assert item.current_level is None
    assert item.assessment_status == "not_assessed"
    assert item.needs_assessment is True
    assert item.skill_gap == 75
    assert item.priority_bucket == "critical_gap"


def test_priority_buckets_weighted_readiness_and_clamping() -> None:
    reqs = [
        SkillRequirementInput(
            skill_id="crit",
            skill_slug="dsa",
            skill_name="DSA",
            required_level=90,
            priority_weight=0.50,
            is_mandatory=True,
        ),
        SkillRequirementInput(
            skill_id="focus",
            skill_slug="dbms",
            skill_name="DBMS",
            required_level=80,
            priority_weight=0.20,
            is_mandatory=False,
        ),
        SkillRequirementInput(
            skill_id="track",
            skill_slug="git",
            skill_name="Git",
            required_level=80,
            priority_weight=0.15,
            is_mandatory=True,
        ),
        SkillRequirementInput(
            skill_id="exceed",
            skill_slug="python",
            skill_name="Python",
            required_level=70,
            priority_weight=0.15,
            is_mandatory=True,
        ),
    ]
    student_skills = [
        StudentSkillInput(skill_id="crit", proficiency_level=20, assessment_status="verified_quiz"),
        StudentSkillInput(
            skill_id="focus", proficiency_level=50, assessment_status="self_reported"
        ),
        StudentSkillInput(skill_id="track", proficiency_level=70, assessment_status="verified_quiz"),
        StudentSkillInput(
            skill_id="exceed", proficiency_level=95, assessment_status="verified_quiz"
        ),
    ]

    result = compute_skill_analysis(reqs, student_skills)
    by_id = {item.skill_id: item for item in result.items}

    assert by_id["crit"].skill_gap == 70
    assert by_id["crit"].priority_bucket == "critical_gap"

    assert by_id["focus"].skill_gap == 30
    assert by_id["focus"].priority_bucket == "focus_next"

    assert by_id["track"].skill_gap == 10
    assert by_id["track"].priority_bucket == "on_track"

    assert by_id["exceed"].skill_gap == 0
    assert by_id["exceed"].priority_bucket == "exceeds"
    assert by_id["exceed"].readiness_percent == 100.0

    # Weighted readiness:
    # 0.50*(20/90) + 0.20*(50/80) + 0.15*(70/80) + 0.15*(1.0)
    expected = round(
        (0.50 * (20 / 90) + 0.20 * (50 / 80) + 0.15 * (70 / 80) + 0.15 * 1.0) * 100.0, 2
    )
    assert result.overall_readiness_percent == expected
    assert [i.priority_bucket for i in result.items] == [
        "critical_gap",
        "focus_next",
        "on_track",
        "exceeds",
    ]


def test_skill_prerequisite_readiness_flags() -> None:
    reqs = [
        SkillRequirementInput(
            skill_id="prog",
            skill_slug="programming-fundamentals",
            skill_name="Programming Fundamentals",
            required_level=80,
            priority_weight=0.90,
            is_mandatory=True,
        ),
        SkillRequirementInput(
            skill_id="trees",
            skill_slug="trees-graphs",
            skill_name="Trees & Graphs",
            required_level=85,
            priority_weight=0.90,
            is_mandatory=True,
        ),
    ]
    # trees requires prog; also test an external prereq (linux)
    edges = [
        ("trees", "prog"),
        ("trees", "linux"),
    ]
    student_skills = [
        StudentSkillInput(skill_id="prog", proficiency_level=65, assessment_status="verified_quiz"),
        StudentSkillInput(skill_id="trees", proficiency_level=20, assessment_status="self_reported"),
        # linux is missing
    ]

    result = compute_skill_analysis(
        reqs,
        student_skills,
        skill_prerequisites=edges,
        skill_names={"linux": "Linux & Shell"},
    )
    by_id = {item.skill_id: item for item in result.items}

    assert by_id["prog"].prerequisites_met is True
    assert by_id["trees"].prerequisites_met is False
    assert by_id["trees"].missing_prerequisite_skill_ids == ["linux"]
    assert by_id["trees"].missing_prerequisite_names == ["Linux & Shell"]

    # Now satisfy linux >= 50
    student_skills.append(
        StudentSkillInput(skill_id="linux", proficiency_level=55, assessment_status="verified_quiz")
    )
    result2 = compute_skill_analysis(
        reqs,
        student_skills,
        skill_prerequisites=edges,
        skill_names={"linux": "Linux & Shell"},
    )
    by_id2 = {item.skill_id: item for item in result2.items}
    assert by_id2["trees"].prerequisites_met is True
    assert by_id2["trees"].missing_prerequisite_skill_ids == []


def test_empty_requirements_returns_zero_readiness() -> None:
    result = compute_skill_analysis([], [])
    assert result.total_skills == 0
    assert result.overall_readiness_percent == 0.0
    assert result.items == []
