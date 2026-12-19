
import { useEffect, useState } from "react";
import {
  getReviewHistory,
  getPullRequests,
  getFindings,
} from "./services/api";

function App() {
  const [activePage, setActivePage] = useState("Dashboard");

  // Real review history
  const [reviewHistory, setReviewHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [apiError, setApiError] = useState("");

  // Real GitHub pull requests
  const [pullRequests, setPullRequests] = useState([]);
  const [prLoading, setPrLoading] = useState(true);
  const [prError, setPrError] = useState("");

  // Real AI findings from SQLite
  const [reviewFindings, setReviewFindings] = useState([]);
  const [findingsLoading, setFindingsLoading] = useState(true);
  const [findingsError, setFindingsError] = useState("");

  useEffect(() => {
    async function loadReviews() {
      try {
        const data = await getReviewHistory();
        setReviewHistory(data.reviews || []);
      } catch (error) {
        setApiError(error.message);
      } finally {
        setLoading(false);
      }
    }

    async function loadPullRequests() {
      try {
        const data = await getPullRequests();
        setPullRequests(data.pull_requests || []);
      } catch (error) {
        setPrError(error.message);
      } finally {
        setPrLoading(false);
      }
    }

    async function loadFindings() {
      try {
        const data = await getFindings();
        setReviewFindings(data.findings || []);
      } catch (error) {
        setFindingsError(error.message);
      } finally {
        setFindingsLoading(false);
      }
    }

    loadReviews();
    loadPullRequests();
    loadFindings();
  }, []);

  const menuGroups = [
    {
      title: "Workspace",
      items: [
        { name: "Dashboard", icon: "▦" },
        { name: "Repositories", icon: "⌘" },
        { name: "Pull Requests", icon: "⑂" },
        { name: "Issues & Findings", icon: "⚠" },
      ],
    },
    {
      title: "Management",
      items: [
        { name: "Notifications", icon: "✉" },
        { name: "Settings", icon: "⚙" },
      ],
    },
  ];

  const stats = [
    {
      label: "Total Reviews",
      value: loading ? "..." : apiError ? "--" : reviewHistory.length,
      change: apiError ? "Unable to load reviews" : "From your review database",
      icon: "🔍",
    },
    {
      label: "Issues Detected",
      value: findingsLoading ? "..." : findingsError ? "--" : reviewFindings.length,
      change: findingsError || "Saved AI findings",
      icon: "⚠️",
    },
    {
      label: "Critical Issues",
      value: findingsLoading
        ? "..."
        : findingsError
          ? "--"
          : reviewFindings.filter(
              (finding) => finding.severity?.toLowerCase() === "critical"
            ).length,
      change: findingsError || "Critical severity findings",
      icon: "🚨",
    },
    {
      label: "Repositories",
      value: "01",
      change: "Connected organization repository",
      icon: "📁",
    },
  ];

  function renderPullRequests() {
    if (prLoading) {
      return (
        <p className="text-slate-400">
          Loading GitHub pull requests...
        </p>
      );
    }

    if (prError) {
      return (
        <p className="text-red-400">
          Unable to load pull requests: {prError}
        </p>
      );
    }

    if (pullRequests.length === 0) {
      return (
        <p className="text-slate-400">
          No pull requests found.
        </p>
      );
    }

    return (
      <div className="space-y-3">
        {pullRequests.map((pr) => (
          <div
            key={pr.number}
            className="rounded-lg border border-slate-700 p-4"
          >
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="font-semibold text-white">
                  {pr.title} <span className="text-blue-400">#{pr.number}</span>
                </p>

                <p className="mt-2 text-sm text-slate-400">
                  {pr.author} · {pr.branch} → {pr.target_branch}
                </p>
              </div>

              <span
                className={`rounded-full px-3 py-1 text-xs font-medium ${
                  pr.state === "open"
                    ? "bg-emerald-500/15 text-emerald-400"
                    : "bg-slate-700 text-slate-300"
                }`}
              >
                {pr.state}
              </span>
            </div>

            <div className="mt-3">
              <a
                href={pr.html_url}
                target="_blank"
                rel="noreferrer"
                className="text-sm text-blue-400 hover:text-blue-300"
              >
                View on GitHub →
              </a>
            </div>
          </div>
        ))}
      </div>
    );
  }

  function renderDashboard() {
    return (
      <>
        {/* Statistics */}
        <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {stats.map((stat) => (
            <div
              key={stat.label}
              className="rounded-xl border border-slate-800 bg-[#111c30] p-5"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-400">{stat.label}</p>
                <span className="text-xl">{stat.icon}</span>
              </div>

              <h3 className="mt-4 text-3xl font-bold text-white">
                {stat.value}
              </h3>

              <p className="mt-2 text-xs text-slate-500">
                {stat.change}
              </p>
            </div>
          ))}
        </section>

        {/* Recent GitHub Pull Requests */}
        <section className="mt-8 overflow-hidden rounded-xl border border-slate-800 bg-[#111c30]">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 p-5">
            <div>
              <h3 className="font-semibold text-white">
                Recent Pull Requests
              </h3>
              <p className="mt-1 text-xs text-slate-500">
                Live data from your GitHub repository
              </p>
            </div>

            <button
              onClick={() => setActivePage("Pull Requests")}
              className="text-sm text-blue-400 hover:text-blue-300"
            >
              View all →
            </button>
          </div>

          <div className="p-5">
            {renderPullRequests()}
          </div>
        </section>

        {/* Review History */}
        <section className="mt-8 overflow-hidden rounded-xl border border-slate-800 bg-[#111c30]">
          <div className="border-b border-slate-800 p-5">
            <h3 className="font-semibold text-white">
              Recent Reviewed Commits
            </h3>
            <p className="mt-1 text-xs text-slate-500">
              Actual review history from your SQLite database
            </p>
          </div>

          {loading ? (
            <p className="p-5 text-slate-400">
              Loading review history...
            </p>
          ) : apiError ? (
            <p className="p-5 text-red-400">{apiError}</p>
          ) : reviewHistory.length === 0 ? (
            <p className="p-5 text-slate-400">
              No reviewed commits found.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="text-xs text-slate-500">
                  <tr>
                    <th className="px-5 py-4">Repository</th>
                    <th className="px-5 py-4">PR Number</th>
                    <th className="px-5 py-4">Commit SHA</th>
                    <th className="px-5 py-4">Reviewed At</th>
                  </tr>
                </thead>

                <tbody>
                  {reviewHistory.map((review) => (
                    <tr
                      key={review.id}
                      className="border-t border-slate-800"
                    >
                      <td className="px-5 py-4 text-white">
                        {review.repository}
                      </td>

                      <td className="px-5 py-4 text-blue-400">
                        #{review.pr_number}
                      </td>

                      <td className="px-5 py-4 font-mono text-xs text-slate-400">
                        {review.commit_sha?.slice(0, 10)}
                      </td>

                      <td className="px-5 py-4 text-slate-400">
                        {review.reviewed_at
                          ? new Date(review.reviewed_at).toLocaleString()
                          : "N/A"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        {/* Recent AI Findings */}
        <section className="mt-8 rounded-xl border border-slate-800 bg-[#111c30]">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 p-5">
            <div>
              <h3 className="font-semibold text-white">Recent AI Findings</h3>
              <p className="mt-1 text-xs text-slate-500">
                Live findings saved from Claude code reviews
              </p>
            </div>
            <button
              onClick={() => setActivePage("Issues & Findings")}
              className="text-sm text-blue-400 hover:text-blue-300"
            >
              View all →
            </button>
          </div>

          <div className="space-y-3 p-5">
            {findingsLoading ? (
              <p className="text-slate-400">Loading AI findings...</p>
            ) : findingsError ? (
              <p className="text-red-400">{findingsError}</p>
            ) : reviewFindings.length === 0 ? (
              <p className="text-slate-400">
                No AI findings have been saved yet. Findings will appear here
                after the next new pull-request review.
              </p>
            ) : (
              reviewFindings.slice(0, 4).map((finding) => (
                <div
                  key={finding.id}
                  className="flex flex-wrap items-center justify-between gap-3"
                >
                  <div>
                    <p className="text-sm text-slate-200">{finding.title}</p>
                    <p className="mt-1 text-xs text-slate-500">
                      {finding.filename || "File not specified"}
                      {finding.line_number != null
                        ? ` · Line ${finding.line_number}`
                        : ""}
                    </p>
                  </div>
                  <span
                    className={`rounded-full px-3 py-1 text-xs font-medium ${getSeverityColor(finding.severity)}`}
                  >
                    {finding.severity || "Medium"}
                  </span>
                </div>
              ))
            )}
          </div>
        </section>
      </>
    );
  }

  function renderPage() {
    switch (activePage) {
      case "Dashboard":
        return renderDashboard();

      case "Repositories":
        return (
          <PagePanel
            title="Repositories"
            description="Manage your connected GitHub repositories."
          >
            <div className="rounded-lg border border-slate-700 p-4">
              <p className="font-semibold text-white">
                Revelosoft-Team / AI-code-reviewer
              </p>
              <p className="mt-2 text-sm text-emerald-400">
                GitHub repository · Connected
              </p>
            </div>
          </PagePanel>
        );

      case "Pull Requests":
        return (
          <PagePanel
            title="Pull Requests"
            description="Live pull requests retrieved from your GitHub repository."
          >
            {renderPullRequests()}
          </PagePanel>
        );

      case "Issues & Findings":
        return (
          <PagePanel
            title="Issues & Findings"
            description="AI-generated security and code quality findings saved from your pull-request reviews."
          >
            {findingsLoading ? (
              <p className="text-slate-400">Loading AI findings...</p>
            ) : findingsError ? (
              <p className="text-red-400">
                Unable to load AI findings: {findingsError}
              </p>
            ) : reviewFindings.length === 0 ? (
              <div className="rounded-lg border border-slate-700 p-6 text-center">
                <p className="font-medium text-white">No findings yet</p>
                <p className="mt-2 text-sm text-slate-400">
                  AI findings will appear here after a new pull-request commit
                  has been reviewed.
                </p>
              </div>
            ) : (
              <div className="space-y-4">
                {reviewFindings.map((finding) => (
                  <article
                    key={finding.id}
                    className="rounded-lg border border-slate-700 p-4"
                  >
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <h4 className="font-semibold text-white">
                          {finding.title}
                        </h4>
                        <p className="mt-1 text-xs text-slate-500">
                          {finding.repository} · PR #{finding.pr_number}
                        </p>
                      </div>
                      <span
                        className={`rounded-full px-3 py-1 text-xs font-medium ${getSeverityColor(finding.severity)}`}
                      >
                        {finding.severity || "Medium"}
                      </span>
                    </div>

                    <p className="mt-3 whitespace-pre-wrap text-sm text-slate-300">
                      {finding.description || "No description provided."}
                    </p>

                    <div className="mt-3 rounded-md bg-slate-900/70 p-3">
                      <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                        Suggested fix
                      </p>
                      <p className="mt-2 whitespace-pre-wrap text-sm text-slate-300">
                        {finding.suggested_fix || "No suggested fix provided."}
                      </p>
                    </div>

                    <div className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-500">
                      <span>File: {finding.filename || "Not specified"}</span>
                      <span>
                        Line: {finding.line_number ?? "Not specified"}
                      </span>
                      <span>
                        Commit: {finding.commit_sha?.slice(0, 10) || "N/A"}
                      </span>
                    </div>
                  </article>
                ))}
              </div>
            )}
          </PagePanel>
        );

      case "Notifications":
        return (
          <PagePanel
            title="Notifications"
            description="Manage your review notification preferences."
          >
            <div className="rounded-lg border border-slate-700 p-4">
              <p className="font-medium text-white">
                Email notifications
              </p>
              <p className="mt-2 text-sm text-emerald-400">
                Configured in backend
              </p>
            </div>
          </PagePanel>
        );

      case "Settings":
        return (
          <PagePanel
            title="Settings"
            description="Application configuration and preferences."
          >
            <div className="rounded-lg border border-slate-700 p-4">
              <p className="font-medium text-white">
                AI Code Reviewer
              </p>
              <p className="mt-2 text-sm text-slate-400">
                Frontend version: Development
              </p>
              <p className="mt-2 text-sm text-slate-400">
                Backend: Existing FastAPI application
              </p>
            </div>
          </PagePanel>
        );

      default:
        return renderDashboard();
    }
  }

  return (
    <div className="flex min-h-screen bg-[#0b1120] text-slate-200">
      {/* Sidebar */}
      <aside className="hidden w-64 shrink-0 flex-col border-r border-slate-800 bg-[#0f172a] p-5 md:flex">
        <div className="mb-10 flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-xl">
            🤖
          </div>

          <div>
            <h1 className="font-bold text-white">CodeReviewer</h1>
            <p className="text-xs text-slate-500">
              AI Powered Platform
            </p>
          </div>
        </div>

        {menuGroups.map((group) => (
          <div key={group.title} className="mb-8">
            <p className="mb-3 text-xs uppercase tracking-widest text-slate-500">
              {group.title}
            </p>

            <nav className="space-y-2">
              {group.items.map((item) => (
                <button
                  key={item.name}
                  onClick={() => setActivePage(item.name)}
                  className={`flex w-full items-center gap-3 rounded-lg px-4 py-3 text-left transition ${
                    activePage === item.name
                      ? "bg-blue-600/15 text-blue-400"
                      : "text-slate-400 hover:bg-slate-800 hover:text-white"
                  }`}
                >
                  <span>{item.icon}</span>
                  {item.name}
                </button>
              ))}
            </nav>
          </div>
        ))}

        <div className="mt-auto rounded-xl border border-slate-700 bg-slate-800/50 p-4">
          <div className="flex items-center gap-2 text-sm text-emerald-400">
            <span>●</span>
            API status
          </div>

          <p className="mt-2 text-xs text-slate-500">
            {apiError || prError || findingsError
              ? "One or more APIs could not be reached"
              : "Dashboard APIs connected"}
          </p>
        </div>
      </aside>

      {/* Main Content */}
      <main className="min-w-0 flex-1 p-5 md:p-8">
        <header className="mb-8 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-sm text-slate-500">
              Workspace / {activePage}
            </p>

            <h2 className="mt-2 text-2xl font-bold text-white md:text-3xl">
              {activePage}
            </h2>

            <p className="mt-1 text-sm text-slate-400">
              AI Code Reviewer workspace
            </p>
          </div>

          <div className="flex items-center gap-3">
            <div className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300">
              Demo workspace
            </div>

            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-blue-600 font-bold text-white">
              N
            </div>
          </div>
        </header>

        {renderPage()}

        <footer className="mt-8 border-t border-slate-800 pt-5 text-center text-xs text-slate-500">
          AI Code Reviewer · Powered by Claude AI
        </footer>
      </main>
    </div>
  );
}

function getSeverityColor(severity) {
  switch ((severity || "medium").toLowerCase()) {
    case "critical":
      return "bg-red-500/15 text-red-400";
    case "high":
      return "bg-orange-500/15 text-orange-400";
    case "medium":
      return "bg-amber-500/15 text-amber-400";
    case "low":
      return "bg-blue-500/15 text-blue-400";
    default:
      return "bg-slate-700 text-slate-300";
  }
}

function PagePanel({ title, description, children }) {
  return (
    <section className="rounded-xl border border-slate-800 bg-[#111c30] p-5 md:p-6">
      <h3 className="text-lg font-semibold text-white">{title}</h3>
      <p className="mb-6 mt-2 text-sm text-slate-400">
        {description}
      </p>
      {children}
    </section>
  );
}

export default App;
