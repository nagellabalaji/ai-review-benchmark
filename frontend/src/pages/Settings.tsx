import React, { useState, useEffect } from 'react';
import { Settings as SettingsIcon, Cpu, Key, Shield, Save, CheckCircle, RefreshCw } from 'lucide-react';
import { ReviewerConfig } from '../types';
import { api } from '../services/api';

interface SettingsProps {
  reviewers: ReviewerConfig[];
  onSaveReviewer: (config: ReviewerConfig) => Promise<void>;
}

export const Settings: React.FC<SettingsProps> = ({ reviewers, onSaveReviewer }) => {
  const [healthData, setHealthData] = useState<any>(null);
  const [editingConfig, setEditingConfig] = useState<ReviewerConfig | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const [savedSuccess, setSavedSuccess] = useState(false);

  useEffect(() => {
    api.getHealth().then(setHealthData).catch(console.error);
    if (reviewers.length > 0 && !editingConfig) {
      setEditingConfig({ ...reviewers[0] });
    }
  }, [reviewers]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingConfig) return;
    setIsSaving(true);
    try {
      await onSaveReviewer(editingConfig);
      setSavedSuccess(true);
      setTimeout(() => setSavedSuccess(false), 2500);
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="space-y-6 pb-12 font-sans">
      {/* Header */}
      <div>
        <h1 className="text-xl font-bold text-white tracking-tight font-mono uppercase">
          Settings & AI Model Configurations
        </h1>
        <p className="text-xs text-gray-400 mt-1">
          Configure API credentials, inspect connection statuses, and fine-tune reviewer system prompts.
        </p>
      </div>

      {/* Integration Status Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="glass-card rounded-xl p-5 border border-gray-800 space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-xs font-mono uppercase text-gray-400">FastAPI Backend</span>
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
          </div>
          <div className="text-sm font-bold font-mono text-white">Status: HEALTHY</div>
          <p className="text-[11px] font-mono text-gray-400">
            Version: {healthData?.version || '1.0.0'}
          </p>
        </div>

        <div className="glass-card rounded-xl p-5 border border-gray-800 space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-xs font-mono uppercase text-gray-400">GitHub API Token</span>
            <span
              className={`w-2.5 h-2.5 rounded-full ${
                healthData?.github_configured ? 'bg-emerald-400' : 'bg-amber-400'
              }`}
            />
          </div>
          <div className="text-sm font-bold font-mono text-white">
            {healthData?.github_configured ? 'TOKEN CONFIGURED' : 'UNAUTHENTICATED (60 req/hr)'}
          </div>
          <p className="text-[11px] font-mono text-gray-400">
            Set GITHUB_TOKEN in .env for 5000 req/hr.
          </p>
        </div>

        <div className="glass-card rounded-xl p-5 border border-gray-800 space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-xs font-mono uppercase text-gray-400">OpenAI API Key</span>
            <span
              className={`w-2.5 h-2.5 rounded-full ${
                healthData?.openai_configured ? 'bg-emerald-400' : 'bg-blue-400'
              }`}
            />
          </div>
          <div className="text-sm font-bold font-mono text-white">
            {healthData?.openai_configured ? 'LIVE API READY' : 'SIMULATION MODE (Active)'}
          </div>
          <p className="text-[11px] font-mono text-gray-400">
            Deterministic evaluation engine active.
          </p>
        </div>
      </div>

      {/* Reviewer Configuration Editor */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Selector Sidebar */}
        <div className="space-y-2">
          <h3 className="text-xs font-mono uppercase text-gray-400 font-semibold mb-2">
            Configured AI Reviewers
          </h3>
          {reviewers.map((rev) => {
            const isSelected = editingConfig?.id === rev.id;
            return (
              <button
                key={rev.id}
                onClick={() => setEditingConfig({ ...rev })}
                className={`w-full text-left p-3.5 rounded-xl border transition-all ${
                  isSelected
                    ? 'bg-indigo-950/50 border-indigo-500 text-white'
                    : 'glass-card border-gray-800 text-gray-400 hover:text-white'
                }`}
              >
                <div className="text-xs font-mono font-bold">{rev.name}</div>
                <div className="text-[11px] font-mono text-gray-500 mt-0.5">
                  Model: {rev.model_name} • Temp: {rev.temperature}
                </div>
              </button>
            );
          })}
        </div>

        {/* Configuration Form */}
        {editingConfig && (
          <div className="lg:col-span-2 glass-card rounded-xl p-6 border border-gray-800">
            <form onSubmit={handleSave} className="space-y-4 font-mono text-xs">
              <div className="flex items-center justify-between pb-3 border-b border-gray-800">
                <h3 className="text-xs font-bold text-white uppercase tracking-wider">
                  Reviewer Persona: {editingConfig.name}
                </h3>
                {savedSuccess && (
                  <span className="text-emerald-400 flex items-center space-x-1 text-xs font-bold">
                    <CheckCircle className="w-3.5 h-3.5" />
                    <span>Saved!</span>
                  </span>
                )}
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-gray-400 uppercase text-[10px] mb-1">
                    Display Name
                  </label>
                  <input
                    type="text"
                    value={editingConfig.name}
                    onChange={(e) => setEditingConfig({ ...editingConfig, name: e.target.value })}
                    className="w-full bg-[#121622] border border-gray-700 rounded-lg p-2.5 text-white focus:outline-none focus:border-indigo-500"
                  />
                </div>

                <div>
                  <label className="block text-gray-400 uppercase text-[10px] mb-1">
                    LLM Target Model
                  </label>
                  <input
                    type="text"
                    value={editingConfig.model_name}
                    onChange={(e) =>
                      setEditingConfig({ ...editingConfig, model_name: e.target.value })
                    }
                    className="w-full bg-[#121622] border border-gray-700 rounded-lg p-2.5 text-white focus:outline-none focus:border-indigo-500"
                  />
                </div>
              </div>

              <div>
                <label className="block text-gray-400 uppercase text-[10px] mb-1">
                  Role Description
                </label>
                <input
                  type="text"
                  value={editingConfig.role_description}
                  onChange={(e) =>
                    setEditingConfig({ ...editingConfig, role_description: e.target.value })
                  }
                  className="w-full bg-[#121622] border border-gray-700 rounded-lg p-2.5 text-white focus:outline-none focus:border-indigo-500"
                />
              </div>

              <div>
                <label className="block text-gray-400 uppercase text-[10px] mb-1">
                  Temperature ({editingConfig.temperature})
                </label>
                <input
                  type="range"
                  min="0.0"
                  max="1.0"
                  step="0.05"
                  value={editingConfig.temperature}
                  onChange={(e) =>
                    setEditingConfig({
                      ...editingConfig,
                      temperature: parseFloat(e.target.value),
                    })
                  }
                  className="w-full accent-indigo-500"
                />
              </div>

              <div>
                <label className="block text-gray-400 uppercase text-[10px] mb-1">
                  System Persona Prompt
                </label>
                <textarea
                  rows={5}
                  value={editingConfig.system_prompt}
                  onChange={(e) =>
                    setEditingConfig({ ...editingConfig, system_prompt: e.target.value })
                  }
                  className="w-full bg-[#121622] border border-gray-700 rounded-lg p-2.5 text-white focus:outline-none focus:border-indigo-500 font-mono text-[11px] leading-relaxed"
                />
              </div>

              <div className="flex justify-end pt-3 border-t border-gray-800">
                <button
                  type="submit"
                  disabled={isSaving}
                  className="px-5 py-2.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white font-bold flex items-center space-x-2"
                >
                  <Save className="w-3.5 h-3.5" />
                  <span>{isSaving ? 'Saving...' : 'Save Configuration'}</span>
                </button>
              </div>
            </form>
          </div>
        )}
      </div>
    </div>
  );
};
