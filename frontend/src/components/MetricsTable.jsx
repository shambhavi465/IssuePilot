import React from "react";

export default function MetricsTable({ taskName, modelsData, bestModel }) {
  if (!modelsData) return null;

  return (
    <div className="bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 rounded-[6px] p-4 shadow-sm mb-6">
      <h3 className="text-xs font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400 mb-3">
        Task: {taskName}
      </h3>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-stone-50 dark:bg-stone-800/50 border-b border-stone-200 dark:border-stone-800 text-stone-500 font-mono">
            <tr>
              <th className="py-2 px-3">Model</th>
              <th className="py-2 px-3 text-right">Accuracy</th>
              <th className="py-2 px-3 text-right">Macro F1</th>
              <th className="py-2 px-3 text-center">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-stone-100 dark:divide-stone-800">
            {Object.entries(modelsData).map(([name, scores]) => {
              const isBest = name === bestModel;
              return (
                <tr key={name} className={isBest ? "bg-emerald-50/40 dark:bg-emerald-950/20 font-medium" : ""}>
                  <td className="py-2 px-3 font-mono">{name}</td>
                  <td className="py-2 px-3 font-mono text-right">{scores.accuracy.toFixed(4)}</td>
                  <td className="py-2 px-3 font-mono text-right font-semibold">{scores.macro_f1.toFixed(4)}</td>
                  <td className="py-2 px-3 text-center">
                    {isBest ? (
                      <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-emerald-100 text-emerald-800 dark:bg-emerald-900/60 dark:text-emerald-300">
                        Selected Best
                      </span>
                    ) : (
                      <span className="text-stone-400 dark:text-stone-600">-</span>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
