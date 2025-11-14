// src/types/portfolio.ts
export interface Position {
    symbol: string;
    shares: number;
    avgCost: number;
    marketPrice: number;
    marketValue: number;
    unrealizedPnL: number;
    unrealizedPnLPercent: number;
    avgDownShares?: number | string;
    avgDownCost?: string;
  }
  
  export interface AccountSummary {
    netLiquidation: number;
    totalCashValue: number;
    cashBalance: number;
    buyingPower: number;
    totalPnL: number;
    totalPnLPercent: number;
  }
  
  export interface PortfolioResponse {
    positions: Position[];
    summary: AccountSummary;
  }
  
  export interface ExportPortfolioRequest {
    positions: Position[];
    summary: AccountSummary;
  }