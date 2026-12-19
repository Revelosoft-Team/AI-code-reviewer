
const API_BASE_URL = "http://127.0.0.1:8001";

export async function getReviewHistory() {
  const response = await fetch(
    `${API_BASE_URL}/api/dashboard/reviews`
  );

  if (!response.ok) {
    throw new Error("Unable to fetch review history");
  }

  return await response.json();
}


export async function getPullRequests() {
  const response = await fetch(
    `${API_BASE_URL}/api/dashboard/pull-requests`
  );

  if (!response.ok) {
    throw new Error("Unable to fetch pull requests");
  }

  return await response.json();
}

export async function getFindings() {
  const response = await fetch(
    `${API_BASE_URL}/api/dashboard/findings`
  );

  if (!response.ok) {
    throw new Error("Unable to fetch AI findings");
  }

  return await response.json();
}

