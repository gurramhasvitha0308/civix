import { Project, ProjectDetail, ReviewActionPayload } from '../types';

const API_BASE = '/api/v1';

export async function fetchProjects(filters?: { state?: string; work_type?: string; risk_tier?: string }): Promise<Project[]> {
  const params = new URLSearchParams();
  if (filters?.state) params.append('state', filters.state);
  if (filters?.work_type) params.append('work_type', filters.work_type);
  if (filters?.risk_tier) params.append('risk_tier', filters.risk_tier);

  const res = await fetch(`${API_BASE}/projects?${params.toString()}`);
  if (!res.ok) {
    throw new Error(`Failed to fetch projects: ${res.statusText}`);
  }
  return res.json();
}

export async function fetchProjectDetail(projectId: string): Promise<ProjectDetail> {
  const res = await fetch(`${API_BASE}/projects/${projectId}`);
  if (!res.ok) {
    throw new Error(`Failed to fetch project detail: ${res.statusText}`);
  }
  return res.json();
}

export async function submitReviewAction(projectId: string, payload: ReviewActionPayload): Promise<any> {
  const res = await fetch(`${API_BASE}/projects/${projectId}/review`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': 'Bearer demo-official-token'
    },
    body: JSON.stringify(payload)
  });
  if (!res.ok) {
    throw new Error(`Failed to submit review action: ${res.statusText}`);
  }
  return res.json();
}

export async function runScoringPipeline(): Promise<any> {
  const res = await fetch(`${API_BASE}/risk_scores/pipeline/run`, {
    method: 'POST'
  });
  if (!res.ok) {
    throw new Error(`Failed to run pipeline: ${res.statusText}`);
  }
  return res.json();
}
