import React from 'react';
import { GitBranch, Play, Terminal, Sparkles, RefreshCw } from 'lucide-react';
import { BenchmarkRun, PullRequest } from '../../types';

interface NavbarProps {
  currentPR?: PullRequest;
  activeRun?: BenchmarkRun;
  onQuickBenchmark: () => void;
  isRunningBenchmark: boolean;
  onRefresh: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  currentPR,
  activeRun,
  onQuickBenchmark,
  isRunningBenchmark,
  onRefresh,
}) => {
  return (
    <header className="h-16 bg-[#0e121b] border-b border-gray-800/80 px-6 flex items-center justify-between">
      <div className="flex items-center space-x-4">
        {currentPR ? (
          <div className="flex items-center space-x-2 text-xs font-mono">
            <span className="text-gray-400">Target PR:</span>
            <span className="px-2 py-0.5 rounded bg-gray-800 text-indigo-300 font-semibold border border-gray-700">
              {currentPR.repo_owner}/{currentPR.repo_name}#{currentPR.pr_number}
            </span>
            <span className="text-gray-500 hidden md:inline truncate max-w-sm">
              — {currentPR.title}
            </span>
          </div>
        ) : (
          <div className="text-xs font-mono text-gray-400 flex items-center space-x-2">
            <GitBranch className="w-4 h-4 text-indigo-400" />
            <span>Select a pull request to benchmark</span>
          </div>
        )}
      </div>

      <div className="flex items-center space-x-3">
        <button
          onClick={onRefresh}
          title="Refresh Data"
          className="p-2 rounded-lg text-gray-400 hover:text-white hover:bg-gray-800 transition-colors border border-gray-800"
        >
          <RefreshCw className="w-4 h-4" />
        </button>

        <button
          onClick={onQuickBenchmark}
          disabled={isRunningBenchmark}
          className="flex items-center space-x-2 px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-medium font-mono shadow-lg shadow-indigo-600/25 transition-all"
        >
          {isRunningBenchmark ? (
            <>
              <RefreshCw className="w-3.5 h-3.5 animate-spin" />
              <span>Benchmarking Reviewers...</span>
            </>
          ) : (
            <>
              <Play className="w-3.5 h-3.5 fill-current" />
              <span>Run Multi-Reviewer Eval</span>
            </>
          )}
        </button>
      </div>
    </header>
  );
};
