import React from 'react';
import { Totals, WindowStats } from '../types';

interface Props {
  latest: WindowStats | null;
  totals: Totals | null;
  connectionStatus: string;
}

function StatCard({
  label,
  value,
  danger,
}: {
  label: string;
  value: string;
  danger?: boolean;
}) {
  return (
    <div className="stat-card">
      <div className="stat-label">{label}</div>
      <div className={`stat-value${danger ? ' stat-danger' : ''}`}>{value}</div>
    </div>
  );
}

export default function StatsBar({ latest, totals, connectionStatus }: Props) {
  const totalEvents = totals?.total_events_all_time ?? 0;
  const rate = latest?.events_per_second ?? 0;
  const anomalyCount = totals?.total_anomalies ?? 0;

  const statusColor =
    connectionStatus === 'connected'
      ? '#22c55e'
      : connectionStatus === 'connecting'
      ? '#f59e0b'
      : '#ef4444';

  return (
    <div className="stats-bar">
      <div className="stats-bar-title">
        <span className="brand">StreamWatch</span>
        <span
          className="conn-dot"
          style={{ background: statusColor }}
          title={connectionStatus}
        />
        <span className="conn-label">{connectionStatus}</span>
      </div>
      <div className="stats-cards">
        <StatCard
          label="Total Events"
          value={totalEvents.toLocaleString()}
        />
        <StatCard
          label="Current Rate"
          value={`${rate.toFixed(0)} ev/sec`}
        />
        <StatCard
          label="Anomalies Detected"
          value={String(anomalyCount)}
          danger={anomalyCount > 0}
        />
      </div>
    </div>
  );
}
