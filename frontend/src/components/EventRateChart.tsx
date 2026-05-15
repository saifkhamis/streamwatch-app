import React from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Dot,
} from 'recharts';
import { WindowStats } from '../types';

interface Props {
  history: WindowStats[];
}

function formatTime(iso: string): string {
  try {
    return new Date(iso).toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false,
    });
  } catch {
    return iso;
  }
}

interface DotProps {
  cx?: number;
  cy?: number;
  payload?: WindowStats;
}

function AnomalyDot(props: DotProps) {
  const { cx = 0, cy = 0, payload } = props;
  if (payload?.is_anomaly) {
    return <circle cx={cx} cy={cy} r={5} fill="#ef4444" stroke="none" />;
  }
  return <circle cx={cx} cy={cy} r={3} fill="#60a5fa" stroke="none" />;
}

export default function EventRateChart({ history }: Props) {
  // History is newest-first; reverse for chronological display
  const data = [...history].reverse().map((w) => ({
    time: formatTime(w.start),
    rate: w.events_per_second,
    is_anomaly: w.is_anomaly,
    start: w.start,
  }));

  return (
    <div className="chart-card">
      <h2 className="chart-title">Events Per Second (live)</h2>
      <ResponsiveContainer width="100%" height={260}>
        <LineChart data={data} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
          <XAxis
            dataKey="time"
            tick={{ fill: '#9ca3af', fontSize: 11 }}
            tickLine={false}
            interval="preserveStartEnd"
          />
          <YAxis
            tick={{ fill: '#9ca3af', fontSize: 11 }}
            tickLine={false}
            axisLine={false}
            width={55}
            tickFormatter={(v) => `${v}`}
          />
          <Tooltip
            contentStyle={{
              background: '#1f2937',
              border: '1px solid #374151',
              borderRadius: 8,
              color: '#f3f4f6',
            }}
            formatter={(value: number) => [`${value.toFixed(1)} ev/sec`, 'Rate']}
          />
          <Line
            type="monotone"
            dataKey="rate"
            stroke="#60a5fa"
            strokeWidth={2}
            dot={(props) => <AnomalyDot {...props} />}
            activeDot={{ r: 6, fill: '#60a5fa' }}
            isAnimationActive={true}
            animationDuration={400}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
