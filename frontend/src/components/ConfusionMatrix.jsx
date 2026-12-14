import React from "react";

export default function ConfusionMatrix({ classes = [], matrix = [], taskName = "" }) {
  if (!matrix || matrix.length === 0 || classes.length === 0) return null;

  // Find max value in matrix for heat map scaling
  let maxVal = 1;
  matrix.forEach((row) => row.forEach((val) => { if (val > maxVal) maxVal = val; }));

  return (
    <div className="bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 rounded-[6px] p-4 shadow-sm mb-6">
      <h4 className="text-xs font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400 mb-3">
        Confusion Matrix ({taskName}) — Best Model
      </h4>

      <div className="overflow-x-auto">
        <div className="inline-block min-w-full">
          {/* Header Row: Predicted Labels */}
          <div className="flex items-center mb-1">
            <div className="w-24 text-[11px] font-mono text-stone-400 shrink-0">Actual \ Pred</div>
            <div className="flex flex-1 space-x-1">
              {classes.map((c) => (
                <div key={c} className="flex-1 text-center font-mono text-[11px] font-medium truncate text-stone-600 dark:text-stone-400" title={c}>
                  {c}
                </div>
              ))}
            </div>
          </div>

          {/* Matrix Rows */}
          <div className="space-y-1">
            {matrix.map((row, rIdx) => (
              <div key={rIdx} className="flex items-center">
                <div className="w-24 text-[11px] font-mono text-stone-600 dark:text-stone-400 shrink-0 truncate pr-2" title={classes[rIdx]}>
                  {classes[rIdx]}
                </div>
                <div className="flex flex-1 space-x-1">
                  {row.map((val, cIdx) => {
                    const alpha = val === 0 ? 0 : Math.max(0.1, val / maxVal);
                    const isDiagonal = rIdx === cIdx;
                    return (
                      <div
                        key={cIdx}
                        className={`flex-1 h-9 rounded flex items-center justify-center font-mono text-xs font-semibold border ${
                          isDiagonal
                            ? "border-emerald-300 dark:border-emerald-800"
                            : "border-stone-200 dark:border-stone-800"
                        }`}
                        style={{
                          backgroundColor: isDiagonal
                            ? `rgba(16, 185, 129, ${0.1 + alpha * 0.4})`
                            : `rgba(239, 68, 68, ${alpha * 0.3})`,
                        }}
                        title={`Actual: ${classes[rIdx]}, Pred: ${classes[cIdx]} -> ${val}`}
                      >
                        {val}
                      </div>
                    );
                  })}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
