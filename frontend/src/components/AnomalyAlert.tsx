import React, { useEffect, useRef, useState } from 'react';
import { WindowStats } from '../types';

interface Props {
  window: WindowStats | null;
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

export default function AnomalyAlert({ window: win }: Props) {
  const [visible, setVisible] = useState(false);
  const [snapshot, setSnapshot] = useState<WindowStats | null>(null);
  const hideTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    if (win?.is_anomaly) {
      setVisible(true);
      setSnapshot(win);
      if (hideTimer.current) clearTimeout(hideTimer.current);
      hideTimer.current = setTimeout(() => setVisible(false), 10_000);
    }
    return () => {
      if (hideTimer.current) clearTimeout(hideTimer.current);
    };
  }, [win]);

  if (!visible || !snapshot) return null;

  const zscore = snapshot.anomaly_zscore?.toFixed(2) ?? '—';
  const action = snapshot.anomaly_action ?? 'overall rate';
  const start = formatTime(snapshot.start);
  const end = formatTime(snapshot.end);

  return (
    <div className="anomaly-alert">
      <span className="anomaly-icon">⚠</span>
      <span>
        <strong>Anomaly Detected</strong> — Z-Score: {zscore} | Spiking action:{' '}
        <strong>{action}</strong> | Window: {start} – {end}
      </span>
    </div>
  );
}
