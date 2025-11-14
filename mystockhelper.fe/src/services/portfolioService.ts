// src/services/portfolioService.ts
import api from './api';
import type {
  // Existing calculator types (keep them if you import the file elsewhere)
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
  // ---- NEW PORTFOLIO TYPES (add these to ../types/index.ts) ----
  PortfolioResponse,
  ExportPortfolioRequest,
} from '../types';

/**
 * Portfolio service – talks to the .NET backend.
 */
export const portfolioService = {
  /**
   * GET /portfolio
   * Returns the whole portfolio + account summary.
   */
  fetchPortfolio: async (): Promise<PortfolioResponse> => {
    const response = await api.get<PortfolioResponse>('/portfolio');
    return response.data;
  },

  /**
   * POST /portfolio/averagedown
   * Optional helper if you want the server to do the avg-down math
   * (your React component already does it, but you can keep the API for consistency).
   */
  calculateAverageDown: async (
    request: AverageDownRequest
  ): Promise<AverageDownResponse> => {
    const response = await api.post<AverageDownResponse>(
      '/portfolio/averagedown',
      request
    );
    return response.data;
  },

  /**
   * POST /portfolio/export
   * Sends positions + summary to the server and receives an Excel file.
   */
  exportPortfolio: async (
    request: ExportPortfolioRequest
  ): Promise<Blob> => {
    const response = await api.post<Blob>('/portfolio/export', request, {
      responseType: 'blob', // <-- important for binary data
    });
    return response.data;
  },
};