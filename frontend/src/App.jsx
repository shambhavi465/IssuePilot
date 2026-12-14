import React, { useState, useEffect } from "react";
import Header from "./components/Header";
import TriagePage from "./pages/TriagePage";
import MetricsPage from "./pages/MetricsPage";
import ExperimentsPage from "./pages/ExperimentsPage";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8001";

export default function App() {
  const [activeTab, setActiveTab] = useState("triage");
  const [darkMode, setDarkMode] = useState(false);

  useEffect(() => {
    if (darkMode) {
      document.documentElement.classList.add("dark");
    } else {
      document.documentElement.classList.remove("dark");
    }
  }, [darkMode]);

  return (
    <div className="min-h-screen bg-stone-100 text-stone-900 dark:bg-stone-950 dark:text-stone-100 flex flex-col font-sans transition-colors duration-200">
      <Header
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        darkMode={darkMode}
        setDarkMode={setDarkMode}
      />

      <main className="flex-1">
        {activeTab === "triage" && <TriagePage apiUrl={API_URL} />}
        {activeTab === "metrics" && <MetricsPage apiUrl={API_URL} />}
        {activeTab === "experiments" && <ExperimentsPage apiUrl={API_URL} />}
      </main>

      <footer className="border-t border-stone-200 dark:border-stone-800 py-4 px-4 text-center text-xs font-mono text-stone-400">
        IssuePilot &mdash; Explainable ML GitHub Issue Auto-Triage Tool
      </footer>
    </div>
  );
}
