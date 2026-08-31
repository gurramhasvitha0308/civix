export type RiskTier = 'high' | 'medium' | 'low';

export interface AnomalySignal {
  id: number;
  project_id: string;
  signal_type: 'cost' | 'delay' | 'duplicate' | 'utilization';
  score: number;
  evidence_json: Record<string, any>;
  computed_at: string;
}

export interface Project {
  id: string;
  mp_name: string;
  constituency: string;
  state: string;
  district: string;
  work_type: string;
  description: string;
  sanctioned_cost: number;
  sanction_date: string;
  expected_duration_days: number;
  implementing_agency: string;
  latitude?: number;
  longitude?: number;
  status: string;
  latest_risk_score?: number;
  latest_risk_tier?: RiskTier;
}

export interface ProjectDetail extends Project {
  signals: AnomalySignal[];
  peer_group_stats?: {
    sample_size: number;
    peer_group_level: string;
    low_confidence: boolean;
    min_cost: number;
    max_cost: number;
    avg_cost: number;
  };
}

export interface ReviewActionPayload {
  official_id: string;
  action: 'verified' | 'escalated' | 'dismissed';
  notes?: string;
}
