"""4-year / 8-semester personalized roadmap generator and adaptive unlock calculator."""

from collections import defaultdict
from collections.abc import Mapping, Sequence
import math
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.engine.dag_sorter import TaskNodeInput, topological_sort_tasks
from app.engine.scorer import (
    ScoringWeights,
    StructuredExplanation,
    TaskScoringContext,
    score_task,
)
from app.engine.skill_gap import (
    SkillAnalysisResult,
    SkillRequirementInput,
    StudentSkillInput,
    compute_skill_analysis,
)

TaskStatus = Literal["not_started", "in_progress", "completed", "needs_revision"]


class TaskTemplateInput(BaseModel):
    """Catalog task template input for roadmap generation."""

    model_config = ConfigDict(from_attributes=True)

    id: str | UUID
    slug: str
    title: str
    description: str = ""
    primary_skill_id: str | UUID
    primary_skill_name: str = ""
    category: str = "fundamentals"
    difficulty: str = "beginner"
    recommended_semester_min: int = Field(default=1, ge=1, le=8)
    recommended_semester_max: int = Field(default=8, ge=1, le=8)
    estimated_hours: int = Field(default=6, ge=1)
    is_active: bool = True


class StudentProfileInput(BaseModel):
    """Student academic stage and capacity profile for roadmap personalization."""

    model_config = ConfigDict(from_attributes=True)

    current_semester: int = Field(default=1, ge=1, le=8)
    academic_year: int = Field(default=1, ge=1, le=4)
    available_hours_per_week: int = Field(default=10, ge=1, le=80)
    programming_experience: str = "beginner"
    preferred_learning_style: str = "mixed"
    target_career_name: str = "Target Career"
    target_career_slug: str = ""


class RoadmapTaskOutput(BaseModel):
    """Generated semester-assigned roadmap task with score and explanation."""

    task_template_id: str | UUID
    slug: str
    primary_skill_id: str | UUID
    title: str
    description: str
    semester: int = Field(ge=1, le=8)
    category: str
    difficulty: str
    estimated_hours: int
    priority_score: float
    is_mandatory: bool
    explanation_text: str
    next_step_text: str
    explanation: StructuredExplanation
    order_in_semester: int
    prerequisite_template_ids: list[str | UUID] = Field(default_factory=list)
    is_unlocked: bool = True


class RoadmapBuildResult(BaseModel):
    """Complete 8-semester personalized roadmap output."""

    tasks: list[RoadmapTaskOutput] = Field(default_factory=list)
    semester_hours: dict[int, int] = Field(default_factory=dict)
    cycle_broken: bool = False
    skill_analysis: SkillAnalysisResult
    top_recommendations: list[RoadmapTaskOutput] = Field(default_factory=list)


class RoadmapTaskStateInput(BaseModel):
    """Current instantiated roadmap task + progress status for unlock/next-action eval."""

    model_config = ConfigDict(from_attributes=True)

    id: str | UUID
    title: str
    semester: int = Field(ge=1, le=8)
    category: str = "fundamentals"
    difficulty: str = "beginner"
    estimated_hours: int = Field(default=6, ge=1)
    priority_score: float = 0.0
    is_mandatory: bool = True
    primary_skill_id: str | UUID | None = None
    status: TaskStatus = "not_started"
    explanation_text: str = ""
    next_step_text: str = ""
    order_in_semester: int = 0


class TaskUnlockStatus(BaseModel):
    """Unlock evaluation for a single roadmap task."""

    task_id: str | UUID
    is_unlocked: bool
    missing_prerequisite_ids: list[str | UUID] = Field(default_factory=list)
    missing_prerequisite_titles: list[str] = Field(default_factory=list)


class NextActionItem(BaseModel):
    """Prioritized unlocked task recommended as an immediate next action."""

    task_id: str | UUID
    title: str
    semester: int
    category: str
    difficulty: str
    estimated_hours: int
    priority_score: float
    is_mandatory: bool
    status: TaskStatus
    is_unlocked: bool = True
    explanation_text: str
    next_step_text: str


class UnlockedAndNextActionsResult(BaseModel):
    """Result of evaluating task unlock dependencies and next actions."""

    task_statuses: list[TaskUnlockStatus] = Field(default_factory=list)
    unlocked_map: dict[str, bool] = Field(default_factory=dict)
    next_actions: list[NextActionItem] = Field(default_factory=list)
    skill_proficiency_mutated: bool = False


def _compute_transitive_dependents(
    selected_keys: set[str],
    dependents_of: dict[str, list[str]],
) -> dict[str, set[str]]:
    """Compute transitive dependents for each selected task (cycle-safe via BFS)."""
    transitive: dict[str, set[str]] = {}
    for start in selected_keys:
        seen: set[str] = set()
        stack = list(dependents_of.get(start, []))
        while stack:
            cur = stack.pop()
            if cur in seen or cur == start or cur not in selected_keys:
                continue
            seen.add(cur)
            stack.extend(dependents_of.get(cur, []))
        transitive[start] = seen
    return transitive


def build_personalized_roadmap(
    task_templates: Sequence[TaskTemplateInput],
    task_prerequisites: Sequence[tuple[str | UUID, str | UUID]],
    career_skills: Sequence[SkillRequirementInput],
    student_skills: Sequence[StudentSkillInput],
    student_profile: StudentProfileInput,
    *,
    skill_prerequisites: Sequence[tuple[str | UUID, str | UUID]] | None = None,
    skill_names: Mapping[str | UUID, str] | None = None,
    weights: ScoringWeights | None = None,
    existing_completed_template_ids: set[str | UUID] | None = None,
) -> RoadmapBuildResult:
    """Generate a personalized 8-semester roadmap from templates, DAG edges, and student state.

    - Selects career-relevant tasks plus transitive prerequisite tasks.
    - Scores each task with the 5-factor weighted formula and structured explanations.
    - Orders via Kahn's topological sort with deterministic tie-breaking.
    - Assigns semesters 1..8 enforcing `task.semester >= max(prereq.semester)` and
      scheduling uncompleted catch-up prerequisites in `current_semester` (not buried in Sem 1).
    """
    skill_analysis = compute_skill_analysis(
        career_skills,
        student_skills,
        skill_prerequisites=skill_prerequisites,
        skill_names=skill_names,
        career_slug=student_profile.target_career_slug or None,
        career_name=student_profile.target_career_name or None,
    )

    gap_by_skill_key = {str(item.skill_id): item for item in skill_analysis.items}
    req_by_skill_key = {str(req.skill_id): req for req in career_skills}
    student_skill_by_key = {str(s.skill_id): s for s in student_skills}
    completed_keys = {str(tid) for tid in (existing_completed_template_ids or set())}

    active_by_key: dict[str, TaskTemplateInput] = {}
    for tpl in task_templates:
        if not tpl.is_active:
            continue
        t_key = str(tpl.id)
        if t_key not in active_by_key:
            active_by_key[t_key] = tpl

    prereqs_of: dict[str, list[str]] = defaultdict(list)
    seen_edges: set[tuple[str, str]] = set()
    for t_id, p_id in task_prerequisites:
        t_key, p_key = str(t_id), str(p_id)
        if t_key == p_key or t_key not in active_by_key or p_key not in active_by_key:
            continue
        if (t_key, p_key) not in seen_edges:
            seen_edges.add((t_key, p_key))
            prereqs_of[t_key].append(p_key)

    # Select tasks directly aligned to career skills, or all active tasks if no career skills given.
    if req_by_skill_key:
        direct_keys = {
            t_key
            for t_key, tpl in active_by_key.items()
            if str(tpl.primary_skill_id) in req_by_skill_key
        }
    else:
        direct_keys = set(active_by_key.keys())

    # Expand with transitive prerequisite closure so no dependency is orphaned.
    selected_keys: set[str] = set(direct_keys)
    stack = list(direct_keys)
    while stack:
        cur = stack.pop()
        for p_key in prereqs_of.get(cur, []):
            if p_key not in selected_keys:
                selected_keys.add(p_key)
                stack.append(p_key)

    dependents_of: dict[str, list[str]] = defaultdict(list)
    for t_key in selected_keys:
        for p_key in prereqs_of.get(t_key, []):
            if p_key in selected_keys:
                dependents_of[p_key].append(t_key)

    transitive_deps = _compute_transitive_dependents(selected_keys, dependents_of)

    # Determine mandatory status: direct mandatory career skill OR prerequisite of one.
    mandatory_keys: set[str] = {
        t_key
        for t_key in selected_keys
        if (req := req_by_skill_key.get(str(active_by_key[t_key].primary_skill_id))) is not None
        and req.is_mandatory
    }
    m_stack = list(mandatory_keys)
    while m_stack:
        cur = m_stack.pop()
        for p_key in prereqs_of.get(cur, []):
            if p_key in selected_keys and p_key not in mandatory_keys:
                mandatory_keys.add(p_key)
                m_stack.append(p_key)

    name_lookup: dict[str, str] = {
        str(k): v for k, v in (skill_names or {}).items()
    }
    for req in career_skills:
        name_lookup.setdefault(str(req.skill_id), req.skill_name)

    # Score every selected task.
    scores_by_key: dict[str, float] = {}
    explanations_by_key: dict[str, StructuredExplanation] = {}
    for t_key in sorted(selected_keys):
        tpl = active_by_key[t_key]
        s_key = str(tpl.primary_skill_id)
        gap_item = gap_by_skill_key.get(s_key)
        req_item = req_by_skill_key.get(s_key)
        stu_item = student_skill_by_key.get(s_key)

        skill_display_name = (
            tpl.primary_skill_name
            or (req_item.skill_name if req_item else "")
            or name_lookup.get(s_key, s_key)
        )
        unlocks_career = any(
            str(active_by_key[d].primary_skill_id) in req_by_skill_key
            for d in transitive_deps.get(t_key, set())
        )
        prereq_titles = [
            active_by_key[p].title for p in prereqs_of.get(t_key, []) if p in selected_keys
        ]
        downstream_titles = [
            active_by_key[d].title for d in sorted(dependents_of.get(t_key, []))
        ]

        ctx = TaskScoringContext(
            title=tpl.title,
            description=tpl.description,
            primary_skill_name=skill_display_name,
            category=tpl.category,
            difficulty=tpl.difficulty,
            recommended_semester_min=tpl.recommended_semester_min,
            recommended_semester_max=max(
                tpl.recommended_semester_min, tpl.recommended_semester_max
            ),
            estimated_hours=tpl.estimated_hours,
            current_semester=student_profile.current_semester,
            available_hours_per_week=student_profile.available_hours_per_week,
            programming_experience=student_profile.programming_experience,
            career_name=student_profile.target_career_name or "Target Career",
            is_career_skill=req_item is not None,
            unlocks_career_task=unlocks_career,
            skill_weight=float(req_item.priority_weight) if req_item else 0.35,
            is_mandatory=t_key in mandatory_keys,
            required_level=req_item.required_level if req_item else 60,
            current_level=(
                gap_item.current_level
                if gap_item is not None
                else (stu_item.proficiency_level if stu_item else None)
            ),
            assessment_status=(
                gap_item.assessment_status
                if gap_item is not None
                else (stu_item.assessment_status if stu_item else "not_assessed")
            ),
            direct_dependents_count=len(dependents_of.get(t_key, [])),
            transitive_dependents_count=len(transitive_deps.get(t_key, set())),
            prerequisite_titles=prereq_titles,
            downstream_titles=downstream_titles,
        )
        p_score, explanation = score_task(ctx, weights=weights)
        scores_by_key[t_key] = p_score
        explanations_by_key[t_key] = explanation

    # Topological sort selected tasks with deterministic tie-breaking.
    dag_nodes = [
        TaskNodeInput(
            id=active_by_key[t_key].id,
            slug=active_by_key[t_key].slug,
            recommended_semester_min=active_by_key[t_key].recommended_semester_min,
            priority_score=scores_by_key[t_key],
        )
        for t_key in selected_keys
    ]
    selected_edges = [
        (active_by_key[t_key].id, active_by_key[p_key].id)
        for t_key in selected_keys
        for p_key in prereqs_of.get(t_key, [])
        if p_key in selected_keys
    ]
    dag_result = topological_sort_tasks(dag_nodes, selected_edges)

    # Calculate balanced per-semester target capacity so catch-up tasks land in
    # current_semester..8 without dumping everything into one overloaded semester.
    remaining_hours = sum(
        active_by_key[str(tid)].estimated_hours
        for tid in dag_result.ordered_ids
        if str(tid) not in completed_keys
    )
    remaining_semesters = max(1, 9 - student_profile.current_semester)
    natural_sem_budget = student_profile.available_hours_per_week * 14
    even_split_budget = math.ceil(remaining_hours / remaining_semesters)
    target_sem_budget = max(40, natural_sem_budget, even_split_budget)

    assigned_sem: dict[str, int] = {}
    semester_hours: dict[int, int] = {sem: 0 for sem in range(1, 9)}
    semester_counts: dict[int, int] = {sem: 0 for sem in range(1, 9)}
    outputs: list[RoadmapTaskOutput] = []

    for tid in dag_result.ordered_ids:
        t_key = str(tid)
        tpl = active_by_key[t_key]
        prereq_keys_for_task = [p for p in prereqs_of.get(t_key, []) if p in selected_keys]
        prereq_max_sem = max(
            (assigned_sem[p] for p in prereq_keys_for_task if p in assigned_sem),
            default=1,
        )

        if t_key in completed_keys:
            sem = min(8, max(tpl.recommended_semester_min, prereq_max_sem))
        else:
            sem = min(
                8,
                max(
                    tpl.recommended_semester_min,
                    student_profile.current_semester,
                    prereq_max_sem,
                ),
            )
            while (
                sem < 8
                and semester_hours[sem] > 0
                and semester_hours[sem] + tpl.estimated_hours > target_sem_budget
            ):
                sem += 1

        assigned_sem[t_key] = sem
        semester_hours[sem] += tpl.estimated_hours
        order_idx = semester_counts[sem]
        semester_counts[sem] += 1

        is_unlocked = all(p in completed_keys for p in prereq_keys_for_task)
        explanation = explanations_by_key[t_key]

        outputs.append(
            RoadmapTaskOutput(
                task_template_id=tpl.id,
                slug=tpl.slug,
                primary_skill_id=tpl.primary_skill_id,
                title=tpl.title,
                description=tpl.description,
                semester=sem,
                category=tpl.category,
                difficulty=tpl.difficulty,
                estimated_hours=tpl.estimated_hours,
                priority_score=scores_by_key[t_key],
                is_mandatory=t_key in mandatory_keys,
                explanation_text=explanation.why_recommended,
                next_step_text=explanation.what_next,
                explanation=explanation,
                order_in_semester=order_idx,
                prerequisite_template_ids=[active_by_key[p].id for p in prereq_keys_for_task],
                is_unlocked=is_unlocked,
            )
        )

    outputs.sort(key=lambda item: (item.semester, item.order_in_semester))
    # Re-index order_in_semester sequentially after sorting by (semester, order_in_semester)
    per_sem_idx: dict[int, int] = defaultdict(int)
    for item in outputs:
        item.order_in_semester = per_sem_idx[item.semester]
        per_sem_idx[item.semester] += 1

    top_unlocked = sorted(
        [
            item
            for item in outputs
            if item.is_unlocked and str(item.task_template_id) not in completed_keys
        ],
        key=lambda item: (
            item.semester > student_profile.current_semester,
            -item.priority_score,
            item.semester,
            item.order_in_semester,
            item.slug,
        ),
    )[:5]

    return RoadmapBuildResult(
        tasks=outputs,
        semester_hours=semester_hours,
        cycle_broken=dag_result.cycle_broken,
        skill_analysis=skill_analysis,
        top_recommendations=top_unlocked,
    )


def compute_unlocked_and_next_actions(
    tasks: Sequence[RoadmapTaskStateInput],
    dependencies: Sequence[tuple[str | UUID, str | UUID]],
    *,
    current_semester: int = 1,
    limit: int = 5,
) -> UnlockedAndNextActionsResult:
    """Compute prerequisite unlock flags and top priority unlocked next actions.

    Strictly follows prd.txt §8.3: never mutates verified skill proficiencies on task
    completion (`skill_proficiency_mutated=False`).
    """
    task_by_key: dict[str, RoadmapTaskStateInput] = {str(t.id): t for t in tasks}
    prereqs_of: dict[str, list[str]] = defaultdict(list)
    seen_edges: set[tuple[str, str]] = set()

    for task_id, prereq_id in dependencies:
        t_key, p_key = str(task_id), str(prereq_id)
        if t_key == p_key or t_key not in task_by_key or p_key not in task_by_key:
            continue
        if (t_key, p_key) not in seen_edges:
            seen_edges.add((t_key, p_key))
            prereqs_of[t_key].append(p_key)

    unlock_statuses: list[TaskUnlockStatus] = []
    unlocked_map: dict[str, bool] = {}
    eligible_next: list[RoadmapTaskStateInput] = []

    for task in tasks:
        t_key = str(task.id)
        missing_keys = [
            p_key for p_key in prereqs_of.get(t_key, []) if task_by_key[p_key].status != "completed"
        ]
        is_unlocked = len(missing_keys) == 0
        unlocked_map[t_key] = is_unlocked

        unlock_statuses.append(
            TaskUnlockStatus(
                task_id=task.id,
                is_unlocked=is_unlocked,
                missing_prerequisite_ids=[task_by_key[p].id for p in missing_keys],
                missing_prerequisite_titles=[task_by_key[p].title for p in missing_keys],
            )
        )

        if is_unlocked and task.status != "completed":
            eligible_next.append(task)

    def _status_priority(status: TaskStatus) -> int:
        if status == "in_progress":
            return 0
        if status == "needs_revision":
            return 1
        return 2

    eligible_next.sort(
        key=lambda t: (
            t.semester > current_semester,
            _status_priority(t.status),
            not t.is_mandatory,
            -float(t.priority_score),
            t.semester,
            t.order_in_semester,
            str(t.id),
        )
    )

    next_actions = [
        NextActionItem(
            task_id=t.id,
            title=t.title,
            semester=t.semester,
            category=t.category,
            difficulty=t.difficulty,
            estimated_hours=t.estimated_hours,
            priority_score=t.priority_score,
            is_mandatory=t.is_mandatory,
            status=t.status,
            is_unlocked=True,
            explanation_text=t.explanation_text,
            next_step_text=t.next_step_text,
        )
        for t in eligible_next[: max(0, limit)]
    ]

    return UnlockedAndNextActionsResult(
        task_statuses=unlock_statuses,
        unlocked_map=unlocked_map,
        next_actions=next_actions,
        skill_proficiency_mutated=False,
    )
