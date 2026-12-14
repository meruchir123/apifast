
import { apiClient } from './client';

export function getWatchlist() {
  return apiClient.get('/api/watchlist');
}

export function addToWatchlist(animeId) {
  return apiClient.post(`/api/watchlist/${animeId}`, {});
}

export function updateWatchlistStatus(animeId, status) {
  return apiClient.patch(`/api/watchlist/${animeId}`, { status });
}

export function removeFromWatchlist(animeId) {
  return apiClient.delete(`/api/watchlist/${animeId}`);
}
