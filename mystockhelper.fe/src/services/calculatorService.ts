import api from './api';
import type {
  ProfitLossRequest,
  ProfitLossResponse,
  PositionSizeRequest,
  PositionSizeResponse,
  StopLossTakeProfitRequest,
  StopLossTakeProfitResponse,
  AverageDownRequest,
  AverageDownResponse,
  LossRecoveryRequest,
  LossRecoveryResponse,
} from '../types';

export const calculatorService = {
  calculateProfitLoss: async (request: ProfitLossRequest): Promise<ProfitLossResponse> => {
    const response = await api.post<ProfitLossResponse>('/calculator/profitloss', request);
    return response.data;
  },

  calculatePositionSize: async (request: PositionSizeRequest): Promise<PositionSizeResponse> => {
    const response = await api.post<PositionSizeResponse>('/calculator/positionsize', request);
    return response.data;
  },

  calculateStopLossTakeProfit: async (request: StopLossTakeProfitRequest): Promise<StopLossTakeProfitResponse> => {
    const response = await api.post<StopLossTakeProfitResponse>('/calculator/sltp', request);
    return response.data;
  },

  calculateAverageDown: async (request: AverageDownRequest): Promise<AverageDownResponse> => {
    const response = await api.post<AverageDownResponse>('/calculator/averagedown', request);
    return response.data;
  },

  calculateLossRecovery: async (request: LossRecoveryRequest): Promise<LossRecoveryResponse> => {
    const response = await api.post<LossRecoveryResponse>('/calculator/lossrecovery', request);
    return response.data;
  },
  async fetchStockData(req: any): Promise<any> {
    // Mock or call backend
    throw new Error('Implement fetchStockData in backend');
  },
  async exportToExcel(data: any): Promise<void> {
    // Trigger file download
    console.log('Export:', data);
  },
};