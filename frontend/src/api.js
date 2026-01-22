const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function parseError(response) {
  try {
    const data = await response.json();
    if (data && typeof data.detail === 'string') return data.detail;
    if (data && typeof data.message === 'string') return data.message;
  } catch {
    // ignore json parsing errors
  }
  return `Request failed (${response.status})`;
}

export async function uploadDocument(file) {
  const formData = new FormData();
  formData.append('file', file);
  const response = await fetch(`${API_BASE}/documents`, {
    method: 'POST',
    body: formData,
  });
  if (!response.ok) {
    throw new Error(await parseError(response));
  }
  return response.json();
}

export async function getDocuments(tagFilter = null) {
  const url = tagFilter
    ? `${API_BASE}/documents?tag=${encodeURIComponent(tagFilter)}`
    : `${API_BASE}/documents`;
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(await parseError(response));
  }
  return response.json();
}

export async function getDocument(id) {
  const response = await fetch(`${API_BASE}/documents/${id}`);
  if (!response.ok) {
    throw new Error(await parseError(response));
  }
  return response.json();
}

export async function deleteDocument(id) {
  const response = await fetch(`${API_BASE}/documents/${id}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    throw new Error(await parseError(response));
  }
  return response.json();
}

export async function searchDocuments(query) {
  const response = await fetch(`${API_BASE}/search?q=${encodeURIComponent(query)}`);
  if (!response.ok) {
    throw new Error(await parseError(response));
  }
  return response.json();
}

export async function getTags() {
  const response = await fetch(`${API_BASE}/tags`);
  if (!response.ok) {
    throw new Error(await parseError(response));
  }
  return response.json();
}

export async function addTagToDocument(documentId, tagName) {
  const response = await fetch(
    `${API_BASE}/documents/${documentId}/tags?tag_name=${encodeURIComponent(tagName)}`,
    { method: 'POST' }
  );
  if (!response.ok) {
    throw new Error(await parseError(response));
  }
  return response.json();
}

export async function removeTagFromDocument(documentId, tagId) {
  const response = await fetch(`${API_BASE}/documents/${documentId}/tags/${tagId}`, {
    method: 'DELETE',
  });
  if (!response.ok) {
    throw new Error(await parseError(response));
  }
  return response.json();
}
