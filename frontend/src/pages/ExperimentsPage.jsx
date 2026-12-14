import React, { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

export default function ExperimentsPage({ apiUrl }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch(`${apiUrl}/experiments`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((json) => {
        setData(json);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message || "Failed to load experiments data");
        setLoading(false);
      });
  }, [apiUrl]);

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-12 text-center text-xs font-mono text-stone-400">
        Loading ablation experiment results...
      </div>
    );
  }

  if (error || !data || !data.experiments) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="p-4 bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-900/50 rounded-[6px] text-red-700 dark:text-red-300 text-xs font-mono">
          Unable to load experiments: {error}. Ensure backend is running and `models/experiments.json` exists.
        </div>
      </div>
    );
  }

  const { exp1_models, exp2_ngrams, exp3_classweights } = data.experiments;

  // Format Exp 1 Chart Data
  const exp1ChartData = [
    {
      name: "LogisticRegression",
      type: exp1_models?.issue_type?.LogisticRegression?.mean || 0,
      priority: exp1_models?.priority?.LogisticRegression?.mean || 0,
      category: exp1_models?.category?.LogisticRegression?.mean || 0,
    },
    {
      name: "LinearSVC",
      type: exp1_models?.issue_type?.LinearSVC?.mean || 0,
      priority: exp1_models?.priority?.LinearSVC?.mean || 0,
      category: exp1_models?.category?.LinearSVC?.mean || 0,
    },
    {
      name: "SGDClassifier",
      type: exp1_models?.issue_type?.SGDClassifier?.mean || 0,
      priority: exp1_models?.priority?.SGDClassifier?.mean || 0,
      category: exp1_models?.category?.SGDClassifier?.mean || 0,
    },
  ];

  // Format Exp 2 Chart Data
  const exp2ChartData = [
    {
      name: "Unigram (1,1)",
      type: exp2_ngrams?.issue_type?.["unigram_(1,1)"]?.mean || 0,
      priority: exp2_ngrams?.priority?.["unigram_(1,1)"]?.mean || 0,
      category: exp2_ngrams?.category?.["unigram_(1,1)"]?.mean || 0,
    },
    {
      name: "Unigram+Bigram (1,2)",
      type: exp2_ngrams?.issue_type?.["unigram_bigram_(1,2)"]?.mean || 0,
      priority: exp2_ngrams?.priority?.["unigram_bigram_(1,2)"]?.mean || 0,
      category: exp2_ngrams?.category?.["unigram_bigram_(1,2)"]?.mean || 0,
    },
  ];

  // Format Exp 3 Chart Data
  const exp3ChartData = [
    {
      name: "class_weight=None",
      type: exp3_classweights?.issue_type?.["class_weight_None"]?.mean || 0,
      priority: exp3_classweights?.priority?.["class_weight_None"]?.mean || 0,
      category: exp3_classweights?.category?.["class_weight_None"]?.mean || 0,
    },
    {
      name: "class_weight=balanced",
      type: exp3_classweights?.issue_type?.["class_weight_balanced"]?.mean || 0,
      priority: exp3_classweights?.priority?.["class_weight_balanced"]?.mean || 0,
      category: exp3_classweights?.category?.["class_weight_balanced"]?.mean || 0,
    },
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 py-6 space-y-10">
      <div>
        <h2 className="text-sm font-semibold text-stone-800 dark:text-stone-200">
          Controlled Ablation Experiments
        </h2>
        <p className="text-xs text-stone-500 dark:text-stone-400">
          Evaluated using 5-Fold Stratified CV on fixed splits. TF-IDF vectorizers are fitted strictly inside each training fold.
        </p>
      </div>

      {/* Experiment 1: Model Comparison */}
      <section className="bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 rounded-[6px] p-5 shadow-sm space-y-4">
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400">
            Experiment 1: Model Comparison (5-Fold CV Mean ± Std Macro F1)
          </h3>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
          <div className="lg:col-span-6 overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-stone-50 dark:bg-stone-800/50 border-b border-stone-200 dark:border-stone-800 text-stone-500 font-mono">
                <tr>
                  <th className="py-2 px-3">Task</th>
                  <th className="py-2 px-3">Model</th>
                  <th className="py-2 px-3 text-right">Mean F1</th>
                  <th className="py-2 px-3 text-right">Std Dev</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-stone-100 dark:divide-stone-800 font-mono">
                {Object.entries(exp1_models).flatMap(([task, models]) =>
                  Object.entries(models).map(([model, vals]) => (
                    <tr key={`${task}-${model}`} className="hover:bg-stone-50/50 dark:hover:bg-stone-800/30">
                      <td className="py-2 px-3 text-stone-600 dark:text-stone-400">{task}</td>
                      <td className="py-2 px-3 font-semibold">{model}</td>
                      <td className="py-2 px-3 text-right font-semibold text-ink-600 dark:text-ink-400">{vals.mean.toFixed(4)}</td>
                      <td className="py-2 px-3 text-right text-stone-400">±{vals.std.toFixed(4)}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          <div className="lg:col-span-6 h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={exp1ChartData} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e7e5e4" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 1]} tick={{ fontSize: 11 }} />
                <Tooltip contentStyle={{ backgroundColor: "#1c1917", borderRadius: "6px", fontSize: "12px", color: "#fff" }} />
                <Legend wrapperStyle={{ fontSize: "11px" }} />
                <Bar dataKey="type" name="Type F1" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="priority" name="Priority F1" fill="#10b981" radius={[4, 4, 0, 0]} />
                <Bar dataKey="category" name="Category F1" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      {/* Experiment 2: N-Gram Range */}
      <section className="bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 rounded-[6px] p-5 shadow-sm space-y-4">
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400">
            Experiment 2: N-Gram Range ((1,1) vs (1,2))
          </h3>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
          <div className="lg:col-span-6 overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-stone-50 dark:bg-stone-800/50 border-b border-stone-200 dark:border-stone-800 text-stone-500 font-mono">
                <tr>
                  <th className="py-2 px-3">Task</th>
                  <th className="py-2 px-3">N-Gram</th>
                  <th className="py-2 px-3 text-right">Mean F1</th>
                  <th className="py-2 px-3 text-right">Std Dev</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-stone-100 dark:divide-stone-800 font-mono">
                {Object.entries(exp2_ngrams).flatMap(([task, ngrams]) =>
                  Object.entries(ngrams).map(([ng, vals]) => (
                    <tr key={`${task}-${ng}`} className="hover:bg-stone-50/50 dark:hover:bg-stone-800/30">
                      <td className="py-2 px-3 text-stone-600 dark:text-stone-400">{task}</td>
                      <td className="py-2 px-3 font-semibold">{ng}</td>
                      <td className="py-2 px-3 text-right font-semibold text-ink-600 dark:text-ink-400">{vals.mean.toFixed(4)}</td>
                      <td className="py-2 px-3 text-right text-stone-400">±{vals.std.toFixed(4)}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          <div className="lg:col-span-6 h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={exp2ChartData} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e7e5e4" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 1]} tick={{ fontSize: 11 }} />
                <Tooltip contentStyle={{ backgroundColor: "#1c1917", borderRadius: "6px", fontSize: "12px", color: "#fff" }} />
                <Legend wrapperStyle={{ fontSize: "11px" }} />
                <Bar dataKey="type" name="Type F1" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="priority" name="Priority F1" fill="#10b981" radius={[4, 4, 0, 0]} />
                <Bar dataKey="category" name="Category F1" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      {/* Experiment 3: Class Weighting */}
      <section className="bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 rounded-[6px] p-5 shadow-sm space-y-4">
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400">
            Experiment 3: Class Weighting (None vs 'balanced')
          </h3>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
          <div className="lg:col-span-6 overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-stone-50 dark:bg-stone-800/50 border-b border-stone-200 dark:border-stone-800 text-stone-500 font-mono">
                <tr>
                  <th className="py-2 px-3">Task</th>
                  <th className="py-2 px-3">Class Weight</th>
                  <th className="py-2 px-3 text-right">Mean F1</th>
                  <th className="py-2 px-3 text-right">Std Dev</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-stone-100 dark:divide-stone-800 font-mono">
                {Object.entries(exp3_classweights).flatMap(([task, cws]) =>
                  Object.entries(cws).map(([cw, vals]) => (
                    <tr key={`${task}-${cw}`} className="hover:bg-stone-50/50 dark:hover:bg-stone-800/30">
                      <td className="py-2 px-3 text-stone-600 dark:text-stone-400">{task}</td>
                      <td className="py-2 px-3 font-semibold">{cw}</td>
                      <td className="py-2 px-3 text-right font-semibold text-ink-600 dark:text-ink-400">{vals.mean.toFixed(4)}</td>
                      <td className="py-2 px-3 text-right text-stone-400">±{vals.std.toFixed(4)}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          <div className="lg:col-span-6 h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={exp3ChartData} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e7e5e4" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis domain={[0, 1]} tick={{ fontSize: 11 }} />
                <Tooltip contentStyle={{ backgroundColor: "#1c1917", borderRadius: "6px", fontSize: "12px", color: "#fff" }} />
                <Legend wrapperStyle={{ fontSize: "11px" }} />
                <Bar dataKey="type" name="Type F1" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                <Bar dataKey="priority" name="Priority F1" fill="#10b981" radius={[4, 4, 0, 0]} />
                <Bar dataKey="category" name="Category F1" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>
    </div>
  );
}
