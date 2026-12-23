import axios from 'axios';

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5000/api'
).replace(/\/$/, '');
const AUTH_TOKEN_KEY = 'landguard_auth_token';

const api = axios.create({
  baseURL: API_BASE_URL,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem(AUTH_TOKEN_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem(AUTH_TOKEN_KEY);
    }
    return Promise.reject(error);
  },
);

const saveAuthResponse = (data) => {
  if (data?.token) localStorage.setItem(AUTH_TOKEN_KEY, data.token);
  return data;
};

export const clearAuthToken = () => localStorage.removeItem(AUTH_TOKEN_KEY);
export const getAuthToken = () => localStorage.getItem(AUTH_TOKEN_KEY);

export const createApplication = async (dataOrName, phoneNumber) => {
  const payload = typeof dataOrName === 'object' ? dataOrName : { applicant_name: dataOrName, phone_number: phoneNumber };
  const res = await api.post('/applications', payload);
  return res.data;
};

export const getApplicationsHistory = async (district, taluk) => {
  const params = {};
  if (district) params.district = district;
  if (taluk) params.taluk = taluk;
  const res = await api.get('/applications', { params });
  return res.data;
};

export const getApplications = getApplicationsHistory;

export const applicantLogin = async (data) => {
  const res = await api.post('/auth/applicant/login', data);
  return saveAuthResponse(res.data);
};

export const applicantRegister = async (data) => {
  const res = await api.post('/auth/applicant/register', data);
  return saveAuthResponse(res.data);
};

export const officerLogin = async (data) => {
  const res = await api.post('/auth/officer/login', data);
  return saveAuthResponse(res.data);
};

export const getApplicationDetails = async (appId) => {
  const res = await api.get(`/applications/${appId}`);
  return res.data;
};

export const uploadDocument = async (appId, fileObj, docType) => {
  const formData = new FormData();
  formData.append('file', fileObj);
  formData.append('document_type', docType);

  const res = await api.post(`/applications/${appId}/documents`, formData);
  return res.data;
};

export const downloadApplicationPdf = async (appId) => {
  const res = await api.get(`/applications/${appId}/document`, { responseType: 'blob' });
  const contentDisposition = res.headers['content-disposition'] || '';
  const filenameMatch = contentDisposition.match(/filename="?([^";]+)"?/i);
  const filename = filenameMatch?.[1] || `${appId}_verification.pdf`;
  const objectUrl = URL.createObjectURL(res.data);
  const anchor = document.createElement('a');
  anchor.href = objectUrl;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(objectUrl);
};

export const triggerProcessing = async (appId) => {
  const res = await api.post(`/applications/${appId}/process`);
  return res.data;
};

export const getVerificationResults = async (appId) => {
  const res = await api.get(`/applications/${appId}/results`);
  return res.data;
};

export const getApplicationSummary = async (appId) => {
  const res = await api.get(`/applications/${appId}/summary`);
  return res.data;
};

export const sendAssistantMessage = async (message, appId) => {
  const res = await api.post('/assistant/chat', { message, application_id: appId });
  return res.data;
};

export const simplifyText = async (text, term) => {
  const res = await api.post('/assistant/simplify', { text, term });
  return res.data;
};

export const submitOfficerReview = async (appId, reviewData) => {
  const res = await api.post(`/applications/${appId}/review`, reviewData);
  return res.data;
};

export const getDemoScenarios = async () => {
  const res = await api.get('/demo/scenarios');
  return res.data;
};

export const runDemoScenario = async (scenarioKey) => {
  const res = await api.post(`/demo/scenarios/${scenarioKey}/run`);
  return res.data;
};

export const getNotifications = async () => {
  const res = await api.get('/notifications');
  return res.data;
};

export const markNotificationRead = async (id) => {
  const res = await api.post(`/notifications/${id}/read`);
  return res.data;
};

export default api;
