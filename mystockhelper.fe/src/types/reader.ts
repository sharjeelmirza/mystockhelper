// src/types/index.ts
export interface BarData {
  timestamp: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface HourlyStats {
  time: string;
  avgClose: number | null;
  avgVolume: number;
  highCount: number;
  lowCount: number;
  isExtended: boolean;
  isMaxAvg?: boolean;
  isMinAvg?: boolean;
}

export interface StockDataRequest {
  symbol: string;
  source: 'Alpha Vantage' | 'Yahoo Finance' | 'IBKR';
  interval: string;
  lookback: number;
  timezone: string;
  apiKey?: string;
  ibHost?: string;
  ibPort?: number;
  ibClient?: number;
}

export interface StockDataResponse {
  rawData: BarData[];
  hourlyAnalysis: HourlyStats[];
  summary: {
    symbol: string;
    start: string;
    end: string;
    days: number;
    totalBars: number;
    highest: number;
    highDate: string;
    lowest: number;
    lowDate: string;
    range: number;
    totalVolume: number;
  };
}

/* ADD THIS */
export interface TreeNode {
  id: string;
  label: string;
  children?: TreeNode[];
  isDayHeader?: boolean;
  isHigh?: boolean;
  isLow?: boolean;
}