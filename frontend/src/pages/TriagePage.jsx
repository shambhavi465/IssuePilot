import React, { useState } from "react";
import PredictionCard from "../components/PredictionCard";
import SimilarIssuesTable from "../components/SimilarIssuesTable";

const EXAMPLES = [
  {
    name: "React Render Crash",
    title: "TypeError: Cannot read property 'map' of undefined in TableRow component",
    body: "Passing an empty dataset to TableRow causes the app to crash with a TypeError. Stack trace points to line 42 where items.map is called without optional chaining.",
  },
  {
    name: "Pandas Performance",
    title: "DataFrame.groupby aggregation is 10x slower in v2.1 than v2.0",
    body: "Executing a simple groupby sum on 1,000,000 rows regressed severely in execution time. Profile shows excessive memory allocation during index construction.",
  },
  {
    name: "VSCode Dark Theme",
    title: "Add support for custom syntax highlighting in status bar panel",
    body: "Power users would benefit from customizable CSS variables in the status bar to match overall editor themes.",
  },
  {
    name: "Dropdown Overlap Bug",
    title: "Dropdown menu overlaps the submit button",
    body: "When the dropdown is open, it covers the submit button and users cannot click it. This happens on small screen sizes and also in the modal dialog variant.",
  },
];

export default function TriagePage({ apiUrl }) {
  const [title, setTitle] = useState("");
  const [body, setBody] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  const handleTriage = async (e) => {
    if (e) e.preventDefault();
    if (!title.trim()) return;

    setLoading(true);
    setError(null);

    try {
      const res = await fetch(`${apiUrl}/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title, body }),
      });

      if (!res.ok) {
        throw new Error(`API returned HTTP ${res.status}`);
      }

      const data = await res.json();
      setResult(data);
    } catch (err) {
      setError(err.message || "Failed to communicate with triage API");
    } finally {
      setLoading(false);
    }
  };

  const loadExample = (ex) => {
    setTitle(ex.title);
    setBody(ex.body);
    setError(null);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 py-6 grid grid-cols-1 lg:grid-cols-12 gap-6">
      {/* Left Column: Form + Examples */}
      <div className="lg:col-span-5 space-y-4">
        <div className="bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 rounded-[6px] p-5 shadow-sm">
          <h2 className="text-sm font-semibold font-sans text-stone-800 dark:text-stone-200 mb-1">
            Paste an issue to triage
          </h2>
          <p className="text-xs text-stone-500 dark:text-stone-400 mb-4">
            Enter a title and body to auto-classify type, priority, and category.
          </p>

          <form onSubmit={handleTriage} className="space-y-4">
            <div>
              <label className="block text-xs font-sans font-medium text-stone-600 dark:text-stone-400 mb-1">
                Issue Title *
              </label>
              <input
                type="text"
                required
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g. Memory leak when subscribing to event emitter"
                className="w-full px-3 py-2 text-xs bg-stone-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 rounded-[6px] focus:outline-none focus:border-ink-500 text-stone-900 dark:text-stone-100 placeholder-stone-400"
              />
            </div>

            <div>
              <label className="block text-xs font-sans font-medium text-stone-600 dark:text-stone-400 mb-1">
                Issue Body
              </label>
              <textarea
                rows={6}
                value={body}
                onChange={(e) => setBody(e.target.value)}
                placeholder="Paste body text, stack traces, or reproduction steps..."
                className="w-full px-3 py-2 text-xs bg-stone-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 rounded-[6px] focus:outline-none focus:border-ink-500 text-stone-900 dark:text-stone-100 placeholder-stone-400 font-mono"
              />
            </div>

            <div>
              <button
                type="submit"
                disabled={loading || !title.trim()}
                className="py-2 px-5 bg-ink-500 hover:bg-ink-600 dark:hover:bg-ink-400 text-white rounded-[6px] text-xs font-sans font-medium transition-colors disabled:opacity-50 flex items-center space-x-2"
              >
                {loading ? (
                  <>
                    <span className="animate-spin inline-block w-3 h-3 border-2 border-white border-t-transparent rounded-full" />
                    <span>Analyzing Issue...</span>
                  </>
                ) : (
                  <span>Triage Issue</span>
                )}
              </button>
            </div>
          </form>
        </div>

        {/* Example Selector */}
        <div className="bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 rounded-[6px] p-4 shadow-sm">
          <span className="text-xs font-semibold font-sans text-stone-500 dark:text-stone-400 uppercase tracking-wider block mb-2">
            Try Sample Issues
          </span>
          <div className="space-y-2">
            {EXAMPLES.map((ex, i) => (
              <button
                key={i}
                type="button"
                onClick={() => loadExample(ex)}
                className="w-full text-left p-2 rounded border border-stone-100 dark:border-stone-800 hover:bg-stone-50 dark:hover:bg-stone-800 transition-colors group"
              >
                <div className="text-xs font-medium font-sans text-stone-700 dark:text-stone-300 group-hover:text-ink-500 dark:group-hover:text-ink-400">
                  {ex.name}
                </div>
                <div className="text-[11px] text-stone-400 truncate mt-0.5 font-mono">
                  {ex.title}
                </div>
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Right Column: Results */}
      <div className="lg:col-span-7 space-y-6">
        {/* Error message */}
        {error && (
          <div className="p-3 bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-900/50 rounded-[6px] text-red-700 dark:text-red-300 text-xs font-mono">
            Error: {error}. Make sure the backend server is running on {apiUrl}.
          </div>
        )}

        {/* Empty State */}
        {!result && !loading && !error && (
          <div className="bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 rounded-[6px] p-12 text-center text-stone-400 dark:text-stone-500">
            <div className="font-mono text-sm mb-1 text-stone-600 dark:text-stone-300">
              No triage result yet
            </div>
            <p className="text-xs max-w-sm mx-auto">
              Fill in an issue title and body on the left or select a sample issue to see prediction probabilities and term explanations.
            </p>
          </div>
        )}

        {/* Results view */}
        {result && (
          <>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <PredictionCard title="Type" prediction={result.issue_type} />
              <PredictionCard title="Priority" prediction={result.priority} />
              <PredictionCard title="Category" prediction={result.category} />
            </div>

            <SimilarIssuesTable issues={result.similar_issues} />
          </>
        )}
      </div>
    </div>
  );
}
