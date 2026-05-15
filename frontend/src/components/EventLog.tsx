import React from 'react';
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

function topAction(counts: Record<string, number>): string {
  const entries = Object.entries(counts);
  if (!entries.length) return '—';
  return entries.sort((a, b) => b[1] - a[1])[0][0];
}

export default function EventLog({ history }: Props) {
  const rows = history.slice(0, 20);

  return (
    <div className="log-card">
      <h2 className="chart-title">Event Log (last 20 windows)</h2>
      <div className="log-scroll">
        <table className="log-table">
          <thead>
            <tr>
              <th>Time</th>
              <th>Events</th>
              <th>Rate</th>
              <th>Top Action</th>
              <th>Anomaly</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((w, i) => (
              <tr key={i} className={w.is_anomaly ? 'row-anomaly' : ''}>
                <td>{formatTime(w.start)}</td>
                <td>{w.total_events.toLocaleString()}</td>
                <td>{w.events_per_second.toFixed(1)}/s</td>
                <td>{topAction(w.action_counts)}</td>
                <td>{w.is_anomaly ? '✓' : '—'}</td>
              </tr>
            ))}
            {rows.length === 0 && (
              <tr>
                <td colSpan={5} className="log-empty">
                  Waiting for data…
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
