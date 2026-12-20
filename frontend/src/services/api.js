const API_BASE_URL = "http://127.0.0.1:8000";

// Get review history
export async function getReviewHistory() {
  const response = await fetch(`${API_BASE_URL}/api/dashboard/reviews`);
  if (!response.ok) throw new Error("Unable to fetch review history");
  return await response.json();
}

// Get GitHub pull requests
export async function getPullRequests() {
  const response = await fetch(`${API_BASE_URL}/api/dashboard/pull-requests`);
  if (!response.ok) throw new Error("Unable to fetch pull requests");
  return await response.json();
}

// Get AI findings with optional filters
export async function getFindings(filters = {}) {
  const params = new URLSearchParams();

  if (filters.severity) params.append("severity", filters.severity);
  if (filters.repository) params.append("repository", filters.repository);
  if (filters.pr_number) params.append("pr_number", filters.pr_number);
  if (filters.status) params.append("status", filters.status);

  const query = params.toString();
  const response = await fetch(
    `${API_BASE_URL}/api/dashboard/findings${query ? `?${query}` : ""}`
  );

  if (!response.ok) throw new Error("Unable to fetch AI findings");
  return await response.json();
}

// Resolve a finding
export async function resolveFinding(findingId) {
  const response = await fetch(
    `${API_BASE_URL}/api/dashboard/findings/${findingId}/resolve`,
    { method: "PATCH" }
  );

  if (!response.ok) throw new Error("Unable to resolve finding");
  return await response.json();
}

// Reopen a finding
export async function reopenFinding(findingId) {
  const response = await fetch(
    `${API_BASE_URL}/api/dashboard/findings/${findingId}/reopen`,
    { method: "PATCH" }
  );

  if (!response.ok) throw new Error("Unable to reopen finding");
  return await response.json();
}

// Get finding analytics
export async function getFindingAnalytics() {
  const response = await fetch(
    `${API_BASE_URL}/api/dashboard/findings/analytics`
  );

  if (!response.ok) throw new Error("Unable to fetch finding analytics");
  return await response.json();
}

// Get status history for one finding
export async function getFindingHistory(findingId) {
  const response = await fetch(
    `${API_BASE_URL}/api/dashboard/findings/${findingId}/history`
  );

  if (!response.ok) {
    throw new Error("Unable to fetch finding history");
  }

  return await response.json();
}

// Get review trends
export async function getFindingTrends() {
  const response = await fetch(
    `${API_BASE_URL}/api/dashboard/findings/trends`
  );

  if (!response.ok) {
    throw new Error("Unable to fetch finding trends");
  }

  return await response.json();
}

// Get repository health scores
export async function getRepositoryHealth() {
  const response = await fetch(
    `${API_BASE_URL}/api/dashboard/repositories/health`
  );

  if (!response.ok) {
    throw new Error("Unable to fetch repository health");
  }

  return await response.json();
}


// Get OWASP Top 10:2025 security analytics
export async function getOwaspAnalytics(days = 30) {
  const response = await fetch(
    `${API_BASE_URL}/api/dashboard/owasp/analytics?days=${days}`
  );

  if (!response.ok) {
    throw new Error("Unable to fetch OWASP analytics");
  }

  return await response.json();
}

// Get AI finding verification analytics
export async function getVerificationAnalytics() {
  const response = await fetch(
    `${API_BASE_URL}/api/dashboard/verification-analytics`
  );

  if (!response.ok) {
    throw new Error("Unable to fetch verification analytics");
  }

  return await response.json();
}