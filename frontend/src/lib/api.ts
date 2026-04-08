import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export const apiClient = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
})

// ──────────────────────────────
// Connections
// ──────────────────────────────
export const connectionsApi = {
  list: () => apiClient.get('/api/connections').then((r) => r.data),
  get: (id: string) => apiClient.get(`/api/connections/${id}`).then((r) => r.data),
  create: (data: unknown) => apiClient.post('/api/connections', data).then((r) => r.data),
  update: (id: string, data: unknown) => apiClient.put(`/api/connections/${id}`, data).then((r) => r.data),
  test: (id: string) => apiClient.post(`/api/connections/${id}/test`).then((r) => r.data),
  delete: (id: string) => apiClient.delete(`/api/connections/${id}`).then((r) => r.data),
}

// ──────────────────────────────
// Data Views
// ──────────────────────────────
export const dataViewsApi = {
  list: () => apiClient.get('/api/data-views').then((r) => r.data),
  get: (id: string) => apiClient.get(`/api/data-views/${id}`).then((r) => r.data),
  create: (data: unknown) => apiClient.post('/api/data-views', data).then((r) => r.data),
  update: (id: string, data: unknown) => apiClient.put(`/api/data-views/${id}`, data).then((r) => r.data),
  load: (id: string, params: unknown) =>
    apiClient.post(`/api/data-views/${id}/load`, params).then((r) => r.data),
  bulkLoad: (data: unknown) => apiClient.post('/api/data-views/bulk-load', data).then((r) => r.data),
  history: (id: string) => apiClient.get(`/api/data-views/${id}/history`).then((r) => r.data),
  delete: (id: string) => apiClient.delete(`/api/data-views/${id}`).then((r) => r.data),
}

// ──────────────────────────────
// Batch Jobs
// ──────────────────────────────
export const batchJobsApi = {
  list: () => apiClient.get('/api/batch-jobs').then((r) => r.data),
  get: (id: string) => apiClient.get(`/api/batch-jobs/${id}`).then((r) => r.data),
  create: (data: unknown) => apiClient.post('/api/batch-jobs', data).then((r) => r.data),
  update: (id: string, data: unknown) => apiClient.put(`/api/batch-jobs/${id}`, data).then((r) => r.data),
  run: (id: string, data: unknown) =>
    apiClient.post(`/api/batch-jobs/${id}/run`, data).then((r) => r.data),
  getRuns: (id: string) => apiClient.get(`/api/batch-jobs/${id}/runs`).then((r) => r.data),
  getRun: (runId: string) => apiClient.get(`/api/batch-runs/${runId}`).then((r) => r.data),
  getRunErrors: (runId: string) =>
    apiClient.get(`/api/batch-runs/${runId}/errors`).then((r) => r.data),
  delete: (id: string) => apiClient.delete(`/api/batch-jobs/${id}`).then((r) => r.data),
}

// ──────────────────────────────
// Dashboard / Menu
// ──────────────────────────────
export const dashboardApi = {
  summary: () => apiClient.get('/api/dashboard/summary').then((r) => r.data),
  menu: () => apiClient.get('/api/menu').then((r) => r.data),
}

// ──────────────────────────────
// Logs
// ──────────────────────────────
export const logsApi = {
  getLogs: (limit = 100) => apiClient.get(`/api/logs?limit=${limit}`).then((r) => r.data),
  getAuditEvents: (limit = 100) =>
    apiClient.get(`/api/audit-events?limit=${limit}`).then((r) => r.data),
}
