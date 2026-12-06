"""Pure-Python deterministic recommendation, DAG sorting, roadmap, and planner engine."""

from app.engine.dag_sorter import (
    DagSortResult,
    SkillNodeInput,
    TaskNodeInput,
    topological_sort_skills,
    topological_sort_tasks,
)
from app.engine.roadmap_builder import (
    NextActionItem,
    RoadmapBuildResult,
    RoadmapTaskOutput,
    RoadmapTaskStateInput,
    StudentProfileInput,
    TaskTemplateInput,
    TaskUnlockStatus,
    UnlockedAndNextActionsResult,
    build_personalized_roadmap,
    compute_unlocked_and_next_actions,
)
from app.engine.scorer import (
    ScoringWeights,
    StructuredExplanation,
    TaskScoringContext,
    score_task,
)
from app.engine.skill_gap import (
    PriorityBucket,
    SkillAnalysisResult,
    SkillGapItem,
    SkillRequirementInput,
    StudentSkillInput,
    compute_skill_analysis,
)
from app.engine.weekly_planner import (
    DaySlot,
    WeeklyCandidateTask,
    WeeklyPlanItemOutput,
    WeeklyPlanOutput,
    generate_weekly_plan,
)

__all__ = [
    "DagSortResult",
    "DaySlot",
    "NextActionItem",
    "PriorityBucket",
    "RoadmapBuildResult",
    "RoadmapTaskOutput",
    "RoadmapTaskStateInput",
    "ScoringWeights",
    "SkillAnalysisResult",
    "SkillGapItem",
    "SkillNodeInput",
    "SkillRequirementInput",
    "StructuredExplanation",
    "StudentProfileInput",
    "StudentSkillInput",
    "TaskNodeInput",
    "TaskScoringContext",
    "TaskTemplateInput",
    "TaskUnlockStatus",
    "UnlockedAndNextActionsResult",
    "WeeklyCandidateTask",
    "WeeklyPlanItemOutput",
    "WeeklyPlanOutput",
    "build_personalized_roadmap",
    "compute_skill_analysis",
    "compute_unlocked_and_next_actions",
    "generate_weekly_plan",
    "score_task",
    "topological_sort_skills",
    "topological_sort_tasks",
]
