import React from "react";

export default function SimilarIssuesTable({ issues = [] }) {
  // Filter handled by backend (>= 0.30), but guard on frontend too
  const filtered = (issues || []).filter((i) => i.similarity >= 0.30);

  if (filtered.length === 0) {
    return (
      <div className="bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 rounded-[6px] p-6">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400 font-sans mb-2">
          Similar Issues
        </h3>
        <p className="text-xs text-stone-400 dark:text-stone-500">
          No close matches found
        </p>
      </div>
    );
  }

  return (
    <div className="bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 rounded-[6px] overflow-hidden shadow-sm">
      <div className="px-4 py-3 border-b border-stone-200 dark:border-stone-800">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400 font-sans">
          Similar Issues
        </h3>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead className="bg-stone-50 dark:bg-stone-800/50 border-b border-stone-200 dark:border-stone-800 text-stone-500 font-mono">
            <tr>
              <th className="py-2 px-4 w-16">#</th>
              <th className="py-2 px-4">Title</th>
              <th className="py-2 px-4 w-36">Repository</th>
              <th className="py-2 px-4 w-32 text-right">Similarity</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-stone-100 dark:divide-stone-800">
            {filtered.map((item, idx) => {
              const simPct = Math.round(item.similarity * 100);
              return (
                <tr key={idx} className="hover:bg-stone-50/50 dark:hover:bg-stone-800/30 transition-colors">
                  <td className="py-2.5 px-4 font-mono text-stone-400">#{item.number}</td>
                  <td className="py-2.5 px-4 font-medium text-stone-800 dark:text-stone-200">
                    <div className="flex items-center gap-2 flex-wrap">
                      {item.url ? (
                        <a
                          href={item.url}
                          target="_blank"
                          rel="noreferrer"
                          className="hover:underline hover:text-ink-500 dark:hover:text-ink-400"
                        >
                          {item.title}
                        </a>
                      ) : (
                        item.title
                      )}
                      {item.likely_duplicate && (
                        <span className="inline-block text-[10px] px-1.5 py-0.5 rounded-full bg-red-50 text-red-700 border border-red-200 dark:bg-red-950/40 dark:text-red-300 dark:border-red-900/50 font-sans leading-none whitespace-nowrap">
                          Likely duplicate
                        </span>
                      )}
                    </div>
                  </td>
                  <td className="py-2.5 px-4 font-mono text-stone-500 dark:text-stone-400">
                    {item.repo}
                  </td>
                  <td className="py-2.5 px-4 font-mono font-medium text-right text-stone-700 dark:text-stone-300">
                    {simPct}%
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
