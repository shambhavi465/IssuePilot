import React from "react";

export default function ExplanationBars({ terms = [] }) {
  if (!terms || terms.length === 0) {
    return (
      <div className="text-xs text-stone-400 dark:text-stone-500 italic mt-2 font-sans">
        No strong terms for this label
      </div>
    );
  }

  const maxWeight = Math.max(...terms.map((t) => t.weight), 0.00001);

  return (
    <div className="space-y-1.5 mt-2">
      {terms.map((t, idx) => {
        const pct = Math.min(100, Math.max(10, (t.weight / maxWeight) * 100));
        return (
          <div key={idx} className="flex items-center text-xs space-x-2">
            <span className="font-mono w-24 truncate text-stone-700 dark:text-stone-300" title={t.term}>
              {t.term}
            </span>
            <div className="flex-1 bg-stone-100 dark:bg-stone-800 rounded h-2 overflow-hidden">
              <div
                className="bg-ink-500 dark:bg-ink-400 h-full rounded transition-all duration-300"
                style={{ width: `${pct}%` }}
              />
            </div>
            <span className="font-mono text-[11px] text-stone-400 w-10 text-right">
              {t.weight.toFixed(3)}
            </span>
          </div>
        );
      })}
    </div>
  );
}
