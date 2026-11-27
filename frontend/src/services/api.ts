import {
  PullRequest,
  ReviewerConfig,
  BenchmarkRun,
  Finding,
  ProoflineFeedbackItem,
  VerificationStatus,
} from '../types';

const API_BASE = '/api';

export const api = {
  // Health
  async getHealth() {
    const res = await fetch(`${API_BASE}/health`);
    return res.json();
  },

  // Pull Requests
  async getPullRequests(): Promise<PullRequest[]> {
    const res = await fetch(`${API_BASE}/prs`);
    if (!res.ok) throw new Error('Failed to fetch pull requests');
    return res.json();
  },

  async getPullRequest(id: string): Promise<PullRequest> {
    const res = await fetch(`${API_BASE}/prs/${id}`);
    if (!res.ok) throw new Error(`Failed to fetch PR ${id}`);
    return res.json();
  },

  async fetchGitHubPR(payload: { repo_url: string; pr_number?: number; pr_url?: string }): Promise<PullRequest> {
    const res = await fetch(`${API_BASE}/prs/fetch`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Failed to fetch PR from GitHub' }));
      throw new Error(err.detail || 'GitHub fetch error');
    }
    return res.json();
  },

  // Reviewers
  async getReviewers(): Promise<ReviewerConfig[]> {
    const res = await fetch(`${API_BASE}/reviewers`);
    if (!res.ok) throw new Error('Failed to fetch reviewer configs');
    return res.json();
  },

  async saveReviewer(config: ReviewerConfig): Promise<ReviewerConfig> {
    const res = await fetch(`${API_BASE}/reviewers`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    });
    if (!res.ok) throw new Error('Failed to save reviewer config');
    return res.json();
  },

  // Benchmarks
  async getBenchmarkRuns(): Promise<BenchmarkRun[]> {
    const res = await fetch(`${API_BASE}/benchmarks`);
    if (!res.ok) throw new Error('Failed to fetch benchmark runs');
    return res.json();
  },

  async getBenchmarkRun(id: string): Promise<BenchmarkRun> {
    const res = await fetch(`${API_BASE}/benchmarks/${id}`);
    if (!res.ok) throw new Error(`Failed to fetch run ${id}`);
    return res.json();
  },

  async runBenchmark(payload: {
    pr_id?: string;
    repo_url?: string;
    pr_number?: number;
    pr_url?: string;
    reviewer_ids: string[];
    force_simulation?: boolean;
  }): Promise<BenchmarkRun> {
    const res = await fetch(`${API_BASE}/benchmarks/run`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Benchmark execution failed' }));
      throw new Error(err.detail || 'Benchmark execution error');
    }
    return res.json();
  },

  async updateFindingVerification(
    runId: string,
    findingId: string,
    payload: {
      verification_status: VerificationStatus;
      manual_notes?: string;
      verification_evidence?: string;
    }
  ): Promise<Finding> {
    const res = await fetch(`${API_BASE}/benchmarks/${runId}/findings/${findingId}/verify`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error('Failed to update finding verification');
    return res.json();
  },

  // Proofline Feedback
  async getProoflineFeedback(): Promise<ProoflineFeedbackItem[]> {
    const res = await fetch(`${API_BASE}/proofline/feedback`);
    if (!res.ok) throw new Error('Failed to fetch Proofline feedback items');
    return res.json();
  },

  async updateProoflineFeedback(
    id: string,
    updates: Partial<ProoflineFeedbackItem>
  ): Promise<ProoflineFeedbackItem> {
    const res = await fetch(`${API_BASE}/proofline/feedback/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(updates),
    });
    if (!res.ok) throw new Error('Failed to update Proofline feedback');
    return res.json();
  },

  // Reports
  async getReportMarkdown(runId: string): Promise<{ run_id: string; markdown: string }> {
    const res = await fetch(`${API_BASE}/reports/${runId}/markdown`);
    if (!res.ok) throw new Error('Failed to load markdown report');
    return res.json();
  },

  async getLatestReport(): Promise<{ run_id?: string; markdown: string; has_runs: boolean }> {
    const res = await fetch(`${API_BASE}/reports/latest`);
    if (!res.ok) throw new Error('Failed to load latest report');
    return res.json();
  },
};
