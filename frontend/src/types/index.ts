export interface WindowStats {
  start: string;
  end: string;
  total_events: number;
  events_per_second: number;
  action_counts: Record<string, number>;
  is_anomaly: boolean;
  anomaly_zscore: number;
  anomaly_action: string | null;
}

export interface Totals {
  total_events_all_time: number;
  total_anomalies: number;
  uptime_seconds: number;
}

export interface StatsUpdate {
  type: 'stats_update';
  timestamp: string;
  window: WindowStats;
  totals: Totals;
}

export interface HistoryMessage {
  type: 'history';
  windows: WindowStats[];
}

export type WsMessage = StatsUpdate | HistoryMessage;

export type ConnectionStatus = 'connecting' | 'connected' | 'disconnected';
