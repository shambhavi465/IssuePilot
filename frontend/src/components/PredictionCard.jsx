import React from "react";
import ExplanationBars from "./ExplanationBars";

const PILL_COLORS = {
  // Types
  bug:           "bg-red-50 text-red-700 border-red-200 dark:bg-red-950/40 dark:text-red-300 dark:border-red-900/50",
  feature:       "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:border-emerald-900/50",
  documentation: "bg-sky-50 text-sky-700 border-sky-200 dark:bg-sky-950/40 dark:text-sky-300 dark:border-sky-900/50",
  question:      "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-900/50",

  // Priorities
  high:   "bg-red-50 text-red-700 border-red-200 dark:bg-red-950/40 dark:text-red-300 dark:border-red-900/50",
  medium: "bg-stone-100 text-stone-700 border-stone-300 dark:bg-stone-800 dark:text-stone-300 dark:border-stone-700",
  low:    "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:border-emerald-900/50",

  // Default fallback
  default: "bg-stone-100 text-stone-700 border-stone-200 dark:bg-stone-800 dark:text-stone-300 dark:border-stone-700",
};

// Tasks that are derived from heuristic labels
const HEURISTIC_TASKS = new Set(["Priority", "Category"]);

// Task-specific tooltip for Priority's majority-class caveat
const TASK_TOOLTIPS = {
  Priority: "Most issues default to medium, so high confidence here mostly reflects the majority class.",
};

export default function PredictionCard({ title, prediction }) {
  if (!prediction) return null;

  const { label, confidence, second_label, second_conf, explanation } = prediction;
  const pillStyle = PILL_COLORS[label.toLowerCase()] || PILL_COLORS.default;
  const confPct = Math.round(confidence * 100);
  const secondConfPct = second_conf != null ? Math.round(second_conf * 100) : null;
  const isLowConf = confidence < 0.50;
  const isHeuristic = HEURISTIC_TASKS.has(title);
  const taskTooltip = TASK_TOOLTIPS[title];

  return (
    <div className="bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 rounded-[6px] p-4 shadow-sm">
      {/* Card header: title + heuristic tag */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-1.5">
          <span className="text-xs font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400 font-sans">
            {title}
          </span>
          {isHeuristic && (
            <span
              className="text-[10px] px-1.5 py-0.5 rounded border border-stone-300 dark:border-stone-700 text-stone-500 dark:text-stone-400 bg-stone-50 dark:bg-stone-800 cursor-help leading-none"
              title="This label is derived from GitHub issue labels and keyword rules, not human-verified ground truth."
            >
              heuristic label
            </span>
          )}
        </div>
        {/* Label pill */}
        <span className={`px-2 py-0.5 rounded-full text-xs font-mono border ${pillStyle}`}>
          {label}
        </span>
      </div>

      {/* Low-confidence amber pill */}
      {isLowConf && (
        <div className="mb-3">
          <span className="inline-block text-[11px] px-2 py-0.5 rounded-full bg-amber-50 text-amber-700 border border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-900/50 font-sans leading-tight">
            Low confidence, review manually
          </span>
        </div>
      )}

      {/* Confidence bar */}
      <div className="mb-3">
        <div className="flex justify-between items-center text-xs mb-1 text-stone-600 dark:text-stone-400 font-mono">
          <span
            className="flex items-center space-x-1"
            title={
              taskTooltip ||
              "LogisticRegression and SGDClassifier (log_loss) provide estimated probabilities. LinearSVC confidence is derived from a softmax of decision function scores and is not calibrated."
            }
          >
            <span>Confidence</span>
            <span className="cursor-help text-stone-400 hover:text-stone-600 dark:hover:text-stone-200 text-[10px] font-bold border border-stone-300 dark:border-stone-700 rounded-full w-3.5 h-3.5 flex items-center justify-center">
              ?
            </span>
          </span>
          <span>{confPct}%</span>
        </div>
        <div className="w-full bg-stone-100 dark:bg-stone-800 h-1.5 rounded-full overflow-hidden">
          <div
            className="bg-ink-500 dark:bg-ink-400 h-full rounded-full transition-all duration-300"
            style={{ width: `${confPct}%` }}
          />
        </div>
      </div>

      {/* Second guess line */}
      {second_label && secondConfPct != null && (
        <p className="text-[11px] text-stone-400 dark:text-stone-500 font-mono mb-3">
          Second guess:{" "}
          <span className="text-stone-600 dark:text-stone-400 font-medium">{second_label}</span>{" "}
          ({secondConfPct}%)
        </p>
      )}

      {/* Explanation */}
      <div className="pt-3 border-t border-stone-100 dark:border-stone-800">
        <span className="text-xs font-medium text-stone-600 dark:text-stone-400 font-sans">
          Why this label
        </span>
        <ExplanationBars terms={explanation} />
      </div>
    </div>
  );
}
