import React from 'react';
import { FindingSeverity, VerificationStatus, FindingCategory } from '../../types';

interface BadgeProps {
  type: 'severity' | 'status' | 'category' | 'generic';
  value: string;
  className?: string;
}

export const Badge: React.FC<BadgeProps> = ({ type, value, className = '' }) => {
  let colorStyles = 'bg-gray-800 text-gray-300 border-gray-700';

  if (type === 'severity') {
    switch (value.toLowerCase() as FindingSeverity) {
      case 'critical':
        colorStyles = 'bg-red-950/70 text-red-400 border-red-800/60';
        break;
      case 'high':
        colorStyles = 'bg-orange-950/70 text-orange-400 border-orange-800/60';
        break;
      case 'medium':
        colorStyles = 'bg-amber-950/70 text-amber-400 border-amber-800/60';
        break;
      case 'low':
        colorStyles = 'bg-blue-950/70 text-blue-400 border-blue-800/60';
        break;
      case 'info':
        colorStyles = 'bg-gray-900 text-gray-400 border-gray-700';
        break;
    }
  } else if (type === 'status') {
    switch (value.toLowerCase() as VerificationStatus) {
      case 'confirmed':
        colorStyles = 'bg-emerald-950/70 text-emerald-400 border-emerald-800/60';
        break;
      case 'false_positive':
        colorStyles = 'bg-rose-950/70 text-rose-400 border-rose-800/60';
        break;
      case 'duplicate':
        colorStyles = 'bg-purple-950/70 text-purple-400 border-purple-800/60';
        break;
      case 'unverified':
        colorStyles = 'bg-yellow-950/70 text-yellow-400 border-yellow-800/60';
        break;
    }
  } else if (type === 'category') {
    switch (value.toLowerCase() as FindingCategory) {
      case 'security':
        colorStyles = 'bg-red-900/30 text-red-300 border-red-700/40';
        break;
      case 'bug':
        colorStyles = 'bg-amber-900/30 text-amber-300 border-amber-700/40';
        break;
      case 'quality':
        colorStyles = 'bg-blue-900/30 text-blue-300 border-blue-700/40';
        break;
      case 'performance':
        colorStyles = 'bg-cyan-900/30 text-cyan-300 border-cyan-700/40';
        break;
      case 'style':
        colorStyles = 'bg-slate-900/50 text-slate-300 border-slate-700/40';
        break;
    }
  }

  const label = value.replace(/_/g, ' ').toUpperCase();

  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-mono font-medium border ${colorStyles} ${className}`}
    >
      {label}
    </span>
  );
};
