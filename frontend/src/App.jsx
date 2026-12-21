import { useCallback, useEffect, useMemo, useState } from "react";
import {
  getReviewHistory,
  getPullRequests,
  getFindings,
  resolveFinding,
  reopenFinding,
  getFindingAnalytics,
  getFindingHistory,
  getFindingTrends,
  getRepositoryHealth,
  getOwaspAnalytics,
  getVerificationAnalytics,
} from "./services/api";

function App() {
  const [activePage, setActivePage] = useState("Dashboard");

  const [reviewHistory, setReviewHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [apiError, setApiError] = useState("");

  const [pullRequests, setPullRequests] = useState([]);
  const [prLoading, setPrLoading] = useState(true);
  const [prError, setPrError] = useState("");

  const [reviewFindings, setReviewFindings] = useState([]);
  const [findingsLoading, setFindingsLoading] = useState(true);
  const [findingsError, setFindingsError] = useState("");
  const [analytics, setAnalytics] = useState({
    total_findings: 0,
    by_severity: {},
    by_status: {},
  });
  const [trends, setTrends] = useState(null);
  const [trendsLoading, setTrendsLoading] = useState(true);
  const [trendsError, setTrendsError] = useState("");
  const [trendDays, setTrendDays] = useState(30);

  const [repositoryHealth, setRepositoryHealth] = useState([]);
  const [healthLoading, setHealthLoading] = useState(true);
  const [healthError, setHealthError] = useState("");

  const [owaspAnalytics, setOwaspAnalytics] = useState(null);
  const [owaspLoading, setOwaspLoading] = useState(true);
  const [owaspError, setOwaspError] = useState("");
  const [verificationAnalytics, setVerificationAnalytics] = useState(null);
  const [verificationLoading, setVerificationLoading] = useState(true);
  const [verificationError, setVerificationError] = useState("");
  const [owaspDays, setOwaspDays] = useState(30);

  const [severityFilter, setSeverityFilter] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [repositoryFilter, setRepositoryFilter] = useState("");
  const [prFilter, setPrFilter] = useState("");
  const [actionError, setActionError] = useState("");
  const [busyFindingId, setBusyFindingId] = useState(null);
  const [selectedFinding, setSelectedFinding] = useState(null);
  const [findingSearch, setFindingSearch] = useState("");
  const [findingHistory, setFindingHistory] = useState([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState("");

  // Load status-change history whenever a finding detail window is opened.
  useEffect(() => {
    if (!selectedFinding?.id) {
      setFindingHistory([]);
      setHistoryError("");
      setHistoryLoading(false);
      return;
    }

    let cancelled = false;

    async function loadHistory() {
      setHistoryLoading(true);
      setHistoryError("");
      try {
        const data = await getFindingHistory(selectedFinding.id);
        if (!cancelled) {
          setFindingHistory(data.history || []);
        }
      } catch (error) {
        if (!cancelled) {
          setFindingHistory([]);
          setHistoryError(error.message || "Unable to load finding history");
        }
      } finally {
        if (!cancelled) setHistoryLoading(false);
      }
    }

    loadHistory();
    return () => {
      cancelled = true;
    };
  }, [selectedFinding?.id]);

  const loadReviews = useCallback(async () => {
    try {
      const data = await getReviewHistory();
      setReviewHistory(data.reviews || []);
      setApiError("");
    } catch (error) {
      setApiError(error.message || "Unable to load review history");
    } finally {
      setLoading(false);
    }
  }, []);

  const loadPullRequests = useCallback(async () => {
    try {
      const data = await getPullRequests();
      setPullRequests(data.pull_requests || []);
      setPrError("");
    } catch (error) {
      setPrError(error.message || "Unable to load pull requests");
    } finally {
      setPrLoading(false);
    }
  }, []);

  const loadFindings = useCallback(async () => {
    setFindingsLoading(true);
    try {
      const filters = {
        severity: severityFilter,
        status: statusFilter,
        repository: repositoryFilter,
        pr_number: prFilter,
      };
      const [findingsData, analyticsData] = await Promise.all([
        getFindings(filters),
        getFindingAnalytics(),
      ]);
      setReviewFindings(findingsData.findings || []);
      setAnalytics(analyticsData || {
        total_findings: 0,
        by_severity: {},
        by_status: {},
      });
      setFindingsError("");
    } catch (error) {
      setFindingsError(error.message || "Unable to load AI findings");
    } finally {
      setFindingsLoading(false);
    }
  }, [severityFilter, statusFilter, repositoryFilter, prFilter]);

  useEffect(() => {
    loadReviews();
    loadPullRequests();
  }, [loadReviews, loadPullRequests]);

  useEffect(() => {
    loadFindings();
  }, [loadFindings]);

  const loadTrends = useCallback(async () => {
    setTrendsLoading(true);
    try {
      const data = await getFindingTrends(trendDays);
      setTrends(data);
      setTrendsError("");
    } catch (error) {
      setTrendsError(error.message || "Unable to load review trends");
    } finally {
      setTrendsLoading(false);
    }
  }, [trendDays]);

  useEffect(() => {
    loadTrends();
  }, [loadTrends]);

  const loadRepositoryHealth = useCallback(async () => {
    setHealthLoading(true);
    try {
      const data = await getRepositoryHealth();
      setRepositoryHealth(data.repositories || []);
      setHealthError("");
    } catch (error) {
      setHealthError(error.message || "Unable to load repository health");
    } finally {
      setHealthLoading(false);
    }
  }, []);

  useEffect(() => {
    loadRepositoryHealth();
  }, [loadRepositoryHealth]);

  const loadOwaspAnalytics = useCallback(async () => {
    setOwaspLoading(true);
    try {
      const data = await getOwaspAnalytics(owaspDays);
      setOwaspAnalytics(data);
      setOwaspError("");
    } catch (error) {
      setOwaspError(error.message || "Unable to load OWASP analytics");
    } finally {
      setOwaspLoading(false);
    }
  }, [owaspDays]);

  useEffect(() => {
    loadOwaspAnalytics();
  }, [loadOwaspAnalytics]);


const loadVerificationAnalytics = useCallback(async () => {
  setVerificationLoading(true);

  try {
    const data = await getVerificationAnalytics();
    setVerificationAnalytics(data);
    setVerificationError("");
  } catch (error) {
    setVerificationError(
      error.message || "Unable to load verification analytics"
    );
  } finally {
    setVerificationLoading(false);
  }
}, []);

useEffect(() => {
  loadVerificationAnalytics();
}, [loadVerificationAnalytics]);

  const handleFindingStatus = async (finding) => {
    setBusyFindingId(finding.id);
    setActionError("");
    try {
      if (finding.status === "resolved") {
        await reopenFinding(finding.id);
      } else {
        await resolveFinding(finding.id);
      }
      await loadFindings();
    } catch (error) {
      setActionError(error.message || "Unable to update finding status");
    } finally {
      setBusyFindingId(null);
    }
  };

  const repositories = useMemo(
    () => [...new Set(reviewFindings.map((item) => item.repository).filter(Boolean))],
    [reviewFindings]
  );

  const pullRequestNumbers = useMemo(
    () => [...new Set(reviewFindings.map((item) => item.pr_number).filter((value) => value != null))],
    [reviewFindings]
  );

  const menuGroups = [
    {
      title: "Workspace",
      items: [
        { name: "Dashboard", icon: "▦" },
        { name: "Repositories", icon: "⌘" },
        { name: "Pull Requests", icon: "⑂" },
        { name: "Issues & Findings", icon: "⚠" },
        { name: "OWASP Security", icon: "🛡" },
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
      change: apiError || "From your review database",
      icon: "🔍",
    },
    {
      label: "Issues Detected",
      value: findingsLoading ? "..." : findingsError ? "--" : analytics.total_findings,
      change: findingsError || "Saved AI findings",
      icon: "⚠️",
    },
    {
      label: "Critical Issues",
      value: findingsLoading
        ? "..."
        : findingsError
          ? "--"
          : analytics.by_severity?.critical ?? analytics.by_severity?.Critical ?? 0,
      change: findingsError || "Critical severity findings",
      icon: "🚨",
    },
    {
      label: "Open Findings",
      value: findingsLoading
        ? "..."
        : findingsError
          ? "--"
          : (analytics.by_status?.open || 0) + (analytics.by_status?.reopened || 0),
      change: findingsError || "Awaiting resolution",
      icon: "📌",
    },
  ];

  function renderPullRequests() {
    if (prLoading) return <p className="text-slate-400">Loading GitHub pull requests...</p>;
    if (prError) return <p className="text-red-400">Unable to load pull requests: {prError}</p>;
    if (pullRequests.length === 0) return <p className="text-slate-400">No pull requests found.</p>;

    return (
      <div className="space-y-3">
        {pullRequests.map((pr) => (
          <div key={pr.number} className="rounded-lg border border-slate-700 p-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="font-semibold text-white">
                  {pr.title} <span className="text-blue-400">#{pr.number}</span>
                </p>
                <p className="mt-2 text-sm text-slate-400">
                  {pr.author} · {pr.branch} → {pr.target_branch}
                </p>
              </div>
              <span className={`rounded-full px-3 py-1 text-xs font-medium ${
                pr.state === "open"
                  ? "bg-emerald-500/15 text-emerald-400"
                  : "bg-slate-700 text-slate-300"
              }`}>
                {pr.state}
              </span>
            </div>
            <div className="mt-3">
              <a href={pr.html_url} target="_blank" rel="noreferrer"
                className="text-sm text-blue-400 hover:text-blue-300">
                View on GitHub →
              </a>
            </div>
          </div>
        ))}
      </div>
    );
  }

  function renderReviewHistory() {
    if (loading) return <p className="p-5 text-slate-400">Loading review history...</p>;
    if (apiError) return <p className="p-5 text-red-400">{apiError}</p>;
    if (reviewHistory.length === 0) return <p className="p-5 text-slate-400">No reviewed commits found.</p>;

    return (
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
              <tr key={review.id} className="border-t border-slate-800">
                <td className="px-5 py-4 text-white">{review.repository}</td>
                <td className="px-5 py-4 text-blue-400">#{review.pr_number}</td>
                <td className="px-5 py-4 font-mono text-xs text-slate-400">
                  {review.commit_sha?.slice(0, 10)}
                </td>
                <td className="px-5 py-4 text-slate-400">
                  {review.reviewed_at ? new Date(review.reviewed_at).toLocaleString() : "N/A"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  function renderAnalyticsCards() {
    const severityItems = [
      ["Critical", analytics.by_severity?.critical ?? analytics.by_severity?.Critical ?? 0, "text-red-400"],
      ["High", analytics.by_severity?.high ?? analytics.by_severity?.High ?? 0, "text-orange-400"],
      ["Medium", analytics.by_severity?.medium ?? analytics.by_severity?.Medium ?? 0, "text-amber-400"],
      ["Low", analytics.by_severity?.low ?? analytics.by_severity?.Low ?? 0, "text-blue-400"],
    ];
    const statusItems = [
      ["Open", analytics.by_status?.open || 0, "text-amber-400"],
      ["Resolved", analytics.by_status?.resolved || 0, "text-emerald-400"],
      ["Reopened", analytics.by_status?.reopened || 0, "text-orange-400"],
    ];

    return (
      <div className="mb-6 grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {severityItems.map(([label, count, color]) => (
          <div key={label} className="rounded-lg border border-slate-700 bg-slate-900/50 p-4">
            <p className="text-sm text-slate-400">{label} findings</p>
            <p className={`mt-2 text-2xl font-bold ${color}`}>{count}</p>
          </div>
        ))}
        <div className="rounded-lg border border-slate-700 bg-slate-900/50 p-4 sm:col-span-2 xl:col-span-4">
          <p className="mb-3 text-sm text-slate-400">Finding status overview</p>
          <div className="flex flex-wrap gap-5">
            {statusItems.map(([label, count, color]) => (
              <p key={label} className="text-sm text-slate-300">
                <span className={`mr-2 font-semibold ${color}`}>{count}</span>{label}
              </p>
            ))}
          </div>
        </div>
      </div>
    );
  }

  const visibleFindings = useMemo(() => {
    const query = findingSearch.trim().toLowerCase();
    if (!query) return reviewFindings;
    return reviewFindings.filter((finding) =>
      [
        finding.title,
        finding.description,
        finding.suggested_fix,
        finding.repository,
        finding.filename,
        finding.commit_sha,
        finding.pr_number,
        finding.severity,
        finding.status,
      ].some((value) => String(value ?? "").toLowerCase().includes(query))
    );
  }, [reviewFindings, findingSearch]);

  function renderFindingDetails() {
    if (!selectedFinding) return null;
    const finding = selectedFinding;
    return (
      <div
        className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4"
        role="presentation"
        onMouseDown={(event) => {
          if (event.target === event.currentTarget) setSelectedFinding(null);
        }}
      >
        <section
          role="dialog"
          aria-modal="true"
          aria-labelledby="finding-detail-title"
          className="max-h-[90vh] w-full max-w-3xl overflow-y-auto rounded-2xl border border-slate-700 bg-[#111c30] p-5 shadow-2xl md:p-7"
        >
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div className="min-w-0">
              <p className="text-xs font-semibold uppercase tracking-wider text-blue-400">
                Finding details · #{finding.id}
              </p>
              <h3 id="finding-detail-title" className="mt-2 text-xl font-bold text-white">
                {finding.title}
              </h3>
              <p className="mt-2 text-sm text-slate-400">
                {finding.repository || "Repository not specified"} · PR #{finding.pr_number ?? "—"}
              </p>
            </div>
            <button
              type="button"
              onClick={() => setSelectedFinding(null)}
              className="rounded-lg border border-slate-700 px-3 py-2 text-sm text-slate-300 hover:bg-slate-800"
              aria-label="Close finding details"
            >
              Close
            </button>
          </div>

          <div className="mt-5 flex flex-wrap gap-2">
            <span className={`rounded-full px-3 py-1 text-xs font-medium ${getSeverityColor(finding.severity)}`}>
              {finding.severity || "Medium"} severity
            </span>
            <span className={`rounded-full px-3 py-1 text-xs font-medium ${getStatusColor(finding.status)}`}>
              {finding.status || "open"}
            </span>
            {finding.owasp_category && (
              <span className="rounded-full bg-purple-500/15 px-3 py-1 text-xs font-medium text-purple-300">
                {finding.owasp_category}
              </span>
            )}
          </div>

          <div className="mt-6 space-y-5">
            <div>
              <h4 className="text-sm font-semibold text-white">Description</h4>
              <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-300">
                {finding.description || "No description provided."}
              </p>
            </div>
            {finding.owasp_category && (
              <div className="rounded-xl border border-purple-500/30 bg-purple-500/5 p-4">
                <h4 className="text-sm font-semibold text-purple-300">
                  OWASP Security Classification
                </h4>
                <p className="mt-2 text-sm font-medium text-white">
                  {finding.owasp_category}
                </p>
                <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-300">
                  {finding.owasp_description || "No additional OWASP explanation provided."}
                </p>
              </div>
            )}
            <div className="rounded-xl border border-slate-700 bg-slate-900/70 p-4">
              <h4 className="text-sm font-semibold text-white">Suggested fix</h4>
              <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-slate-300">
                {finding.suggested_fix || "No suggested fix provided."}
              </p>
            </div>
            <div>
              <h4 className="text-sm font-semibold text-white">Source information</h4>
              <dl className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
                {[
                  ["Repository", finding.repository],
                  ["Pull request", finding.pr_number == null ? null : `#${finding.pr_number}`],
                  ["File", finding.filename],
                  ["Line", finding.line_number],
                  ["Commit SHA", finding.commit_sha],
                  ["Finding ID", finding.id],
                  ["Created", finding.created_at ? new Date(finding.created_at).toLocaleString() : null],
                  ["Resolved", finding.resolved_at ? new Date(finding.resolved_at).toLocaleString() : null],
                ].map(([label, value]) => (
                  <div key={label} className="rounded-lg border border-slate-800 p-3">
                    <dt className="text-xs text-slate-500">{label}</dt>
                    <dd className="mt-1 break-all text-sm text-slate-200">
                      {value === null || value === undefined || value === "" ? "Not available" : String(value)}
                    </dd>
                  </div>
                ))}
              </dl>
            </div>

            <div className="rounded-xl border border-slate-700 bg-slate-900/50 p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h4 className="text-sm font-semibold text-white">Resolution history</h4>
                <span className="text-xs text-slate-500">
                  {findingHistory.length} status change(s)
                </span>
              </div>

              {historyLoading ? (
                <p className="mt-3 text-sm text-slate-400">Loading status history...</p>
              ) : historyError ? (
                <p role="alert" className="mt-3 text-sm text-red-400">{historyError}</p>
              ) : findingHistory.length === 0 ? (
                <p className="mt-3 text-sm text-slate-400">
                  No status changes recorded yet. Future resolve and reopen actions will appear here.
                </p>
              ) : (
                <ol className="mt-4 space-y-4">
                  {findingHistory.map((event) => (
                    <li key={event.id} className="flex gap-3">
                      <span className="mt-1.5 h-2.5 w-2.5 shrink-0 rounded-full bg-blue-400" />
                      <div className="min-w-0">
                        <p className="text-sm text-slate-200">
                          <span className="capitalize">{event.old_status || "Created"}</span>
                          {" → "}
                          <span className="font-semibold capitalize">{event.new_status}</span>
                        </p>
                        <p className="mt-1 text-xs text-slate-500">
                          {event.changed_at
                            ? new Date(event.changed_at).toLocaleString()
                            : "Date not available"}
                        </p>
                      </div>
                    </li>
                  ))}
                </ol>
              )}
            </div>
          </div>
          <div className="mt-6 flex justify-end">
            <button
              type="button"
              onClick={() => setSelectedFinding(null)}
              className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-500"
            >
              Done
            </button>
          </div>
        </section>
      </div>
    );
  }

  function renderFindings() {
    return (
      <>
        {renderAnalyticsCards()}

        <div className="mb-4">
          <label className="block">
            <span className="mb-2 block text-xs font-medium text-slate-400">Search findings</span>
            <input
              type="search"
              value={findingSearch}
              onChange={(event) => setFindingSearch(event.target.value)}
              placeholder="Search title, description, file, repository, commit..."
              className="w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-3 text-sm text-slate-200 outline-none placeholder:text-slate-500 focus:border-blue-500"
            />
          </label>
        </div>

        <div className="mb-5 grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <FilterSelect label="Severity" value={severityFilter} onChange={setSeverityFilter}
            options={[
              ["", "All severities"], ["critical", "Critical"], ["high", "High"],
              ["medium", "Medium"], ["low", "Low"],
            ]} />
          <FilterSelect label="Status" value={statusFilter} onChange={setStatusFilter}
            options={[
              ["", "All statuses"], ["open", "Open"], ["resolved", "Resolved"],
              ["reopened", "Reopened"],
            ]} />
          <FilterSelect label="Repository" value={repositoryFilter} onChange={setRepositoryFilter}
            options={[["", "All repositories"], ...repositories.map((repo) => [repo, repo])]} />
          <FilterSelect label="Pull request" value={prFilter} onChange={setPrFilter}
            options={[["", "All pull requests"], ...pullRequestNumbers.map((number) => [String(number), `PR #${number}`])]} />
        </div>

        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <p className="text-sm text-slate-400">
            {findingsLoading ? "Loading findings..." : `${visibleFindings.length} of ${reviewFindings.length} finding(s) shown`}
          </p>
          <button onClick={loadFindings} disabled={findingsLoading}
            className="rounded-lg border border-slate-700 px-3 py-2 text-sm text-slate-300 hover:bg-slate-800 disabled:opacity-50">
            Refresh findings
          </button>
        </div>

        {actionError && (
          <p role="alert" className="mb-4 rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">
            {actionError}
          </p>
        )}
        {findingsError ? (
          <p className="text-red-400">Unable to load AI findings: {findingsError}</p>
        ) : findingsLoading ? (
          <p className="text-slate-400">Loading AI findings...</p>
        ) : visibleFindings.length === 0 ? (
          <div className="rounded-lg border border-slate-700 p-6 text-center">
            <p className="font-medium text-white">No findings match your search and filters</p>
            <p className="mt-2 text-sm text-slate-400">Try another search term or clear the filters.</p>
          </div>
        ) : (
          <div className="space-y-4">
            {visibleFindings.map((finding) => (
              <article key={finding.id} className="rounded-lg border border-slate-700 p-4">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <button
                      type="button"
                      onClick={() => setSelectedFinding(finding)}
                      className="text-left font-semibold text-white hover:text-blue-300"
                    >
                      {finding.title}
                    </button>
                    <p className="mt-1 text-xs text-slate-500">
                      {finding.repository} · PR #{finding.pr_number}
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <span className={`rounded-full px-3 py-1 text-xs font-medium ${getSeverityColor(finding.severity)}`}>
                      {finding.severity || "Medium"}
                    </span>
                    <span className={`rounded-full px-3 py-1 text-xs font-medium ${getStatusColor(finding.status)}`}>
                      {finding.status || "open"}
                    </span>
                    {finding.owasp_category && (
                      <span className="rounded-full bg-purple-500/15 px-3 py-1 text-xs font-medium text-purple-300">
                        {finding.owasp_category}
                      </span>
                    )}
                  </div>
                </div>

                <p className="mt-3 whitespace-pre-wrap text-sm text-slate-300">
                  {finding.description || "No description provided."}
                </p>

                <div className="mt-3 rounded-md bg-slate-900/70 p-3">
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Suggested fix</p>
                  <p className="mt-2 whitespace-pre-wrap text-sm text-slate-300">
                    {finding.suggested_fix || "No suggested fix provided."}
                  </p>
                </div>

                <div className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-500">
                  <span>File: {finding.filename || "Not specified"}</span>
                  <span>Line: {finding.line_number ?? "Not specified"}</span>
                  <span>Commit: {finding.commit_sha?.slice(0, 10) || "N/A"}</span>
                  {finding.resolved_at && (
                    <span>Resolved: {new Date(finding.resolved_at).toLocaleString()}</span>
                  )}
                </div>

                <div className="mt-4 flex flex-wrap justify-between gap-2">
                  <button
                    type="button"
                    onClick={() => setSelectedFinding(finding)}
                    className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300 hover:bg-slate-800"
                  >
                    View details
                  </button>
                  <button
                    onClick={() => handleFindingStatus(finding)}
                    disabled={busyFindingId === finding.id}
                    className={`rounded-lg px-4 py-2 text-sm font-medium disabled:cursor-not-allowed disabled:opacity-50 ${
                      finding.status === "resolved"
                        ? "border border-orange-500/40 text-orange-300 hover:bg-orange-500/10"
                        : "border border-emerald-500/40 text-emerald-300 hover:bg-emerald-500/10"
                    }`}
                  >
                    {busyFindingId === finding.id
                      ? "Updating..."
                      : finding.status === "resolved"
                        ? "Reopen finding"
                        : "Mark as resolved"}
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </>
    );
  }

  function renderReviewTrends() {
    const severityColors = {
      critical: "bg-red-400", high: "bg-orange-400",
      medium: "bg-amber-400", low: "bg-blue-400",
    };
    const daily = trends?.daily_findings || [];
    const labels = trends?.labels || [];
    const maxDaily = Math.max(1, ...daily);
    const repositoriesData = Object.entries(trends?.by_repository || {});
    const maxRepo = Math.max(1, ...repositoriesData.map(([, count]) => count));
    const severityEntries = Object.entries(trends?.severity_trends || {});
    const statusEntries = Object.entries(trends?.by_status || {});

    return (
      <section className="mt-8 rounded-xl border border-slate-800 bg-[#111c30] p-5 md:p-6">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="font-semibold text-white">Review Trends</h3>
            <p className="mt-1 text-xs text-slate-500">Finding activity from your saved AI reviews</p>
          </div>
          <div className="flex items-center gap-2">
            <label htmlFor="trend-days" className="text-xs text-slate-400">Period</label>
            <select id="trend-days" value={trendDays} onChange={(event) => setTrendDays(Number(event.target.value))}
              className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-200">
              <option value={7}>Last 7 days</option>
              <option value={30}>Last 30 days</option>
              <option value={90}>Last 90 days</option>
              <option value={365}>Last 365 days</option>
            </select>
            <button onClick={loadTrends} disabled={trendsLoading}
              className="rounded-lg border border-slate-700 px-3 py-2 text-sm text-slate-300 hover:bg-slate-800 disabled:opacity-50">Refresh</button>
          </div>
        </div>
        {trendsLoading ? <p className="text-sm text-slate-400">Loading review trends...</p> : trendsError ?
          <p role="alert" className="text-sm text-red-400">{trendsError}</p> : (
          <>
            <div className="mb-6 grid grid-cols-1 gap-3 sm:grid-cols-3">
              <div className="rounded-lg border border-slate-800 p-4"><p className="text-xs text-slate-400">Findings in period</p><p className="mt-2 text-2xl font-bold text-white">{trends?.total_in_period ?? 0}</p></div>
              <div className="rounded-lg border border-slate-800 p-4"><p className="text-xs text-slate-400">Repositories affected</p><p className="mt-2 text-2xl font-bold text-white">{repositoriesData.length}</p></div>
              <div className="rounded-lg border border-slate-800 p-4"><p className="text-xs text-slate-400">Days tracked</p><p className="mt-2 text-2xl font-bold text-white">{trends?.days ?? trendDays}</p></div>
            </div>
            <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
              <div className="rounded-lg border border-slate-800 p-4">
                <h4 className="mb-4 text-sm font-semibold text-white">Daily findings</h4>
                {daily.length === 0 || daily.every((value) => value === 0) ? <p className="text-sm text-slate-500">No findings in this period.</p> :
                  <div className="flex h-40 items-end gap-1 overflow-x-auto pb-6">
                    {daily.map((value, index) => <div key={labels[index] || index} title={`${labels[index]}: ${value} finding(s)`}
                      className="relative min-w-[5px] flex-1 rounded-t bg-blue-500/80 hover:bg-blue-400"
                      style={{ height: `${Math.max(value > 0 ? 4 : 1, (value / maxDaily) * 100)}%` }} />)}
                  </div>}
                <div className="flex justify-between text-[10px] text-slate-500"><span>{labels[0] || ""}</span><span>{labels[labels.length - 1] || ""}</span></div>
              </div>
              <div className="rounded-lg border border-slate-800 p-4">
                <h4 className="mb-4 text-sm font-semibold text-white">Severity trends</h4>
                {severityEntries.length === 0 ? <p className="text-sm text-slate-500">No severity data in this period.</p> :
                  <div className="space-y-3">{severityEntries.map(([severity, values]) => {
                    const total = values.reduce((sum, value) => sum + value, 0);
                    const width = Math.max(0, Math.min(100, (total / Math.max(1, trends.total_in_period)) * 100));
                    return <div key={severity}><div className="mb-1 flex justify-between text-xs"><span className="capitalize text-slate-300">{severity}</span><span className="text-slate-400">{total}</span></div><div className="h-2 overflow-hidden rounded bg-slate-800"><div className={`h-full ${severityColors[severity] || "bg-slate-400"}`} style={{ width: `${width}%` }} /></div></div>;
                  })}</div>}
              </div>
              <div className="rounded-lg border border-slate-800 p-4">
                <h4 className="mb-4 text-sm font-semibold text-white">Findings by repository</h4>
                {repositoriesData.length === 0 ? <p className="text-sm text-slate-500">No repository data in this period.</p> :
                  <div className="space-y-3">{repositoriesData.map(([repo, count]) => <div key={repo}><div className="mb-1 flex justify-between gap-3 text-xs"><span className="truncate text-slate-300">{repo}</span><span className="text-slate-400">{count}</span></div><div className="h-2 overflow-hidden rounded bg-slate-800"><div className="h-full bg-violet-400" style={{ width: `${(count / maxRepo) * 100}%` }} /></div></div>)}</div>}
              </div>
              <div className="rounded-lg border border-slate-800 p-4">
                <h4 className="mb-4 text-sm font-semibold text-white">Finding status</h4>
                {statusEntries.length === 0 ? <p className="text-sm text-slate-500">No status data in this period.</p> :
                  <div className="space-y-3">{statusEntries.map(([status, count]) => <div key={status} className="flex items-center justify-between rounded bg-slate-900/70 px-3 py-2"><span className="text-sm capitalize text-slate-300">{status}</span><span className="font-semibold text-white">{count}</span></div>)}</div>}
              </div>
            </div>
          </>
        )}
      </section>
    );
  }

  function renderRepositoryHealth() {
    const getHealthColor = (score) => {
      if (score >= 90) return "text-emerald-400";
      if (score >= 75) return "text-green-400";
      if (score >= 50) return "text-amber-400";
      return "text-red-400";
    };

    const getHealthBarColor = (score) => {
      if (score >= 90) return "bg-emerald-400";
      if (score >= 75) return "bg-green-400";
      if (score >= 50) return "bg-amber-400";
      return "bg-red-400";
    };

    return (
      <section className="mt-8 rounded-xl border border-slate-800 bg-[#111c30] p-5 md:p-6">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="font-semibold text-white">Repository Health Score</h3>
            <p className="mt-1 text-xs text-slate-500">
              An indicative score based on saved AI review findings
            </p>
          </div>
          <button
            type="button"
            onClick={loadRepositoryHealth}
            disabled={healthLoading}
            className="rounded-lg border border-slate-700 px-3 py-2 text-sm text-slate-300 hover:bg-slate-800 disabled:opacity-50"
          >
            {healthLoading ? "Refreshing..." : "Refresh"}
          </button>
        </div>

        {healthLoading ? (
          <p className="text-sm text-slate-400">Loading repository health...</p>
        ) : healthError ? (
          <p role="alert" className="text-sm text-red-400">{healthError}</p>
        ) : repositoryHealth.length === 0 ? (
          <p className="text-sm text-slate-400">
            No repositories with saved findings are available yet.
          </p>
        ) : (
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            {repositoryHealth.map((repo) => (
              <article
                key={repo.repository}
                className="rounded-lg border border-slate-800 bg-slate-900/40 p-4"
              >
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="min-w-0">
                    <h4 className="break-all text-sm font-semibold text-white">
                      {repo.repository}
                    </h4>
                    <p className="mt-1 text-xs text-slate-500">
                      {repo.total_findings} saved finding(s)
                    </p>
                  </div>
                  <div className="text-right">
                    <p className={`text-2xl font-bold ${getHealthColor(repo.health_score)}`}>
                      {repo.health_score}
                      <span className="text-sm font-medium text-slate-500">/100</span>
                    </p>
                    <p className={`text-xs ${getHealthColor(repo.health_score)}`}>
                      {repo.health_label}
                    </p>
                  </div>
                </div>

                <div
                  className="mt-4 h-2 overflow-hidden rounded-full bg-slate-800"
                  role="progressbar"
                  aria-valuenow={repo.health_score}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  aria-label={`${repo.repository} health score`}
                >
                  <div
                    className={`h-full rounded-full ${getHealthBarColor(repo.health_score)}`}
                    style={{ width: `${Math.max(0, Math.min(100, repo.health_score))}%` }}
                  />
                </div>

                <div className="mt-4 flex flex-wrap gap-x-4 gap-y-2 text-xs text-slate-400">
                  <span>Critical: {repo.by_severity?.critical ?? 0}</span>
                  <span>High: {repo.by_severity?.high ?? 0}</span>
                  <span>Medium: {repo.by_severity?.medium ?? 0}</span>
                  <span>Low: {repo.by_severity?.low ?? 0}</span>
                  <span>Open: {repo.by_status?.open ?? 0}</span>
                  <span>Resolved: {repo.by_status?.resolved ?? 0}</span>
                  <span>Reopened: {repo.by_status?.reopened ?? 0}</span>
                </div>
              </article>
            ))}
          </div>
        )}
        <p className="mt-4 text-xs text-slate-500">
          This score reflects recorded findings and their severity/status; it is not a complete security audit.
        </p>
      </section>
    );
  }

  function renderOwaspSecurity() {
    const categories = owaspAnalytics?.categories || [];
    const maxCategory = Math.max(1, ...categories.map((item) => item.total || 0));
    const topCategories = categories.filter((item) => item.total > 0).slice(0, 5);
    const severityColors = {
      critical: "bg-red-400",
      high: "bg-orange-400",
      medium: "bg-amber-400",
      low: "bg-blue-400",
    };
    const trendCategories = Object.entries(owaspAnalytics?.trend?.categories || {})
      .map(([category, values]) => ({
        category,
        total: values.reduce((sum, value) => sum + value, 0),
      }))
      .filter((item) => item.total > 0)
      .sort((a, b) => b.total - a.total)
      .slice(0, 5);

    return (
      <div className="space-y-6">
        <section className="rounded-xl border border-slate-800 bg-[#111c30] p-5 md:p-6">
          <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="font-semibold text-white">OWASP Top 10:2025 Security Overview</h3>
              <p className="mt-1 text-xs text-slate-500">Classification of security findings saved by your AI code reviewer</p>
            </div>
            <div className="flex items-center gap-2">
              <label htmlFor="owasp-days" className="text-xs text-slate-400">Trend period</label>
              <select id="owasp-days" value={owaspDays}
                onChange={(event) => setOwaspDays(Number(event.target.value))}
                className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-200">
                <option value={7}>7 days</option>
                <option value={30}>30 days</option>
                <option value={90}>90 days</option>
                <option value={365}>365 days</option>
              </select>
              <button type="button" onClick={loadOwaspAnalytics} disabled={owaspLoading}
                className="rounded-lg border border-slate-700 px-3 py-2 text-sm text-slate-300 hover:bg-slate-800 disabled:opacity-50">
                {owaspLoading ? "Refreshing..." : "Refresh"}
              </button>
            </div>
          </div>

          {owaspLoading ? (
            <p className="text-sm text-slate-400">Loading OWASP analytics...</p>
          ) : owaspError ? (
            <p role="alert" className="text-sm text-red-400">Unable to load OWASP analytics: {owaspError}</p>
          ) : (
            <>
              <div className="mb-6 grid grid-cols-1 gap-3 sm:grid-cols-3">
                <div className="rounded-lg border border-slate-800 p-4">
                  <p className="text-xs text-slate-400">Classified security findings</p>
                  <p className="mt-2 text-2xl font-bold text-white">{owaspAnalytics?.total_classified_findings ?? 0}</p>
                </div>
                <div className="rounded-lg border border-slate-800 p-4">
                  <p className="text-xs text-slate-400">Unclassified findings</p>
                  <p className="mt-2 text-2xl font-bold text-amber-300">{owaspAnalytics?.unclassified_findings ?? 0}</p>
                </div>
                <div className="rounded-lg border border-slate-800 p-4">
                  <p className="text-xs text-slate-400">Most common category</p>
                  <p className="mt-2 text-sm font-semibold text-purple-300">
                    {owaspAnalytics?.most_common_category || "No classified findings"}
                  </p>
                </div>
              </div>

              <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
                <div className="rounded-lg border border-slate-800 p-4">
                  <h4 className="mb-4 text-sm font-semibold text-white">Findings by OWASP category</h4>
                  {categories.length === 0 ? (
                    <p className="text-sm text-slate-500">No OWASP category data available.</p>
                  ) : (
                    <div className="space-y-4">
                      {categories.map((item) => (
                        <div key={item.category}>
                          <div className="mb-1 flex items-start justify-between gap-3 text-xs">
                            <span className="text-slate-300">{item.category}</span>
                            <span className="shrink-0 font-semibold text-white">{item.total}</span>
                          </div>
                          <div className="h-2 overflow-hidden rounded-full bg-slate-800">
                            <div className="h-full rounded-full bg-purple-400"
                              style={{ width: `${(item.total / maxCategory) * 100}%` }} />
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                <div className="rounded-lg border border-slate-800 p-4">
                  <h4 className="mb-4 text-sm font-semibold text-white">Severity by OWASP category</h4>
                  {categories.every((item) => item.total === 0) ? (
                    <p className="text-sm text-slate-500">No classified findings to break down.</p>
                  ) : (
                    <div className="space-y-4">
                      {categories.filter((item) => item.total > 0).map((item) => (
                        <div key={item.category}>
                          <p className="mb-2 text-xs text-slate-300">{item.category}</p>
                          <div className="flex h-3 overflow-hidden rounded-full bg-slate-800" title={`${item.total} finding(s)`}>
                            {Object.entries(item.by_severity || {}).map(([severity, count]) => count > 0 ? (
                              <div key={severity} className={severityColors[severity] || "bg-slate-400"}
                                style={{ width: `${(count / item.total) * 100}%` }}
                                title={`${severity}: ${count}`} />
                            ) : null)}
                          </div>
                          <div className="mt-2 flex flex-wrap gap-x-3 gap-y-1 text-[11px] text-slate-500">
                            {Object.entries(item.by_severity || {}).map(([severity, count]) => (
                              <span key={severity} className="capitalize">{severity}: {count}</span>
                            ))}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                  <div className="mt-4 flex flex-wrap gap-3 border-t border-slate-800 pt-3 text-xs text-slate-400">
                    {Object.entries(severityColors).map(([severity, color]) => (
                      <span key={severity} className="flex items-center gap-1.5 capitalize">
                        <span className={`h-2.5 w-2.5 rounded-sm ${color}`} />{severity}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="rounded-lg border border-slate-800 p-4">
                  <h4 className="mb-3 text-sm font-semibold text-white">Most common OWASP categories</h4>
                  {topCategories.length === 0 ? (
                    <p className="text-sm text-slate-500">No classified findings yet.</p>
                  ) : (
                    <ol className="space-y-3">
                      {topCategories.map((item, index) => (
                        <li key={item.category} className="flex items-center justify-between gap-3 rounded-lg bg-slate-900/70 p-3">
                          <span className="text-sm text-slate-300">{index + 1}. {item.category}</span>
                          <span className="rounded-full bg-purple-500/15 px-3 py-1 text-xs font-semibold text-purple-300">{item.total}</span>
                        </li>
                      ))}
                    </ol>
                  )}
                </div>

                <div className="rounded-lg border border-slate-800 p-4">
                  <h4 className="mb-3 text-sm font-semibold text-white">OWASP finding trends</h4>
                  <p className="mb-3 text-xs text-slate-500">Top categories in the selected {owaspDays}-day period</p>
                  {trendCategories.length === 0 ? (
                    <p className="text-sm text-slate-500">No classified findings in this period.</p>
                  ) : (
                    <div className="space-y-3">
                      {trendCategories.map((item) => (
                        <div key={item.category} className="flex items-center justify-between gap-3">
                          <span className="min-w-0 text-xs text-slate-300">{item.category}</span>
                          <span className="shrink-0 text-sm font-semibold text-white">{item.total}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </>
          )}
        </section>
      </div>
    );
  }


  function renderVerificationAnalytics() {
    const total = verificationAnalytics?.total_verifications ?? 0;
    const statuses = verificationAnalytics?.by_status ?? {};
    const percentages =
      verificationAnalytics?.verification_percentages ?? {};

    const metrics = [
      {
        label: "Verified findings",
        count: statuses.verified ?? 0,
        percentage: percentages.verified ?? 0,
        color: "text-emerald-300",
        bar: "bg-emerald-400",
      },
      {
        label: "Rejected findings",
        count: statuses.rejected ?? 0,
        percentage: percentages.rejected ?? 0,
        color: "text-red-300",
        bar: "bg-red-400",
      },
      {
        label: "Inconclusive findings",
        count: statuses.inconclusive ?? 0,
        percentage: percentages.inconclusive ?? 0,
        color: "text-amber-300",
        bar: "bg-amber-400",
      },
    ];

    return (
      <section className="mt-8 rounded-xl border border-slate-800 bg-[#111c30] p-5 md:p-6">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="font-semibold text-white">
              AI Finding Verification Analytics
            </h3>
            <p className="mt-1 text-xs text-slate-500">
              Evidence-based verification results from the LangGraph workflow
            </p>
          </div>

          <button
            type="button"
            onClick={loadVerificationAnalytics}
            disabled={verificationLoading}
            className="rounded-lg border border-slate-700 px-3 py-2 text-sm text-slate-300 hover:bg-slate-800 disabled:opacity-50"
          >
            {verificationLoading ? "Refreshing..." : "Refresh"}
          </button>
        </div>

        {verificationLoading ? (
          <p className="text-sm text-slate-400">
            Loading verification analytics...
          </p>
        ) : verificationError ? (
          <p role="alert" className="text-sm text-red-400">
            Unable to load verification analytics: {verificationError}
          </p>
        ) : (
          <>
            <div className="mb-5 grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div className="rounded-lg border border-slate-800 p-4">
                <p className="text-xs text-slate-400">
                  Total verification decisions
                </p>
                <p className="mt-2 text-2xl font-bold text-white">
                  {total}
                </p>
              </div>

              <div className="rounded-lg border border-slate-800 p-4">
                <p className="text-xs text-slate-400">
                  Average verification confidence
                </p>
                <p className="mt-2 text-2xl font-bold text-purple-300">
                  {(
                    (verificationAnalytics?.average_confidence ?? 0) * 100
                  ).toFixed(1)}
                  %
                </p>
              </div>
            </div>

            <div className="space-y-5">
              {metrics.map((metric) => (
                <div key={metric.label}>
                  <div className="mb-2 flex items-center justify-between gap-3">
                    <span className="text-sm text-slate-300">
                      {metric.label}
                    </span>
                    <span className={`text-sm font-semibold ${metric.color}`}>
                      {metric.count} ({Number(metric.percentage).toFixed(1)}%)
                    </span>
                  </div>

                  <div className="h-3 overflow-hidden rounded-full bg-slate-800">
                    <div
                      className={`h-full rounded-full ${metric.bar}`}
                      style={{
                        width: `${Math.max(
                          0,
                          Math.min(100, Number(metric.percentage) || 0)
                        )}%`,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>

            {total === 0 && (
              <p className="mt-5 text-xs text-slate-500">
                No verification records are available yet. Run a new GitHub
                pull request review to populate these analytics.
              </p>
            )}
          </>
        )}
      </section>
    );
  }


  function renderDashboard() {
    return (
      <>
        <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {stats.map((stat) => (
            <div key={stat.label} className="rounded-xl border border-slate-800 bg-[#111c30] p-5">
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-400">{stat.label}</p>
                <span className="text-xl">{stat.icon}</span>
              </div>
              <h3 className="mt-4 text-3xl font-bold text-white">{stat.value}</h3>
              <p className="mt-2 text-xs text-slate-500">{stat.change}</p>
            </div>
          ))}
        </section>

        {renderRepositoryHealth()}

        {renderReviewTrends()}
        {renderVerificationAnalytics()}

        <section className="mt-8 overflow-hidden rounded-xl border border-slate-800 bg-[#111c30]">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 p-5">
            <div>
              <h3 className="font-semibold text-white">Recent Pull Requests</h3>
              <p className="mt-1 text-xs text-slate-500">Live data from your GitHub repository</p>
            </div>
            <button onClick={() => setActivePage("Pull Requests")} className="text-sm text-blue-400 hover:text-blue-300">
              View all →
            </button>
          </div>
          <div className="p-5">{renderPullRequests()}</div>
        </section>

        <section className="mt-8 overflow-hidden rounded-xl border border-slate-800 bg-[#111c30]">
          <div className="border-b border-slate-800 p-5">
            <h3 className="font-semibold text-white">Recent Reviewed Commits</h3>
            <p className="mt-1 text-xs text-slate-500">Actual review history from your SQLite database</p>
          </div>
          {renderReviewHistory()}
        </section>

        <section className="mt-8 rounded-xl border border-slate-800 bg-[#111c30]">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 p-5">
            <div>
              <h3 className="font-semibold text-white">Recent AI Findings</h3>
              <p className="mt-1 text-xs text-slate-500">Live findings saved from Claude code reviews</p>
            </div>
            <button onClick={() => setActivePage("Issues & Findings")} className="text-sm text-blue-400 hover:text-blue-300">
              View all →
            </button>
          </div>
          <div className="space-y-3 p-5">
            {findingsLoading ? (
              <p className="text-slate-400">Loading AI findings...</p>
            ) : findingsError ? (
              <p className="text-red-400">{findingsError}</p>
            ) : reviewFindings.length === 0 ? (
              <p className="text-slate-400">No AI findings have been saved yet.</p>
            ) : (
              reviewFindings.slice(0, 4).map((finding) => (
                <div key={finding.id} className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <p className="text-sm text-slate-200">{finding.title}</p>
                    <p className="mt-1 text-xs text-slate-500">
                      {finding.filename || "File not specified"}
                      {finding.line_number != null ? ` · Line ${finding.line_number}` : ""}
                    </p>
                  </div>
                  <span className={`rounded-full px-3 py-1 text-xs font-medium ${getSeverityColor(finding.severity)}`}>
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
          <PagePanel title="Repositories" description="Manage your connected GitHub repositories.">
            <div className="rounded-lg border border-slate-700 p-4">
              <p className="font-semibold text-white">Revelosoft-Team / AI-code-reviewer</p>
              <p className="mt-2 text-sm text-emerald-400">GitHub repository · Connected</p>
            </div>
          </PagePanel>
        );
      case "Pull Requests":
        return (
          <PagePanel title="Pull Requests" description="Live pull requests retrieved from your GitHub repository.">
            {renderPullRequests()}
          </PagePanel>
        );
      case "Issues & Findings":
        return (
          <PagePanel title="Issues & Findings" description="Filter, review, resolve, and reopen AI-generated security and code quality findings.">
            {renderFindings()}
          </PagePanel>
        );
      case "OWASP Security":
        return (
          <PagePanel title="OWASP Security" description="Explore your findings against the OWASP Top 10:2025 categories.">
            {renderOwaspSecurity()}
          </PagePanel>
        );
      case "Notifications":
        return (
          <PagePanel title="Notifications" description="Manage your review notification preferences.">
            <div className="rounded-lg border border-slate-700 p-4">
              <p className="font-medium text-white">Email notifications</p>
              <p className="mt-2 text-sm text-emerald-400">Configured in backend</p>
            </div>
          </PagePanel>
        );
      case "Settings":
        return (
          <PagePanel title="Settings" description="Application configuration and preferences.">
            <div className="rounded-lg border border-slate-700 p-4">
              <p className="font-medium text-white">AI Code Reviewer</p>
              <p className="mt-2 text-sm text-slate-400">Frontend version: Development</p>
              <p className="mt-2 text-sm text-slate-400">Backend: Existing FastAPI application</p>
            </div>
          </PagePanel>
        );
      default:
        return renderDashboard();
    }
  }

  return (
    <div className="flex min-h-screen bg-[#0b1120] text-slate-200">
      <aside className="hidden w-64 shrink-0 flex-col border-r border-slate-800 bg-[#0f172a] p-5 md:flex">
        <div className="mb-10 flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-600 text-xl">🤖</div>
          <div>
            <h1 className="font-bold text-white">CodeReviewer</h1>
            <p className="text-xs text-slate-500">AI Powered Platform</p>
          </div>
        </div>

        {menuGroups.map((group) => (
          <div key={group.title} className="mb-8">
            <p className="mb-3 text-xs uppercase tracking-widest text-slate-500">{group.title}</p>
            <nav className="space-y-2">
              {group.items.map((item) => (
                <button key={item.name} onClick={() => setActivePage(item.name)}
                  className={`flex w-full items-center gap-3 rounded-lg px-4 py-3 text-left transition ${
                    activePage === item.name
                      ? "bg-blue-600/15 text-blue-400"
                      : "text-slate-400 hover:bg-slate-800 hover:text-white"
                  }`}>
                  <span>{item.icon}</span>
                  {item.name}
                </button>
              ))}
            </nav>
          </div>
        ))}

        <div className="mt-auto rounded-xl border border-slate-700 bg-slate-800/50 p-4">
          <div className="flex items-center gap-2 text-sm text-emerald-400">
            <span>●</span> API status
          </div>
          <p className="mt-2 text-xs text-slate-500">
            {apiError || prError || findingsError
              ? "One or more APIs could not be reached"
              : "Dashboard APIs connected"}
          </p>
        </div>
      </aside>

      <main className="min-w-0 flex-1 p-5 md:p-8">
        <header className="mb-8 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-sm text-slate-500">Workspace / {activePage}</p>
            <h2 className="mt-2 text-2xl font-bold text-white md:text-3xl">{activePage}</h2>
            <p className="mt-1 text-sm text-slate-400">AI Code Reviewer workspace</p>
          </div>
          <div className="flex items-center gap-3">
            <div className="rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300">Demo workspace</div>
            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-blue-600 font-bold text-white">N</div>
          </div>
        </header>

        {renderPage()}

        {renderFindingDetails()}

        <footer className="mt-8 border-t border-slate-800 pt-5 text-center text-xs text-slate-500">
          AI Code Reviewer · Powered by Claude AI
        </footer>
      </main>
    </div>
  );
}

function FilterSelect({ label, value, onChange, options }) {
  return (
    <label className="block">
      <span className="mb-2 block text-xs font-medium text-slate-400">{label}</span>
      <select value={value} onChange={(event) => onChange(event.target.value)}
        className="w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2.5 text-sm text-slate-200 outline-none focus:border-blue-500">
        {options.map(([optionValue, optionLabel]) => (
          <option key={`${label}-${optionValue}`} value={optionValue}>{optionLabel}</option>
        ))}
      </select>
    </label>
  );
}

function getSeverityColor(severity) {
  switch ((severity || "medium").toLowerCase()) {
    case "critical": return "bg-red-500/15 text-red-400";
    case "high": return "bg-orange-500/15 text-orange-400";
    case "medium": return "bg-amber-500/15 text-amber-400";
    case "low": return "bg-blue-500/15 text-blue-400";
    default: return "bg-slate-700 text-slate-300";
  }
}

function getStatusColor(status) {
  switch ((status || "open").toLowerCase()) {
    case "resolved": return "bg-emerald-500/15 text-emerald-400";
    case "reopened": return "bg-orange-500/15 text-orange-400";
    default: return "bg-amber-500/15 text-amber-400";
  }
}

function PagePanel({ title, description, children }) {
  return (
    <section className="rounded-xl border border-slate-800 bg-[#111c30] p-5 md:p-6">
      <h3 className="text-lg font-semibold text-white">{title}</h3>
      <p className="mb-6 mt-2 text-sm text-slate-400">{description}</p>
      {children}
    </section>
  );
}

export default App;
