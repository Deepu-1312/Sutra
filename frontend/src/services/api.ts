import axios from 'axios';

const api = axios.create({
  baseURL: 'https://sutra-backend-50044365469.development.catalystappsail.in',
  headers: { 'Content-Type': 'application/json' },
});

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('sutra_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;

// ── Auth ──────────────────────────────────────────────────────
export const login = (username: string, password: string) =>
  api.post('/auth/login', { username, password });

export const getMe = () => api.get('/auth/me');
export const getUsers = () => api.get('/auth/users');

// ── Incidents ─────────────────────────────────────────────────
export const getIncidents = (params?: Record<string, string | number>) =>
  api.get('/incidents/', { params });

export const getStats = () => api.get('/incidents/stats');
export const getDistricts = () => api.get('/incidents/districts');
export const getStations = (district: string) =>
  api.get('/incidents/stations', { params: { district } });

export const getGeoJSON = (params?: Record<string, string | number>) =>
  api.get('/incidents/geojson', { params });

export const getSpatialHotspots = (params?: Record<string, string | number>) =>
  api.get('/spatial/hotspots', { params });

export const getEmergingAlerts = () =>
  api.get('/emerging/alerts');

export const getNetworkGraph = (entity?: string) =>
  api.get('/network/graph', { params: entity ? { entity } : {} });

export const getCommunities = () =>
  api.get('/network/communities');

export const ingestFile = (file: File) => {
  const form = new FormData();
  form.append('file', file);
  return api.post('/incidents/ingest', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
};

// ── Health / Audit ────────────────────────────────────────────
export const getHealth = () => api.get('/health');
export const getAuditLog = (limit = 50) =>
  api.get('/audit', { params: { limit } });

// ── Predictions / RTM / Validation (Phase 4 & 4.5) ─────────────
export const getKnoxTest = (crimeHead = 'burglary') =>
  api.get('/forecasting/knox', { params: { crime_head: crimeHead } });

export const getForecast = (crimeHead = 'burglary') =>
  api.get('/forecasting/predict', { params: { crime_head: crimeHead } });

export const getRtmSurface = (district = 'Bengaluru City', crimeHead = 'burglary') =>
  api.get('/risk_terrain/surface', { params: { district, crime_head: crimeHead } });

export const getRtmExplain = (h3Index: string, district = 'Bengaluru City', crimeHead = 'burglary') =>
  api.get('/risk_terrain/explain', { params: { h3_index: h3Index, district, crime_head: crimeHead } });

export const getPatrolPlan = (district = 'Bengaluru City', crimeHead = 'burglary') =>
  api.get('/deployment/plan', { params: { district, crime_head: crimeHead } });

export const getValidationMetrics = () =>
  api.get('/validation/metrics');

export const getOffenders = () =>
  api.get('/validation/offenders');

export const getScoringConfig = () =>
  api.get('/validation/config');

// ── Sociology / Phase 6 ───────────────────────────────────────
export const getSociologyCorrelation = (district?: string) =>
  api.get('/sociology/correlation', { params: district ? { district } : {} });

export const getSociologyTheory = (district = 'Bengaluru City') =>
  api.get('/sociology/theory', { params: { district } });

// ── Decision Support / Phase 6 ────────────────────────────────
export const getTimeline = (firNo?: string, accusedId?: string) =>
  api.get('/decision_support/timeline', { params: { fir_no: firNo, accused_id: accusedId } });

export const getSimilarCases = (firNo: string) =>
  api.get('/decision_support/similar', { params: { fir_no: firNo } });

export const getLeads = (firNo: string) =>
  api.get('/decision_support/leads', { params: { fir_no: firNo } });
