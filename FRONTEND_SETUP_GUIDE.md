# Frontend Setup Guide - React/TypeScript

## Step 1: Create React App

### 1.1 Create React Application
```bash
# Navigate to project root (where MyStockHelper.API is)
cd C:\Users\krack\source\repos\myStockHelper

# Create React app with TypeScript
npx create-react-app my-stock-helper-frontend --template typescript

# Wait for installation to complete
```

### 1.2 Install Dependencies
```bash
cd my-stock-helper-frontend

# Install required packages
npm install axios
npm install @mui/material @emotion/react @emotion/styled
npm install @mui/x-data-grid
npm install react-router-dom
```

---

## Step 2: Create Project Structure

### 2.1 Create Folders
Inside `my-stock-helper-frontend/src/`, create these folders:
```
src/
├── components/
│   ├── Calculator/
│   ├── Portfolio/
│   └── Reader/
├── services/
├── types/
└── utils/
```

**How to create:**
- Right-click on `src` folder → New Folder → `components`
- Right-click on `components` → New Folder → `Calculator`
- Right-click on `components` → New Folder → `Portfolio`
- Right-click on `components` → New Folder → `Reader`
- Right-click on `src` folder → New Folder → `services`
- Right-click on `src` folder → New Folder → `types`
- Right-click on `src` folder → New Folder → `utils`

---

## Step 3: Create Type Definitions

### 3.1 Create types/calculator.ts
Create file: `src/types/calculator.ts`

```typescript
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
```

### 3.2 Create types/index.ts
Create file: `src/types/index.ts`

```typescript
export * from './calculator';
```

---

## Step 4: Create API Service Layer

### 4.1 Create services/api.ts
Create file: `src/services/api.ts`

```typescript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:5036/api', // Change to https://localhost:7008 if using HTTPS
  headers: {
    'Content-Type': 'application/json',
  },
});

export default api;
```

### 4.2 Create services/calculatorService.ts
Create file: `src/services/calculatorService.ts`

```typescript
import api from './api';
import {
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
};
```

---

## Step 5: Create Calculator Components

### 5.1 Create Calculator/ProfitLossCalculator.tsx
Create file: `src/components/Calculator/ProfitLossCalculator.tsx`

```typescript
import React, { useState } from 'react';
import {
  Box,
  Button,
  TextField,
  RadioGroup,
  FormControlLabel,
  Radio,
  Typography,
  Paper,
  Alert,
} from '@mui/material';
import { calculatorService } from '../../services/calculatorService';
import { ProfitLossRequest, ProfitLossResponse } from '../../types';

const ProfitLossCalculator: React.FC = () => {
  const [positionType, setPositionType] = useState<'Long' | 'Short'>('Long');
  const [entryPrice, setEntryPrice] = useState('');
  const [exitPrice, setExitPrice] = useState('');
  const [shares, setShares] = useState('');
  const [currency, setCurrency] = useState('$');
  const [result, setResult] = useState<ProfitLossResponse | null>(null);
  const [error, setError] = useState<string>('');
  const [loading, setLoading] = useState(false);

  const handleCalculate = async () => {
    setError('');
    setResult(null);

    if (!entryPrice || !exitPrice || !shares) {
      setError('Please fill in all fields');
      return;
    }

    try {
      setLoading(true);
      const request: ProfitLossRequest = {
        positionType,
        entryPrice: parseFloat(entryPrice),
        exitPrice: parseFloat(exitPrice),
        shares: parseFloat(shares),
        currency,
      };

      const response = await calculatorService.calculateProfitLoss(request);
      setResult(response);
    } catch (err: any) {
      setError(err.response?.data?.error || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h5" gutterBottom>
        Profit/Loss Calculator
      </Typography>

      <Paper sx={{ p: 3, mt: 2 }}>
        <RadioGroup
          row
          value={positionType}
          onChange={(e) => setPositionType(e.target.value as 'Long' | 'Short')}
        >
          <FormControlLabel value="Long" control={<Radio />} label="Long" />
          <FormControlLabel value="Short" control={<Radio />} label="Short" />
        </RadioGroup>

        <TextField
          label="Entry Price"
          type="number"
          value={entryPrice}
          onChange={(e) => setEntryPrice(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Exit Price"
          type="number"
          value={exitPrice}
          onChange={(e) => setExitPrice(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Shares/Contracts"
          type="number"
          value={shares}
          onChange={(e) => setShares(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Currency"
          value={currency}
          onChange={(e) => setCurrency(e.target.value)}
          margin="normal"
          sx={{ width: 150 }}
        />

        <Button
          variant="contained"
          onClick={handleCalculate}
          disabled={loading}
          sx={{ mt: 2 }}
        >
          {loading ? 'Calculating...' : 'Calculate P/L'}
        </Button>

        {error && (
          <Alert severity="error" sx={{ mt: 2 }}>
            {error}
          </Alert>
        )}

        {result && (
          <Paper sx={{ p: 2, mt: 3, bgcolor: result.type === 'Profit' ? '#e8f5e9' : result.type === 'Loss' ? '#ffebee' : '#f5f5f5' }}>
            <Typography variant="h6">Results:</Typography>
            <Typography>
              P/L: {result.currency}{result.profitLoss.toFixed(2)}
            </Typography>
            <Typography>
              P/L %: {result.profitLossPercent.toFixed(2)}%
            </Typography>
            <Typography variant="h6" color={result.type === 'Profit' ? 'success.main' : result.type === 'Loss' ? 'error.main' : 'text.primary'}>
              Type: {result.type}
            </Typography>
          </Paper>
        )}
      </Paper>
    </Box>
  );
};

export default ProfitLossCalculator;
```

### 5.2 Create Calculator/PositionSizeCalculator.tsx
Create file: `src/components/Calculator/PositionSizeCalculator.tsx`

```typescript
import React, { useState } from 'react';
import {
  Box,
  Button,
  TextField,
  Typography,
  Paper,
  Alert,
} from '@mui/material';
import { calculatorService } from '../../services/calculatorService';
import { PositionSizeRequest, PositionSizeResponse } from '../../types';

const PositionSizeCalculator: React.FC = () => {
  const [accountSize, setAccountSize] = useState('');
  const [riskPercent, setRiskPercent] = useState('2');
  const [entryPrice, setEntryPrice] = useState('');
  const [stopLossPrice, setStopLossPrice] = useState('');
  const [currency, setCurrency] = useState('$');
  const [result, setResult] = useState<PositionSizeResponse | null>(null);
  const [error, setError] = useState<string>('');
  const [loading, setLoading] = useState(false);

  const handleCalculate = async () => {
    setError('');
    setResult(null);

    if (!accountSize || !riskPercent || !entryPrice || !stopLossPrice) {
      setError('Please fill in all fields');
      return;
    }

    try {
      setLoading(true);
      const request: PositionSizeRequest = {
        accountSize: parseFloat(accountSize),
        riskPercent: parseFloat(riskPercent),
        entryPrice: parseFloat(entryPrice),
        stopLossPrice: parseFloat(stopLossPrice),
        currency,
      };

      const response = await calculatorService.calculatePositionSize(request);
      setResult(response);
    } catch (err: any) {
      setError(err.response?.data?.error || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h5" gutterBottom>
        Position Size Calculator
      </Typography>

      <Paper sx={{ p: 3, mt: 2 }}>
        <TextField
          label="Account Size"
          type="number"
          value={accountSize}
          onChange={(e) => setAccountSize(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Risk % per Trade"
          type="number"
          value={riskPercent}
          onChange={(e) => setRiskPercent(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Entry Price"
          type="number"
          value={entryPrice}
          onChange={(e) => setEntryPrice(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Stop Loss Price"
          type="number"
          value={stopLossPrice}
          onChange={(e) => setStopLossPrice(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Currency"
          value={currency}
          onChange={(e) => setCurrency(e.target.value)}
          margin="normal"
          sx={{ width: 150 }}
        />

        <Button
          variant="contained"
          onClick={handleCalculate}
          disabled={loading}
          sx={{ mt: 2 }}
        >
          {loading ? 'Calculating...' : 'Calculate Position Size'}
        </Button>

        {error && (
          <Alert severity="error" sx={{ mt: 2 }}>
            {error}
          </Alert>
        )}

        {result && (
          <Paper sx={{ p: 2, mt: 3, bgcolor: '#e3f2fd' }}>
            <Typography variant="h6">Results:</Typography>
            <Typography>
              Position Size: {result.positionSize.toFixed(2)} shares
            </Typography>
            <Typography>
              Position Value: {result.currency}{result.positionValue.toFixed(2)}
            </Typography>
            <Typography>
              Risk Amount: {result.currency}{result.riskAmount.toFixed(2)}
            </Typography>
            <Typography>
              Risk per Share: {result.currency}{result.riskPerShare.toFixed(2)}
            </Typography>
          </Paper>
        )}
      </Paper>
    </Box>
  );
};

export default PositionSizeCalculator;
```

### 5.3 Create Calculator/SLTPCalculator.tsx
Create file: `src/components/Calculator/SLTPCalculator.tsx`

```typescript
import React, { useState } from 'react';
import {
  Box,
  Button,
  TextField,
  RadioGroup,
  FormControlLabel,
  Radio,
  Typography,
  Paper,
  Alert,
} from '@mui/material';
import { calculatorService } from '../../services/calculatorService';
import { StopLossTakeProfitRequest, StopLossTakeProfitResponse } from '../../types';

const SLTPCalculator: React.FC = () => {
  const [positionType, setPositionType] = useState<'Long' | 'Short'>('Long');
  const [entryPrice, setEntryPrice] = useState('');
  const [shares, setShares] = useState('');
  const [riskAmount, setRiskAmount] = useState('');
  const [riskRewardRatio, setRiskRewardRatio] = useState('2');
  const [currency, setCurrency] = useState('$');
  const [result, setResult] = useState<StopLossTakeProfitResponse | null>(null);
  const [error, setError] = useState<string>('');
  const [loading, setLoading] = useState(false);

  const handleCalculate = async () => {
    setError('');
    setResult(null);

    if (!entryPrice || !shares || !riskAmount || !riskRewardRatio) {
      setError('Please fill in all fields');
      return;
    }

    try {
      setLoading(true);
      const request: StopLossTakeProfitRequest = {
        positionType,
        entryPrice: parseFloat(entryPrice),
        shares: parseFloat(shares),
        riskAmount: parseFloat(riskAmount),
        riskRewardRatio: parseFloat(riskRewardRatio),
        currency,
      };

      const response = await calculatorService.calculateStopLossTakeProfit(request);
      setResult(response);
    } catch (err: any) {
      setError(err.response?.data?.error || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h5" gutterBottom>
        Stop Loss / Take Profit Calculator
      </Typography>

      <Paper sx={{ p: 3, mt: 2 }}>
        <RadioGroup
          row
          value={positionType}
          onChange={(e) => setPositionType(e.target.value as 'Long' | 'Short')}
        >
          <FormControlLabel value="Long" control={<Radio />} label="Long" />
          <FormControlLabel value="Short" control={<Radio />} label="Short" />
        </RadioGroup>

        <TextField
          label="Entry Price"
          type="number"
          value={entryPrice}
          onChange={(e) => setEntryPrice(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Shares/Contracts"
          type="number"
          value={shares}
          onChange={(e) => setShares(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Risk Amount"
          type="number"
          value={riskAmount}
          onChange={(e) => setRiskAmount(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Risk/Reward Ratio"
          type="number"
          value={riskRewardRatio}
          onChange={(e) => setRiskRewardRatio(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Currency"
          value={currency}
          onChange={(e) => setCurrency(e.target.value)}
          margin="normal"
          sx={{ width: 150 }}
        />

        <Button
          variant="contained"
          onClick={handleCalculate}
          disabled={loading}
          sx={{ mt: 2 }}
        >
          {loading ? 'Calculating...' : 'Calculate SL/TP'}
        </Button>

        {error && (
          <Alert severity="error" sx={{ mt: 2 }}>
            {error}
          </Alert>
        )}

        {result && (
          <Paper sx={{ p: 2, mt: 3, bgcolor: '#e3f2fd' }}>
            <Typography variant="h6">Results:</Typography>
            <Typography>
              Stop Loss: {result.currency}{result.stopLoss.toFixed(2)}
            </Typography>
            <Typography>
              Take Profit: {result.currency}{result.takeProfit.toFixed(2)}
            </Typography>
            <Typography>
              Risk: {result.currency}{result.risk.toFixed(2)}
            </Typography>
            <Typography>
              Reward: {result.currency}{result.reward.toFixed(2)}
            </Typography>
            <Typography>
              Risk/Reward: 1:{result.riskRewardRatio}
            </Typography>
          </Paper>
        )}
      </Paper>
    </Box>
  );
};

export default SLTPCalculator;
```

### 5.4 Create Calculator/AverageDownCalculator.tsx
Create file: `src/components/Calculator/AverageDownCalculator.tsx`

```typescript
import React, { useState } from 'react';
import {
  Box,
  Button,
  TextField,
  Typography,
  Paper,
  Alert,
} from '@mui/material';
import { calculatorService } from '../../services/calculatorService';
import { AverageDownRequest, AverageDownResponse } from '../../types';

const AverageDownCalculator: React.FC = () => {
  const [initialShares, setInitialShares] = useState('');
  const [entryPrice, setEntryPrice] = useState('');
  const [currentPrice, setCurrentPrice] = useState('');
  const [targetLossPercent, setTargetLossPercent] = useState('0');
  const [currency, setCurrency] = useState('$');
  const [result, setResult] = useState<AverageDownResponse | null>(null);
  const [error, setError] = useState<string>('');
  const [loading, setLoading] = useState(false);

  const handleCalculate = async () => {
    setError('');
    setResult(null);

    if (!initialShares || !entryPrice || !currentPrice) {
      setError('Please fill in all required fields');
      return;
    }

    try {
      setLoading(true);
      const request: AverageDownRequest = {
        initialShares: parseFloat(initialShares),
        entryPrice: parseFloat(entryPrice),
        currentPrice: parseFloat(currentPrice),
        targetLossPercent: parseFloat(targetLossPercent),
        currency,
      };

      const response = await calculatorService.calculateAverageDown(request);
      setResult(response);
      
      if (response.message) {
        if (response.message.includes('Warning')) {
          setError(response.message);
        }
      }
    } catch (err: any) {
      setError(err.response?.data?.error || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h5" gutterBottom>
        Average Down Calculator
      </Typography>

      <Paper sx={{ p: 3, mt: 2 }}>
        <TextField
          label="Initial Shares"
          type="number"
          value={initialShares}
          onChange={(e) => setInitialShares(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Entry Price"
          type="number"
          value={entryPrice}
          onChange={(e) => setEntryPrice(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Current Price"
          type="number"
          value={currentPrice}
          onChange={(e) => setCurrentPrice(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Target Loss % (e.g., 5 for -5%)"
          type="number"
          value={targetLossPercent}
          onChange={(e) => setTargetLossPercent(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Currency"
          value={currency}
          onChange={(e) => setCurrency(e.target.value)}
          margin="normal"
          sx={{ width: 150 }}
        />

        <Button
          variant="contained"
          onClick={handleCalculate}
          disabled={loading}
          sx={{ mt: 2 }}
        >
          {loading ? 'Calculating...' : 'Calculate Average Down'}
        </Button>

        {error && (
          <Alert severity={error.includes('Warning') ? 'warning' : 'error'} sx={{ mt: 2 }}>
            {error}
          </Alert>
        )}

        {result && result.message && !result.message.includes('Warning') && (
          <Alert severity="info" sx={{ mt: 2 }}>
            {result.message}
          </Alert>
        )}

        {result && result.additionalShares > 0 && (
          <Paper sx={{ p: 2, mt: 3, bgcolor: '#fff9c4' }}>
            <Typography variant="h6">CURRENT POSITION:</Typography>
            <Typography>
              Loss: {result.currentLossPercent.toFixed(2)}% ({result.currency}{result.currentLossAmount.toFixed(2)})
            </Typography>
            <Typography>
              Investment: {result.currency}{result.initialInvestment.toFixed(2)}
            </Typography>

            <Typography variant="h6" sx={{ mt: 2 }}>TO REACH -{targetLossPercent}% LOSS:</Typography>
            <Typography>
              Buy Additional: {result.additionalShares.toFixed(2)} shares
            </Typography>
            <Typography>
              Additional Cost: {result.currency}{result.additionalCost.toFixed(2)}
            </Typography>

            <Typography variant="h6" sx={{ mt: 2 }}>NEW POSITION:</Typography>
            <Typography>
              Total Shares: {result.totalShares.toFixed(2)}
            </Typography>
            <Typography>
              New Avg Price: {result.currency}{result.newAvgPrice.toFixed(2)}
            </Typography>
            <Typography>
              Total Investment: {result.currency}{result.totalInvestment.toFixed(2)}
            </Typography>
            <Typography>
              New Loss: {result.newLossPercent.toFixed(2)}% ({result.currency}{result.newLossAmount.toFixed(2)})
            </Typography>

            <Typography variant="h6" sx={{ mt: 2 }}>BREAKEVEN TARGETS:</Typography>
            <Typography>
              Breakeven Price: {result.currency}{result.breakevenPrice.toFixed(2)}
            </Typography>
            <Typography>
              Gain Needed: {result.gainNeededPercent.toFixed(2)}%
            </Typography>
          </Paper>
        )}
      </Paper>
    </Box>
  );
};

export default AverageDownCalculator;
```

### 5.5 Create Calculator/LossRecoveryCalculator.tsx
Create file: `src/components/Calculator/LossRecoveryCalculator.tsx`

```typescript
import React, { useState } from 'react';
import {
  Box,
  Button,
  TextField,
  Typography,
  Paper,
  Alert,
} from '@mui/material';
import { calculatorService } from '../../services/calculatorService';
import { LossRecoveryRequest, LossRecoveryResponse } from '../../types';

const LossRecoveryCalculator: React.FC = () => {
  const [lossAmount, setLossAmount] = useState('');
  const [currentAccountBalance, setCurrentAccountBalance] = useState('');
  const [winRate, setWinRate] = useState('50');
  const [averageWin, setAverageWin] = useState('');
  const [averageLoss, setAverageLoss] = useState('');
  const [currency, setCurrency] = useState('$');
  const [result, setResult] = useState<LossRecoveryResponse | null>(null);
  const [error, setError] = useState<string>('');
  const [loading, setLoading] = useState(false);

  const handleCalculate = async () => {
    setError('');
    setResult(null);

    if (!lossAmount || !currentAccountBalance || !winRate || !averageWin || !averageLoss) {
      setError('Please fill in all fields');
      return;
    }

    try {
      setLoading(true);
      const request: LossRecoveryRequest = {
        lossAmount: parseFloat(lossAmount),
        currentAccountBalance: parseFloat(currentAccountBalance),
        winRate: parseFloat(winRate),
        averageWin: parseFloat(averageWin),
        averageLoss: parseFloat(averageLoss),
        currency,
      };

      const response = await calculatorService.calculateLossRecovery(request);
      setResult(response);
      
      if (response.message) {
        setError(response.message);
      }
    } catch (err: any) {
      setError(err.response?.data?.error || 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h5" gutterBottom>
        Loss Recovery Calculator
      </Typography>

      <Paper sx={{ p: 3, mt: 2 }}>
        <TextField
          label="Loss Amount"
          type="number"
          value={lossAmount}
          onChange={(e) => setLossAmount(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Current Account Balance"
          type="number"
          value={currentAccountBalance}
          onChange={(e) => setCurrentAccountBalance(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Win Rate (%)"
          type="number"
          value={winRate}
          onChange={(e) => setWinRate(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Average Win"
          type="number"
          value={averageWin}
          onChange={(e) => setAverageWin(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Average Loss"
          type="number"
          value={averageLoss}
          onChange={(e) => setAverageLoss(e.target.value)}
          fullWidth
          margin="normal"
        />

        <TextField
          label="Currency"
          value={currency}
          onChange={(e) => setCurrency(e.target.value)}
          margin="normal"
          sx={{ width: 150 }}
        />

        <Button
          variant="contained"
          onClick={handleCalculate}
          disabled={loading}
          sx={{ mt: 2 }}
        >
          {loading ? 'Calculating...' : 'Calculate Recovery Plan'}
        </Button>

        {error && (
          <Alert severity={error.includes('Warning') ? 'warning' : 'error'} sx={{ mt: 2 }}>
            {error}
          </Alert>
        )}

        {result && (
          <Paper sx={{ p: 2, mt: 3, bgcolor: '#fff3e0' }}>
            <Typography variant="h6">Results:</Typography>
            <Typography>
              Loss Percentage: {result.lossPercentage.toFixed(2)}%
            </Typography>
            <Typography>
              Recovery % Needed: {result.recoveryPercentNeeded.toFixed(2)}%
            </Typography>
            <Typography>
              Expectancy per Trade: {result.currency}{result.expectancyPerTrade.toFixed(2)}
            </Typography>

            {result.tradesToRecover !== null ? (
              <Typography>
                Trades to Recover: {result.tradesToRecover.toFixed(1)} trades (at current stats)
              </Typography>
            ) : (
              <Typography color="error">
                Negative Expectancy! Cannot recover
              </Typography>
            )}

            <Typography>
              Consecutive Wins Needed: {result.consecutiveWinsNeeded.toFixed(1)}
            </Typography>
            <Typography>
              Probability: {result.probability.toFixed(4)}%
            </Typography>
          </Paper>
        )}
      </Paper>
    </Box>
  );
};

export default LossRecoveryCalculator;
```

### 5.6 Create Calculator/CalculatorTabs.tsx
Create file: `src/components/Calculator/CalculatorTabs.tsx`

```typescript
import React, { useState } from 'react';
import { Tabs, Tab, Box } from '@mui/material';
import ProfitLossCalculator from './ProfitLossCalculator';
import PositionSizeCalculator from './PositionSizeCalculator';
import SLTPCalculator from './SLTPCalculator';
import AverageDownCalculator from './AverageDownCalculator';
import LossRecoveryCalculator from './LossRecoveryCalculator';

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;

  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`calculator-tabpanel-${index}`}
      aria-labelledby={`calculator-tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );
}

const CalculatorTabs: React.FC = () => {
  const [value, setValue] = useState(0);

  const handleChange = (event: React.SyntheticEvent, newValue: number) => {
    setValue(newValue);
  };

  return (
    <Box sx={{ width: '100%' }}>
      <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
        <Tabs value={value} onChange={handleChange} aria-label="calculator tabs">
          <Tab label="Profit/Loss Calculator" />
          <Tab label="Position Size Calculator" />
          <Tab label="SL/TP Calculator" />
          <Tab label="Average Down Calculator" />
          <Tab label="Loss Recovery Calculator" />
        </Tabs>
      </Box>

      <TabPanel value={value} index={0}>
        <ProfitLossCalculator />
      </TabPanel>
      <TabPanel value={value} index={1}>
        <PositionSizeCalculator />
      </TabPanel>
      <TabPanel value={value} index={2}>
        <SLTPCalculator />
      </TabPanel>
      <TabPanel value={value} index={3}>
        <AverageDownCalculator />
      </TabPanel>
      <TabPanel value={value} index={4}>
        <LossRecoveryCalculator />
      </TabPanel>
    </Box>
  );
};

export default CalculatorTabs;
```

---

## Step 6: Create Main App Component

### 6.1 Update App.tsx
Replace the content of `src/App.tsx` with:

```typescript
import React, { useState } from 'react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import { CssBaseline, Tabs, Tab, Box } from '@mui/material';
import CalculatorTabs from './components/Calculator/CalculatorTabs';

const theme = createTheme({
  palette: {
    primary: {
      main: '#2196F3',
    },
    secondary: {
      main: '#FF9800',
    },
  },
});

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;

  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`main-tabpanel-${index}`}
      aria-labelledby={`main-tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );
}

function App() {
  const [value, setValue] = useState(0);

  const handleChange = (event: React.SyntheticEvent, newValue: number) => {
    setValue(newValue);
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box sx={{ width: '100%', minHeight: '100vh', bgcolor: 'background.default' }}>
        <Box sx={{ borderBottom: 1, borderColor: 'divider', bgcolor: 'background.paper' }}>
          <Tabs value={value} onChange={handleChange} aria-label="main tabs" centered>
            <Tab label="Portfolio Viewer" />
            <Tab label="Position Calculator" />
            <Tab label="Stock Reader" />
          </Tabs>
        </Box>

        <TabPanel value={value} index={0}>
          <Box sx={{ textAlign: 'center', p: 5 }}>
            Portfolio Viewer - Coming Soon
          </Box>
        </TabPanel>
        <TabPanel value={value} index={1}>
          <CalculatorTabs />
        </TabPanel>
        <TabPanel value={value} index={2}>
          <Box sx={{ textAlign: 'center', p: 5 }}>
            Stock Reader - Coming Soon
          </Box>
        </TabPanel>
      </Box>
    </ThemeProvider>
  );
}

export default App;
```

---

## Step 7: Test the Application

### 7.1 Start the Backend
```bash
# In one terminal
cd MyStockHelper.API
dotnet run
```

### 7.2 Start the Frontend
```bash
# In another terminal
cd my-stock-helper-frontend
npm start
```

The app should open at `http://localhost:3000`

### 7.3 Test the Calculators
1. Click on "Position Calculator" tab
2. Try each calculator sub-tab
3. Fill in the forms and click "Calculate"
4. Verify results match the backend

---

## Checklist

- [ ] Created React app with TypeScript
- [ ] Installed all dependencies
- [ ] Created folder structure
- [ ] Created type definitions
- [ ] Created API service layer
- [ ] Created all 5 calculator components
- [ ] Created CalculatorTabs component
- [ ] Updated App.tsx
- [ ] Tested all calculators
- [ ] Verified API connection

---

## Troubleshooting

### CORS Error
If you get CORS errors, make sure:
- Backend is running
- Backend CORS is configured (already done in Program.cs)
- API URL in `services/api.ts` matches backend URL

### API Connection Error
- Check backend is running on `http://localhost:5036`
- Update `baseURL` in `services/api.ts` if using different port
- Check browser console for errors

### Build Errors
- Make sure all imports are correct
- Check TypeScript types match backend models
- Run `npm install` again if dependencies are missing

---

## Next Steps

After calculators are working:
1. Create Portfolio components
2. Create Reader components
3. Add styling and polish
4. Add error handling improvements
5. Add loading states

