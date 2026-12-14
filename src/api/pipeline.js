
import { apiClient } from './client';

// Handle both direct API responses and wrapped responses.
function unwrapResponse(response) {
    return response?.value ?? response;
}

// Fetch pipeline stage statuses
export async function getPipelineStatus() {
    const response = await apiClient.get('/api/pipeline/status');
    return unwrapResponse(response);
}

// Fetch pipeline execution history
export async function getPipelineRuns() {
    const response = await apiClient.get('/api/pipeline/runs');
    return unwrapResponse(response);
}

// Fetch pipeline statistics
export async function getPipelineStats() {
    const response = await apiClient.get('/api/pipeline/stats');
    return unwrapResponse(response);
}
