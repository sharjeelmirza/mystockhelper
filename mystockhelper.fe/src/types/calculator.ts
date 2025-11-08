export interface ProfitLossRequest {
    positionType: 'Long' | 'Short';
    entryPrice: number;
    exitPrice: number;
    shares: number;
    currency: string;
  }

  
export interface ProfitLossResponse {
  profitLoss: number;
  profitLossPercent: number;
  type: string;
  currency: string;
}

export interface PositionSizeRequest {
  accountSize: number;
  riskPercent: number;
  entryPrice: number;
  stopLossPrice: number;
  currency: string;
}

export interface PositionSizeResponse {
  positionSize: number;
  positionValue: number;
  riskAmount: number;
  riskPerShare: number;
  currency: string;
}

export interface StopLossTakeProfitRequest {
  positionType: 'Long' | 'Short';
  entryPrice: number;
  shares: number;
  riskAmount: number;
  riskRewardRatio: number;
  currency: string;
}

export interface StopLossTakeProfitResponse {
  stopLoss: number;
  takeProfit: number;
  risk: number;
  reward: number;
  riskRewardRatio: number;
  currency: string;
}

export interface AverageDownRequest {
  initialShares: number;
  entryPrice: number;
  currentPrice: number;
  targetLossPercent: number;
  currency: string;
}

export interface AverageDownResponse {
  currentLossPercent: number;
  currentLossAmount: number;
  initialInvestment: number;
  additionalShares: number;
  additionalCost: number;
  totalShares: number;
  newAvgPrice: number;
  totalInvestment: number;
  newLossPercent: number;
  newLossAmount: number;
  breakevenPrice: number;
  gainNeededPercent: number;
  currency: string;
  message: string;
}

export interface LossRecoveryRequest {
  lossAmount: number;
  currentAccountBalance: number;
  winRate: number;
  averageWin: number;
  averageLoss: number;
  currency: string;
}

export interface LossRecoveryResponse {
  lossPercentage: number;
  recoveryPercentNeeded: number;
  expectancyPerTrade: number;
  tradesToRecover: number | null;
  consecutiveWinsNeeded: number;
  probability: number;
  currency: string;
  message: string;
}