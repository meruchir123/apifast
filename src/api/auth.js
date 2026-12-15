
import { apiClient } from './client';

export function signup(data) {
  return apiClient.post('/api/auth/signup', data);
}

export function login(data) {
  return apiClient.post('/api/auth/login', data);
}

export function getCurrentUser() {
  return apiClient.get('/api/auth/me');
}
export async function updateProfile(data) {
  return apiClient.patch('/api/auth/me', data);
}