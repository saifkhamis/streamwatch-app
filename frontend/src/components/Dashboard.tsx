import React, { useEffect, useState } from 'react';
import { HistoryMessage, StatsUpdate, Totals, WindowStats, WsMessage } from '../types';
import { useWebSocket } from '../hooks/useWebSocket';
import StatsBar from './StatsBar';
import EventRateChart from './EventRateChart';
import ActionBreakdown from './ActionBreakdown';
import AnomalyAlert from './AnomalyAlert';
import EventLog from './EventLog';

const WS_URL = import.meta.env.VITE_WS_URL ?? 'ws://localhost:8000/ws';
const MAX_HISTORY = 60;

export default function Dashboard() {
  const { lastMessage, connectionStatus } = useWebSocket(WS_URL);
  const [history, setHistory] = useState<WindowStats[]>([]);
  const [latest, setLatest] = useState<WindowStats | null>(null);
  const [totals, setTotals] = useState<Totals | null>(null);

  useEffect(() => {
    if (!lastMessage) return;

    if (lastMessage.type === 'history') {
      const msg = lastMessage as HistoryMessage;
      setHistory(msg.windows.slice(0, MAX_HISTORY));
    } else if (lastMessage.type === 'stats_update') {
      const msg = lastMessage as StatsUpdate;
      setLatest(msg.window);
      setTotals(msg.totals);
      setHistory((prev) => {
        const next = [msg.window, ...prev];
        return next.slice(0, MAX_HISTORY);
      });
    }
  }, [lastMessage]);

  const currentActionCounts = latest?.action_counts ?? {};

  return (
    <div className="dashboard">
      <StatsBar
        latest={latest}
        totals={totals}
        connectionStatus={connectionStatus}
      />

      <div className="charts-grid">
        <EventRateChart history={history} />
        <ActionBreakdown actionCounts={currentActionCounts} />
      </div>

      <AnomalyAlert window={latest} />

      <EventLog history={history} />
    </div>
  );
}
