import React from "react";

export default function Header({ activeTab, setActiveTab, darkMode, setDarkMode }) {
  return (
    <header className="border-b border-stone-200 dark:border-stone-800 bg-white dark:bg-stone-900 sticky top-0 z-10 px-4 py-3">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        <div className="flex items-center space-x-6">
          <div className="flex items-center space-x-2">
            <span className="font-mono font-bold text-lg tracking-tight text-ink-600 dark:text-ink-500">
              IssuePilot
            </span>
            <span className="text-xs px-2 py-0.5 rounded bg-stone-100 dark:bg-stone-800 text-stone-600 dark:text-stone-400 font-mono">
              v1.0
            </span>
          </div>

          <nav className="flex space-x-1">
            <button
              onClick={() => setActiveTab("triage")}
              className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                activeTab === "triage"
                  ? "bg-stone-100 text-stone-900 dark:bg-stone-800 dark:text-stone-100 font-semibold"
                  : "text-stone-600 dark:text-stone-400 hover:text-stone-900 dark:hover:text-stone-200"
              }`}
            >
              Triage
            </button>
            <button
              onClick={() => setActiveTab("metrics")}
              className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                activeTab === "metrics"
                  ? "bg-stone-100 text-stone-900 dark:bg-stone-800 dark:text-stone-100 font-semibold"
                  : "text-stone-600 dark:text-stone-400 hover:text-stone-900 dark:hover:text-stone-200"
              }`}
            >
              Model Performance
            </button>
            <button
              onClick={() => setActiveTab("experiments")}
              className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                activeTab === "experiments"
                  ? "bg-stone-100 text-stone-900 dark:bg-stone-800 dark:text-stone-100 font-semibold"
                  : "text-stone-600 dark:text-stone-400 hover:text-stone-900 dark:hover:text-stone-200"
              }`}
            >
              Experiments
            </button>
          </nav>
        </div>

        <div className="flex items-center space-x-3">
          <button
            onClick={() => setDarkMode(!darkMode)}
            className="p-1.5 rounded-md border border-stone-200 dark:border-stone-800 text-stone-600 dark:text-stone-400 hover:bg-stone-100 dark:hover:bg-stone-800 transition-colors text-xs font-mono"
            title="Toggle theme"
          >
            {darkMode ? "Light Mode" : "Dark Mode"}
          </button>
        </div>
      </div>
    </header>
  );
}
