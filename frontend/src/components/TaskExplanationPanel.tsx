import { ArrowRight, BookOpen, Clock, GitBranch, Lightbulb, Sparkles } from 'lucide-react';
import type { TaskExplanation } from '../types/api';

interface TaskExplanationPanelProps {
  explanation: TaskExplanation;
  compact?: boolean;
}

export function TaskExplanationPanel({ explanation, compact = false }: TaskExplanationPanelProps) {
  return (
    <div
      className={`rounded-xl border border-indigo-100 bg-indigo-50/40 ${
        compact ? 'p-3.5 space-y-2.5' : 'p-4 space-y-3'
      }`}
    >
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
        <div className="space-y-1">
          <div className="flex items-center gap-1.5 font-semibold text-slate-700">
            <BookOpen className="h-3.5 w-3.5 text-indigo-600 shrink-0" />
            <span>What to do</span>
          </div>
          <p className="text-slate-600 leading-relaxed">{explanation.what_to_do}</p>
        </div>

        <div className="space-y-1">
          <div className="flex items-center gap-1.5 font-semibold text-slate-700">
            <Lightbulb className="h-3.5 w-3.5 text-amber-600 shrink-0" />
            <span>Why recommended</span>
          </div>
          <p className="text-slate-600 leading-relaxed">{explanation.why_recommended}</p>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-x-5 gap-y-2 pt-2 border-t border-indigo-100/80 text-xs">
        <div className="flex items-center gap-1.5 text-slate-700">
          <Sparkles className="h-3.5 w-3.5 text-indigo-600 shrink-0" />
          <span className="font-medium">Skill:</span>
          <span className="text-slate-900 font-semibold">{explanation.skill_developed}</span>
        </div>

        <div className="flex items-center gap-1.5 text-slate-700">
          <Clock className="h-3.5 w-3.5 text-emerald-600 shrink-0" />
          <span className="font-medium">Effort:</span>
          <span>{explanation.estimated_effort}</span>
        </div>

        <div className="flex items-center gap-1.5 text-slate-700">
          <GitBranch className="h-3.5 w-3.5 text-slate-500 shrink-0" />
          <span className="font-medium">Prerequisites:</span>
          <span>
            {explanation.prerequisites_needed.length > 0
              ? explanation.prerequisites_needed.join(', ')
              : 'None (unlocked)'}
          </span>
        </div>
      </div>

      <div className="flex items-start gap-1.5 pt-2 border-t border-indigo-100/80 text-xs text-slate-700">
        <ArrowRight className="h-3.5 w-3.5 text-emerald-600 mt-0.5 shrink-0" />
        <div>
          <span className="font-semibold text-slate-800">What next: </span>
          <span className="text-slate-600">{explanation.what_next}</span>
        </div>
      </div>

      {explanation.score_breakdown && Object.keys(explanation.score_breakdown).length > 0 && (
        <div className="flex flex-wrap items-center gap-1.5 pt-1 text-[11px] text-slate-500">
          <span className="font-medium text-slate-600">Priority factors:</span>
          {Object.entries(explanation.score_breakdown).map(([key, val]) => (
            <span
              key={key}
              className="rounded-md bg-white border border-slate-200 px-2 py-0.5 font-mono"
            >
              {key.replace(/_/g, ' ')}: {typeof val === 'number' ? val.toFixed(2) : val}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
