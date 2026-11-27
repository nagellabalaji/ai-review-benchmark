import React from 'react';
import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  ResponsiveContainer,
  Legend,
  Tooltip,
} from 'recharts';
import { ReviewerMetrics } from '../../types';

interface MetricRadarProps {
  metrics: Record<string, ReviewerMetrics>;
}

export const MetricRadar: React.FC<MetricRadarProps> = ({ metrics }) => {
  const reviewerList = Object.values(metrics);
  if (reviewerList.length === 0) return null;

  // Radar categories
  const categories = [
    { key: 'precision', label: 'Precision' },
    { key: 'recall', label: 'Recall' },
    { key: 'speed', label: 'Speed Score' },
    { key: 'low_fp', label: 'Low FP Rate' },
    { key: 'specificity', label: 'Defect Density' },
  ];

  const radarData = categories.map((cat) => {
    const item: Record<string, any> = { subject: cat.label };
    reviewerList.forEach((rev) => {
      let val = 50;
      if (cat.key === 'precision') {
        val = Math.round(rev.precision * 100);
      } else if (cat.key === 'recall') {
        val = rev.recall !== undefined && rev.recall !== null ? Math.round(rev.recall * 100) : 70;
      } else if (cat.key === 'speed') {
        // lower seconds = higher score
        const time = rev.execution_time_seconds || 1.0;
        val = Math.min(100, Math.max(20, Math.round(100 - time * 20)));
      } else if (cat.key === 'low_fp') {
        const total = rev.total_findings || 1;
        const fpRate = rev.false_positive_count / total;
        val = Math.round((1 - fpRate) * 100);
      } else if (cat.key === 'specificity') {
        val = Math.min(100, rev.confirmed_count * 25);
      }
      item[rev.reviewer_name.replace(' Reviewer', '')] = val;
    });
    return item;
  });

  const colors = ['#ef4444', '#f59e0b', '#3b82f6', '#10b981'];

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <RadarChart cx="50%" cy="50%" outerRadius="75%" data={radarData}>
          <PolarGrid stroke="#262d3d" />
          <PolarAngleAxis dataKey="subject" tick={{ fill: '#9ca3af', fontSize: 11 }} />
          <PolarRadiusAxis angle={30} domain={[0, 100]} stroke="#374151" tick={{ fill: '#6b7280', fontSize: 10 }} />
          <Tooltip
            contentStyle={{
              backgroundColor: '#111827',
              borderColor: '#374151',
              borderRadius: '8px',
              fontSize: '11px',
              color: '#f3f4f6',
            }}
          />
          <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '5px' }} />
          {reviewerList.map((rev, idx) => {
            const shortName = rev.reviewer_name.replace(' Reviewer', '');
            const color = colors[idx % colors.length];
            return (
              <Radar
                key={rev.reviewer_id}
                name={shortName}
                dataKey={shortName}
                stroke={color}
                fill={color}
                fillOpacity={0.25}
              />
            );
          })}
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
};
