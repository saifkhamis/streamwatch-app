import React from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts';

interface Props {
  actionCounts: Record<string, number>;
}

const ACTION_COLORS: Record<string, string> = {
  click: '#60a5fa',
  page_view: '#34d399',
  purchase: '#a78bfa',
  signup: '#fbbf24',
  logout: '#f87171',
  search: '#fb923c',
};

const DEFAULT_COLOR = '#6b7280';

export default function ActionBreakdown({ actionCounts }: Props) {
  const data = Object.entries(actionCounts)
    .sort((a, b) => b[1] - a[1])
    .map(([action, count]) => ({ action, count }));

  return (
    <div className="chart-card">
      <h2 className="chart-title">Events by Action Type</h2>
      <ResponsiveContainer width="100%" height={260}>
        <BarChart data={data} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#374151" vertical={false} />
          <XAxis
            dataKey="action"
            tick={{ fill: '#9ca3af', fontSize: 12 }}
            tickLine={false}
          />
          <YAxis
            tick={{ fill: '#9ca3af', fontSize: 11 }}
            tickLine={false}
            axisLine={false}
            width={50}
          />
          <Tooltip
            contentStyle={{
              background: '#1f2937',
              border: '1px solid #374151',
              borderRadius: 8,
              color: '#f3f4f6',
            }}
            cursor={{ fill: 'rgba(255,255,255,0.05)' }}
          />
          <Bar dataKey="count" radius={[4, 4, 0, 0]} maxBarSize={60}>
            {data.map((entry) => (
              <Cell
                key={entry.action}
                fill={ACTION_COLORS[entry.action] ?? DEFAULT_COLOR}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
