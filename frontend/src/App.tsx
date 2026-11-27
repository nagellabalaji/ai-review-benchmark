import React, { useState, useEffect } from 'react';
import { Sidebar } from './components/Layout/Sidebar';
import { Navbar } from './components/Layout/Navbar';
import { Dashboard } from './pages/Dashboard';
import { PRAnalysis } from './pages/PRAnalysis';
import { ReviewerComparison } from './pages/ReviewerComparison';
import { FindingVerification } from './pages/FindingVerification';
import { ProoflineReview } from './pages/ProoflineReview';
import { Reports } from './pages/Reports';
import { Settings } from './pages/Settings';
import { api } from './services/api';
import {
  PullRequest,
  BenchmarkRun,
  ReviewerConfig,
  Finding,
  ProoflineFeedbackItem,
  VerificationStatus,
} from './types';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>('dashboard');
  const [pullRequests, setPullRequests] = useState<PullRequest[]>([]);
  const [selectedPRId, setSelectedPRId] = useState<string>('');
  const [reviewers, setReviewers] = useState<ReviewerConfig[]>([]);
  const [benchmarkRuns, setBenchmarkRuns] = useState<BenchmarkRun[]>([]);
  const [activeRun, setActiveRun] = useState<BenchmarkRun | undefined>(undefined);
  const [prooflineFeedback, setProoflineFeedback] = useState<ProoflineFeedbackItem[]>([]);
  const [selectedFinding, setSelectedFinding] = useState<Finding | null>(null);

  const [loading, setLoading] = useState<boolean>(true);
  const [isRunningBenchmark, setIsRunningBenchmark] = useState<boolean>(false);
  const [isFetchingPR, setIsFetchingPR] = useState<boolean>(false);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  // Initial Data Fetch
  useEffect(() => {
    loadAllData();
  }, []);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    setTimeout(() => setToastMessage(null), 3000);
  };

  const loadAllData = async () => {
    try {
      const [prs, revs, runs, feedback] = await Promise.all([
        api.getPullRequests(),
        api.getReviewers(),
        api.getBenchmarkRuns(),
        api.getProoflineFeedback(),
      ]);

      setPullRequests(prs);
      setReviewers(revs);
      setBenchmarkRuns(runs);
      setProoflineFeedback(feedback);

      if (prs.length > 0 && !selectedPRId) {
        setSelectedPRId(prs[0].id);
      }

      if (runs.length > 0) {
        setActiveRun(runs[0]);
      }
    } catch (err) {
      console.error('Failed to load initial data:', err);
    } finally {
      setLoading(false);
    }
  };

  const currentPR = pullRequests.find((p) => p.id === selectedPRId) || pullRequests[0];

  const handleSelectPR = (id: string) => {
    setSelectedPRId(id);
    // Find matching run for this PR if one exists
    const matchingRun = benchmarkRuns.find((r) => r.pr_id === id);
    if (matchingRun) {
      setActiveRun(matchingRun);
    }
  };

  const handleRunBenchmark = async (prId: string, reviewerIds: string[]) => {
    setIsRunningBenchmark(true);
    try {
      const newRun = await api.runBenchmark({
        pr_id: prId,
        reviewer_ids: reviewerIds,
        force_simulation: false,
      });

      setBenchmarkRuns((prev) => [newRun, ...prev.filter((r) => r.id !== newRun.id)]);
      setActiveRun(newRun);
      showToast(`Benchmark completed for ${newRun.pr_title}!`);
      setActiveTab('dashboard');
    } catch (err: any) {
      alert(`Benchmark execution failed: ${err.message}`);
    } finally {
      setIsRunningBenchmark(false);
    }
  };

  const handleQuickBenchmark = () => {
    if (!currentPR) return;
    handleRunBenchmark(currentPR.id, ['security', 'bug-detection', 'code-quality']);
  };

  const handleFetchGitHubPR = async (url: string, prNumber?: number) => {
    setIsFetchingPR(true);
    try {
      const fetchedPR = await api.fetchGitHubPR({ repo_url: url, pr_number: prNumber });
      setPullRequests((prev) => [fetchedPR, ...prev.filter((p) => p.id !== fetchedPR.id)]);
      setSelectedPRId(fetchedPR.id);
      showToast(`Fetched PR #${fetchedPR.pr_number}: ${fetchedPR.title}`);
    } catch (err: any) {
      alert(`GitHub fetch failed: ${err.message}`);
    } finally {
      setIsFetchingPR(false);
    }
  };

  const handleUpdateFindingStatus = async (
    findingId: string,
    status: VerificationStatus,
    notes?: string,
    evidence?: string
  ) => {
    if (!activeRun) return;
    try {
      const updatedFinding = await api.updateFindingVerification(activeRun.id, findingId, {
        verification_status: status,
        manual_notes: notes,
        verification_evidence: evidence,
      });

      // Refetch run to get freshly calculated metrics
      const refreshedRun = await api.getBenchmarkRun(activeRun.id);
      setActiveRun(refreshedRun);
      setBenchmarkRuns((prev) => prev.map((r) => (r.id === refreshedRun.id ? refreshedRun : r)));
      showToast('Finding verification audit saved and metrics recomputed.');
    } catch (err: any) {
      alert(`Failed to update finding: ${err.message}`);
    }
  };

  const handleUpdateProoflineFeedback = async (
    id: string,
    updates: Partial<ProoflineFeedbackItem>
  ) => {
    try {
      const updated = await api.updateProoflineFeedback(id, updates);
      setProoflineFeedback((prev) => prev.map((item) => (item.id === id ? updated : item)));
      showToast('Proofline decision updated.');
    } catch (err: any) {
      alert(`Failed to update feedback: ${err.message}`);
    }
  };

  const handleSaveReviewer = async (config: ReviewerConfig) => {
    const updated = await api.saveReviewer(config);
    setReviewers((prev) => prev.map((r) => (r.id === updated.id ? updated : r)));
    showToast(`Updated configuration for ${updated.name}`);
  };

  return (
    <div className="flex h-screen overflow-hidden bg-[#090a0f] text-gray-200">
      {/* Sidebar Navigation */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        runCount={benchmarkRuns.length}
      />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col h-full overflow-hidden">
        <Navbar
          currentPR={currentPR}
          activeRun={activeRun}
          onQuickBenchmark={handleQuickBenchmark}
          isRunningBenchmark={isRunningBenchmark}
          onRefresh={loadAllData}
        />

        {/* Toast Notification */}
        {toastMessage && (
          <div className="fixed bottom-6 right-6 z-50 bg-indigo-600 text-white text-xs font-mono px-4 py-2.5 rounded-lg shadow-xl shadow-indigo-600/30 border border-indigo-400 animate-slide-up flex items-center space-x-2">
            <span>{toastMessage}</span>
          </div>
        )}

        {/* Scrollable View Container */}
        <main className="flex-1 overflow-y-auto p-8">
          {activeTab === 'dashboard' && (
            <Dashboard
              benchmarkRun={activeRun}
              pullRequests={pullRequests}
              selectedPRId={selectedPRId}
              onSelectPR={handleSelectPR}
              onSelectFinding={(f) => setSelectedFinding(f)}
              onNavigateTab={(tab) => setActiveTab(tab)}
            />
          )}

          {activeTab === 'pr-analysis' && (
            <PRAnalysis
              pullRequests={pullRequests}
              currentPR={currentPR}
              onSelectPR={handleSelectPR}
              onFetchGitHubPR={handleFetchGitHubPR}
              reviewers={reviewers}
              onRunBenchmark={handleRunBenchmark}
              isRunningBenchmark={isRunningBenchmark}
              isFetchingPR={isFetchingPR}
            />
          )}

          {activeTab === 'comparison' && (
            <ReviewerComparison
              benchmarkRun={activeRun}
              onSelectFinding={(f) => setSelectedFinding(f)}
            />
          )}

          {activeTab === 'verification' && (
            <FindingVerification
              benchmarkRun={activeRun}
              currentPR={currentPR}
              onUpdateFindingStatus={handleUpdateFindingStatus}
              onSelectFinding={(f) => setSelectedFinding(f)}
              selectedFinding={selectedFinding}
              onCloseFindingModal={() => setSelectedFinding(null)}
            />
          )}

          {activeTab === 'proofline-review' && (
            <ProoflineReview
              feedbackItems={prooflineFeedback}
              onUpdateFeedback={handleUpdateProoflineFeedback}
            />
          )}

          {activeTab === 'reports' && (
            <Reports
              benchmarkRuns={benchmarkRuns}
              activeRunId={activeRun?.id}
            />
          )}

          {activeTab === 'settings' && (
            <Settings
              reviewers={reviewers}
              onSaveReviewer={handleSaveReviewer}
            />
          )}
        </main>
      </div>
    </div>
  );
};

export default App;
