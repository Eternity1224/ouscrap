import { apiFetch } from './api';

export function login(email, password) {
  const body = new URLSearchParams({ username: email, password });
  return apiFetch('/auth/token', { method: 'POST', body, auth: false });
}

export function register(email, password) {
  return apiFetch('/auth/register', { method: 'POST', body: { email, password }, auth: false });
}

export function me() {
  return apiFetch('/auth/me');
}

export function changePassword(currentPassword, newPassword) {
  return apiFetch('/auth/change-password', {
    method: 'POST',
    body: { current_password: currentPassword, new_password: newPassword },
  });
}

export function forgotPassword(email) {
  return apiFetch('/auth/forgot-password', { method: 'POST', body: { email }, auth: false });
}

export function resetPassword(token, newPassword) {
  return apiFetch('/auth/reset-password', {
    method: 'POST',
    body: { token, new_password: newPassword },
    auth: false,
  });
}
