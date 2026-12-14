import React, { useEffect, useState } from "react";
import MetricsTable from "../components/MetricsTable";
import ConfusionMatrix from "../components/ConfusionMatrix";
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

export default function MetricsPage({ apiUrl }) {
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch(`${apiUrl}/metrics`)
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then((data) => {
        setMetrics(data);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message || "Failed to load metrics");
        setLoading(false);
      });
  }, [apiUrl]);

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-12 text-center text-xs font-mono text-stone-400">
        Loading model performance metrics...
      </div>
    );
  }

  if (error || !metrics) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="p-4 bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-900/50 rounded-[6px] text-red-700 dark:text-red-300 text-xs font-mono">
          Unable to load metrics: {error}. Ensure backend is running and `models/metrics.json` exists.
        </div>
      </div>
    );
  }

  // Format chart data: compare models across tasks
  const tasks = Object.keys(metrics);
  const chartData = [
    {
      name: "LogisticRegression",
      type: metrics.issue_type?.models?.LogisticRegression?.macro_f1 || 0,
      priority: metrics.priority?.models?.LogisticRegression?.macro_f1 || 0,
      category: metrics.category?.models?.LogisticRegression?.macro_f1 || 0,
    },
    {
      name: "LinearSVC",
      type: metrics.issue_type?.models?.LinearSVC?.macro_f1 || 0,
      priority: metrics.priority?.models?.LinearSVC?.macro_f1 || 0,
      category: metrics.category?.models?.LinearSVC?.macro_f1 || 0,
    },
    {
      name: "SGDClassifier",
      type: metrics.issue_type?.models?.SGDClassifier?.macro_f1 || 0,
      priority: metrics.priority?.models?.SGDClassifier?.macro_f1 || 0,
      category: metrics.category?.models?.SGDClassifier?.macro_f1 || 0,
    },
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 py-6 space-y-8">
      <div>
        <h2 className="text-sm font-semibold text-stone-800 dark:text-stone-200">
          Model Evaluation & Benchmarks
        </h2>
        <p className="text-xs text-stone-500 dark:text-stone-400">
          Comparing 3 linear models across issue type, priority, and category tasks.
        </p>
      </div>

      {/* Chart Section */}
      <div className="bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 rounded-[6px] p-5 shadow-sm">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400 mb-4">
          Macro F1 Score Comparison Across Tasks
        </h3>
        <div className="h-64 w-full text-xs">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e7e5e4" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis domain={[0, 1]} tick={{ fontSize: 12 }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#1c1917",
                  borderColor: "#44403c",
                  borderRadius: "6px",
                  fontSize: "12px",
                  color: "#fafaf9",
                }}
              />
              <Legend wrapperStyle={{ fontSize: "12px" }} />
              <Bar dataKey="type" name="Type Macro F1" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              <Bar dataKey="priority" name="Priority Macro F1" fill="#10b981" radius={[4, 4, 0, 0]} />
              <Bar dataKey="category" name="Category Macro F1" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Per-Task Tables & Confusion Matrices */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {tasks.map((task) => (
          <div key={task} className="space-y-4">
            <MetricsTable
              taskName={task}
              modelsData={metrics[task]?.models}
              bestModel={metrics[task]?.best_model}
            />
            <ConfusionMatrix
              taskName={task}
              classes={metrics[task]?.classes}
              matrix={metrics[task]?.confusion_matrix}
            />
          </div>
        ))}
      </div>
    </div>
  );
}
