import React from 'react';
import {
  CheckCircle2,
  AlertTriangle,
  Clock,
  ShieldAlert,
  Target,
  Scale,
  GitPullRequest,
  ExternalLink,
  ChevronRight,
} from 'lucide-react';
import { BenchmarkRun, PullRequest, Finding } from '../types';
import { StatCard } from '../components/Common/StatCard';
import { Badge } from '../components/Common/Badge';
import { ComparisonChart } from '../components/Charts/ComparisonChart';
import { MetricRadar } from '../components/Charts/MetricRadar';

interface DashboardProps {
  benchmarkRun?: BenchmarkRun;
  pullRequests: PullRequest[];
  selectedPRId: string;
  onSelectPR: (id: string) => void;
  onSelectFinding: (finding: Finding) => void;
  onNavigateTab: (tab: string) => void;
}

export const Dashboard: React.FC<DashboardProps> = ({
  benchmarkRun,
  pullRequests,
  selectedPRId,
  onSelectPR,
  onSelectFinding,
  onNavigateTab,
}) => {
  if (!benchmarkRun) {
    return (
      <div className="p-8 text-center glass-card rounded-2xl max-w-xl mx-auto my-12 border border-gray-800">
        <Scale className="w-12 h-12 text-indigo-400 mx-auto mb-4 animate-bounce" />
        <h3 className="text-lg font-bold text-white mb-2">No Benchmark Runs Executed Yet</h3>
        <p className="text-xs text-gray-400 mb-6">
          Execute a multi-reviewer benchmark evaluation across Security, Bug Detection, and Code Quality
          reviewers to view verified comparative metrics.
        </p>
        <button
          onClick={() => onNavigateTab('pr-analysis')}
          className="px-5 py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-mono text-xs font-semibold shadow-lg shadow-indigo-600/30"
        >
          Select PR & Run Benchmark
        </button>
      </div>
    );
  }

  const { overall_metrics, reviewer_metrics, findings } = benchmarkRun;
  const recentFindings = findings.slice(0, 8);

  return (
    <div className="space-y-6 pb-12">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-gray-800/80">
        <div>
          <div className="flex items-center space-x-2 mb-1">
            <span className="text-xs font-mono px-2 py-0.5 rounded bg-indigo-950/80 text-indigo-400 border border-indigo-800/60 font-semibold">
              ACTIVE BENCHMARK RUN
            </span>
            {benchmarkRun.is_demonstration ? (
              <span className="text-xs font-mono px-2 py-0.5 rounded bg-amber-950/80 text-amber-300 border border-amber-800/60 font-semibold">
                DEMONSTRATION BENCHMARK
              </span>
            ) : (
              <span className="text-xs font-mono px-2 py-0.5 rounded bg-emerald-950/80 text-emerald-300 border border-emerald-800/60 font-semibold">
                EXTERNAL GITHUB PR
              </span>
            )}
            <span className="text-xs font-mono text-gray-400">ID: {benchmarkRun.id}</span>
          </div>
          <h1 className="text-xl font-bold text-white tracking-tight flex items-center space-x-2">
            <span>{benchmarkRun.pr_title}</span>
            <a
              href={benchmarkRun.repo_url}
              target="_blank"
              rel="noreferrer"
              className="text-gray-500 hover:text-indigo-400 transition-colors"
            >
              <ExternalLink className="w-4 h-4 inline" />
            </a>
          </h1>
          <p className="text-xs text-gray-400 mt-1 font-mono">
            Evaluated against {pullRequests.length} candidate PRs with independent AST Ground Truth verification.
          </p>
        </div>

        {/* PR Quick Switcher */}
        <div className="flex items-center space-x-2">
          <span className="text-xs font-mono text-gray-400">Switch PR:</span>
          <select
            value={selectedPRId}
            onChange={(e) => onSelectPR(e.target.value)}
            className="bg-[#121622] border border-gray-700 rounded-lg px-3 py-1.5 text-xs font-mono text-gray-200 focus:outline-none focus:border-indigo-500"
          >
            {pullRequests.map((pr) => (
              <option key={pr.id} value={pr.id}>
                #{pr.pr_number} - {pr.title.slice(0, 35)}...
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Primary KPI Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Total Reviewers"
          value={overall_metrics.total_reviewers}
          subtitle="Security, Bug & Quality"
          icon={Scale}
          badge="3 Active"
          color="blue"
        />
        <StatCard
          title="True Confirmed"
          value={overall_metrics.total_confirmed}
          subtitle={`${Math.round((overall_metrics.total_confirmed / (overall_metrics.total_findings || 1)) * 100)}% of total findings`}
          icon={CheckCircle2}
          color="emerald"
        />
        <StatCard
          title="False Positives"
          value={overall_metrics.total_false_positives}
          subtitle="Disproven by static AST"
          icon={ShieldAlert}
          color="rose"
        />
        <StatCard
          title="Average Precision"
          value={`${Math.round(overall_metrics.average_precision * 100)}%`}
          subtitle={
            overall_metrics.average_recall !== undefined && overall_metrics.average_recall !== null
              ? `Avg Recall: ${Math.round(overall_metrics.average_recall * 100)}%`
              : 'Recall: N/A (Unannotated)'
          }
          icon={Target}
          color="purple"
        />
      </div>

      {/* Visual Analytics Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 glass-card rounded-xl p-5 border border-gray-800/80">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-semibold text-white font-mono uppercase tracking-wider">
                Reviewer Finding Verification Breakdown
              </h3>
              <p className="text-xs text-gray-400">
                Comparing Confirmed (True Positives), False Positives, Duplicates, and Unverified findings.
              </p>
            </div>
            <button
              onClick={() => onNavigateTab('comparison')}
              className="text-xs font-mono text-indigo-400 hover:text-indigo-300 flex items-center space-x-1"
            >
              <span>Full View</span>
              <ChevronRight className="w-3.5 h-3.5" />
            </button>
          </div>
          <ComparisonChart metrics={reviewer_metrics} />
        </div>

        <div className="glass-card rounded-xl p-5 border border-gray-800/80">
          <div className="mb-4">
            <h3 className="text-sm font-semibold text-white font-mono uppercase tracking-wider">
              Multidimensional Capability Radar
            </h3>
            <p className="text-xs text-gray-400">
              Precision, Recall, Speed, FP resistance, and defect density.
            </p>
          </div>
          <MetricRadar metrics={reviewer_metrics} />
        </div>
      </div>

      {/* Reviewer Comparison Summary Table */}
      <div className="glass-card rounded-xl border border-gray-800/80 overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-800/80 bg-[#121622] flex items-center justify-between">
          <div>
            <h3 className="text-sm font-bold text-white font-mono uppercase tracking-wider">
              Reviewer Benchmark Leaderboard
            </h3>
            <p className="text-xs text-gray-400">
              Measured directly on identical pull request changes.
            </p>
          </div>
          <span className="text-xs font-mono text-gray-500">
            Ground Truth Defects: {benchmarkRun.ground_truth_count}
          </span>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left font-mono text-xs">
            <thead className="bg-[#161b28] text-gray-400 uppercase text-[11px] border-b border-gray-800">
              <tr>
                <th className="px-6 py-3">Reviewer Model & Persona</th>
                <th className="px-4 py-3 text-center">Total Findings</th>
                <th className="px-4 py-3 text-center">Confirmed</th>
                <th className="px-4 py-3 text-center">False Positives</th>
                <th className="px-4 py-3 text-center">False Negatives</th>
                <th className="px-4 py-3 text-center">Duplicates</th>
                <th className="px-4 py-3 text-center">Precision</th>
                <th className="px-4 py-3 text-center">Recall</th>
                <th className="px-4 py-3 text-center">F1 Score</th>
                <th className="px-4 py-3 text-right">Latency</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-800/60 text-gray-300">
              {Object.values(reviewer_metrics).map((m) => {
                const precisionPct = Math.round(m.precision * 100);
                const recallPct =
                  m.recall !== undefined && m.recall !== null
                    ? `${Math.round(m.recall * 100)}%`
                    : 'N/A';
                const f1Pct =
                  m.f1_score !== undefined && m.f1_score !== null
                    ? `${Math.round(m.f1_score * 100)}%`
                    : 'N/A';
                const fnCount =
                  m.false_negative_count !== undefined && m.false_negative_count !== null
                    ? m.false_negative_count
                    : 'N/A';

                return (
                  <tr key={m.reviewer_id} className="hover:bg-gray-800/30 transition-colors">
                    <td className="px-6 py-3.5 font-medium text-white flex items-center space-x-2">
                      <span className="w-2 h-2 rounded-full bg-indigo-500" />
                      <span>{m.reviewer_name}</span>
                    </td>
                    <td className="px-4 py-3.5 text-center font-bold text-gray-200">
                      {m.total_findings}
                    </td>
                    <td className="px-4 py-3.5 text-center text-emerald-400 font-bold">
                      {m.confirmed_count}
                    </td>
                    <td className="px-4 py-3.5 text-center text-rose-400 font-bold">
                      {m.false_positive_count}
                    </td>
                    <td className="px-4 py-3.5 text-center text-amber-400 font-bold">
                      {fnCount}
                    </td>
                    <td className="px-4 py-3.5 text-center text-purple-400">
                      {m.duplicate_count}
                    </td>
                    <td className="px-4 py-3.5 text-center font-bold">
                      <span
                        className={
                          precisionPct >= 80
                            ? 'text-emerald-400'
                            : precisionPct >= 60
                            ? 'text-amber-400'
                            : 'text-rose-400'
                        }
                      >
                        {precisionPct}%
                      </span>
                    </td>
                    <td className="px-4 py-3.5 text-center text-gray-300">{recallPct}</td>
                    <td className="px-4 py-3.5 text-center text-gray-300">{f1Pct}</td>
                    <td className="px-4 py-3.5 text-right text-gray-400 font-mono">
                      {m.execution_time_seconds.toFixed(2)}s
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Verified Findings Preview List */}
      <div className="glass-card rounded-xl border border-gray-800/80 overflow-hidden">
        <div className="px-6 py-4 border-b border-gray-800/80 bg-[#121622] flex items-center justify-between">
          <div>
            <h3 className="text-sm font-bold text-white font-mono uppercase tracking-wider">
              Verified Reviewer Findings ({findings.length})
            </h3>
            <p className="text-xs text-gray-400">
              Click any finding to inspect code diff, evidence trace, and AST verification proofs.
            </p>
          </div>
          <button
            onClick={() => onNavigateTab('verification')}
            className="text-xs font-mono text-indigo-400 hover:text-indigo-300 flex items-center space-x-1"
          >
            <span>Audit All Findings</span>
            <ChevronRight className="w-3.5 h-3.5" />
          </button>
        </div>
        <div className="divide-y divide-gray-800/60">
          {recentFindings.map((finding) => (
            <div
              key={finding.id}
              onClick={() => onSelectFinding(finding)}
              className="px-6 py-3.5 hover:bg-gray-800/40 cursor-pointer transition-colors flex items-center justify-between gap-4"
            >
              <div className="flex items-start space-x-3 min-w-0">
                <Badge type="severity" value={finding.severity} />
                <div className="min-w-0">
                  <div className="text-xs font-semibold text-white truncate flex items-center space-x-2">
                    <span>{finding.title}</span>
                    <span className="text-[11px] font-mono text-gray-500 font-normal">
                      ({finding.file_path}:{finding.line_number})
                    </span>
                  </div>
                  <p className="text-[11px] text-gray-400 truncate max-w-2xl mt-0.5">
                    {finding.description}
                  </p>
                </div>
              </div>

              <div className="flex items-center space-x-3 shrink-0">
                <span className="text-[11px] font-mono text-gray-400 hidden sm:inline">
                  {finding.reviewer_name}
                </span>
                <Badge type="status" value={finding.verification_status} />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
