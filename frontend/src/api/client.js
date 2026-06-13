import axios from 'axios';

const api = axios.create({ baseURL: '/api' });

export const search = (query, apiKey) =>
  api.post('/search/', { query, api_key: apiKey });

export const listKedb = (category) =>
  api.get('/kedb/', { params: category ? { category } : {} });

export const listIncidents = (category) =>
  api.get('/incidents/', { params: category ? { category } : {} });

export const deleteKedb = (id) => api.delete(`/kedb/${id}`);
export const deleteIncident = (id) => api.delete(`/incidents/${id}`);

export const seedData = () => api.post('/import/seed');
