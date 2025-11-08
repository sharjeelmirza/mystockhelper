# Frontend Setup Guide - React/TypeScript with Fluent UI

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
npm install @fluentui/react-components
npm install @fluentui/react-icons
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

## Step 5: Create Calculator Components (Fluent UI)

### 5.1 Create Calculator/ProfitLossCalculator.tsx
Create file: `src/components/Calculator/ProfitLossCalculator.tsx`

```typescript
import React, { useState } from 'react';
import {
  Button,
  Input,
  RadioGroup,
  Radio,
  Field,
  MessageBar,
  MessageBarBody,
  Card,
  CardHeader,
  Text,
  makeStyles,
  tokens,
} from '@fluentui/react-components';
import { calculatorService } from '../../services/calculatorService';
import { ProfitLossRequest, ProfitLossResponse } from '../../types';

const useStyles = makeStyles({
  container: {
    padding: tokens.spacingVerticalXL,
  },
  card: {
    marginTop: tokens.spacingVerticalL,
  },
  resultCard: {
    marginTop: tokens.spacingVerticalL,
    padding: tokens.spacingVerticalL,
  },
  profit: {
    backgroundColor: tokens.colorPaletteGreenBackground2,
    padding: tokens.spacingVerticalM,
    borderRadius: tokens.borderRadiusMedium,
  },
  loss: {
    backgroundColor: tokens.colorPaletteRedBackground2,
    padding: tokens.spacingVerticalM,
    borderRadius: tokens.borderRadiusMedium,
  },
  breakeven: {
    backgroundColor: tokens.colorNeutralBackground2,
    padding: tokens.spacingVerticalM,
    borderRadius: tokens.borderRadiusMedium,
  },
});

const ProfitLossCalculator: React.FC = () => {
  const styles = useStyles();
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
    <div className={styles.container}>
      <Text as="h2" size={600} weight="semibold">
        Profit/Loss Calculator
      </Text>

      <Card className={styles.card}>
        <CardHeader header={<Text weight="semibold">Input Parameters</Text>} />
        <div style={{ padding: '16px' }}>
          <Field label="Position Type">
            <RadioGroup
              value={positionType}
              onChange={(_, data) => setPositionType(data.value as 'Long' | 'Short')}
            >
              <Radio value="Long" label="Long" />
              <Radio value="Short" label="Short" />
            </RadioGroup>
          </Field>

          <Field label="Entry Price" required>
            <Input
              type="number"
              value={entryPrice}
              onChange={(_, data) => setEntryPrice(data.value)}
            />
          </Field>

          <Field label="Exit Price" required>
            <Input
              type="number"
              value={exitPrice}
              onChange={(_, data) => setExitPrice(data.value)}
            />
          </Field>

          <Field label="Shares/Contracts" required>
            <Input
              type="number"
              value={shares}
              onChange={(_, data) => setShares(data.value)}
            />
          </Field>

          <Field label="Currency">
            <Input
              value={currency}
              onChange={(_, data) => setCurrency(data.value)}
              style={{ width: '150px' }}
            />
          </Field>

          <Button
            appearance="primary"
            onClick={handleCalculate}
            disabled={loading}
            style={{ marginTop: '16px' }}
          >
            {loading ? 'Calculating...' : 'Calculate P/L'}
          </Button>

          {error && (
            <MessageBar intent="error" style={{ marginTop: '16px' }}>
              <MessageBarBody>{error}</MessageBarBody>
            </MessageBar>
          )}

          {result && (
            <div
              className={
                result.type === 'Profit'
                  ? styles.profit
                  : result.type === 'Loss'
                  ? styles.loss
                  : styles.breakeven
              }
              style={{ marginTop: '16px' }}
            >
              <Text as="h3" weight="semibold">
                Results:
              </Text>
              <Text>
                P/L: {result.currency}{result.profitLoss.toFixed(2)}
              </Text>
              <br />
              <Text>
                P/L %: {result.profitLossPercent.toFixed(2)}%
              </Text>
              <br />
              <Text weight="semibold">
                Type: {result.type}
              </Text>
            </div>
          )}
        </div>
      </Card>
    </div>
  );
};

export default ProfitLossCalculator;
```

### 5.2 Create Calculator/PositionSizeCalculator.tsx
Create file: `src/components/Calculator/PositionSizeCalculator.tsx`

```typescript
import React, { useState } from 'react';
import {
  Button,
  Input,
  Field,
  MessageBar,
  MessageBarBody,
  Card,
  CardHeader,
  Text,
  makeStyles,
  tokens,
} from '@fluentui/react-components';
import { calculatorService } from '../../services/calculatorService';
import { PositionSizeRequest, PositionSizeResponse } from '../../types';

const useStyles = makeStyles({
  container: {
    padding: tokens.spacingVerticalXL,
  },
  card: {
    marginTop: tokens.spacingVerticalL,
  },
  resultCard: {
    marginTop: tokens.spacingVerticalL,
    padding: tokens.spacingVerticalL,
    backgroundColor: tokens.colorBrandBackground2,
  },
});

const PositionSizeCalculator: React.FC = () => {
  const styles = useStyles();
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
    <div className={styles.container}>
      <Text as="h2" size={600} weight="semibold">
        Position Size Calculator
      </Text>

      <Card className={styles.card}>
        <CardHeader header={<Text weight="semibold">Input Parameters</Text>} />
        <div style={{ padding: '16px' }}>
          <Field label="Account Size" required>
            <Input
              type="number"
              value={accountSize}
              onChange={(_, data) => setAccountSize(data.value)}
            />
          </Field>

          <Field label="Risk % per Trade" required>
            <Input
              type="number"
              value={riskPercent}
              onChange={(_, data) => setRiskPercent(data.value)}
            />
          </Field>

          <Field label="Entry Price" required>
            <Input
              type="number"
              value={entryPrice}
              onChange={(_, data) => setEntryPrice(data.value)}
            />
          </Field>

          <Field label="Stop Loss Price" required>
            <Input
              type="number"
              value={stopLossPrice}
              onChange={(_, data) => setStopLossPrice(data.value)}
            />
          </Field>

          <Field label="Currency">
            <Input
              value={currency}
              onChange={(_, data) => setCurrency(data.value)}
              style={{ width: '150px' }}
            />
          </Field>

          <Button
            appearance="primary"
            onClick={handleCalculate}
            disabled={loading}
            style={{ marginTop: '16px' }}
          >
            {loading ? 'Calculating...' : 'Calculate Position Size'}
          </Button>

          {error && (
            <MessageBar intent="error" style={{ marginTop: '16px' }}>
              <MessageBarBody>{error}</MessageBarBody>
            </MessageBar>
          )}

          {result && (
            <div className={styles.resultCard} style={{ marginTop: '16px' }}>
              <Text as="h3" weight="semibold">
                Results:
              </Text>
              <Text>
                Position Size: {result.positionSize.toFixed(2)} shares
              </Text>
              <br />
              <Text>
                Position Value: {result.currency}{result.positionValue.toFixed(2)}
              </Text>
              <br />
              <Text>
                Risk Amount: {result.currency}{result.riskAmount.toFixed(2)}
              </Text>
              <br />
              <Text>
                Risk per Share: {result.currency}{result.riskPerShare.toFixed(2)}
              </Text>
            </div>
          )}
        </div>
      </Card>
    </div>
  );
};

export default PositionSizeCalculator;
```

### 5.3 Create Calculator/SLTPCalculator.tsx
Create file: `src/components/Calculator/SLTPCalculator.tsx`

```typescript
import React, { useState } from 'react';
import {
  Button,
  Input,
  RadioGroup,
  Radio,
  Field,
  MessageBar,
  MessageBarBody,
  Card,
  CardHeader,
  Text,
  makeStyles,
  tokens,
} from '@fluentui/react-components';
import { calculatorService } from '../../services/calculatorService';
import { StopLossTakeProfitRequest, StopLossTakeProfitResponse } from '../../types';

const useStyles = makeStyles({
  container: {
    padding: tokens.spacingVerticalXL,
  },
  card: {
    marginTop: tokens.spacingVerticalL,
  },
  resultCard: {
    marginTop: tokens.spacingVerticalL,
    padding: tokens.spacingVerticalL,
    backgroundColor: tokens.colorBrandBackground2,
  },
});

const SLTPCalculator: React.FC = () => {
  const styles = useStyles();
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
    <div className={styles.container}>
      <Text as="h2" size={600} weight="semibold">
        Stop Loss / Take Profit Calculator
      </Text>

      <Card className={styles.card}>
        <CardHeader header={<Text weight="semibold">Input Parameters</Text>} />
        <div style={{ padding: '16px' }}>
          <Field label="Position Type">
            <RadioGroup
              value={positionType}
              onChange={(_, data) => setPositionType(data.value as 'Long' | 'Short')}
            >
              <Radio value="Long" label="Long" />
              <Radio value="Short" label="Short" />
            </RadioGroup>
          </Field>

          <Field label="Entry Price" required>
            <Input
              type="number"
              value={entryPrice}
              onChange={(_, data) => setEntryPrice(data.value)}
            />
          </Field>

          <Field label="Shares/Contracts" required>
            <Input
              type="number"
              value={shares}
              onChange={(_, data) => setShares(data.value)}
            />
          </Field>

          <Field label="Risk Amount" required>
            <Input
              type="number"
              value={riskAmount}
              onChange={(_, data) => setRiskAmount(data.value)}
            />
          </Field>

          <Field label="Risk/Reward Ratio" required>
            <Input
              type="number"
              value={riskRewardRatio}
              onChange={(_, data) => setRiskRewardRatio(data.value)}
            />
          </Field>

          <Field label="Currency">
            <Input
              value={currency}
              onChange={(_, data) => setCurrency(data.value)}
              style={{ width: '150px' }}
            />
          </Field>

          <Button
            appearance="primary"
            onClick={handleCalculate}
            disabled={loading}
            style={{ marginTop: '16px' }}
          >
            {loading ? 'Calculating...' : 'Calculate SL/TP'}
          </Button>

          {error && (
            <MessageBar intent="error" style={{ marginTop: '16px' }}>
              <MessageBarBody>{error}</MessageBarBody>
            </MessageBar>
          )}

          {result && (
            <div className={styles.resultCard} style={{ marginTop: '16px' }}>
              <Text as="h3" weight="semibold">
                Results:
              </Text>
              <Text>
                Stop Loss: {result.currency}{result.stopLoss.toFixed(2)}
              </Text>
              <br />
              <Text>
                Take Profit: {result.currency}{result.takeProfit.toFixed(2)}
              </Text>
              <br />
              <Text>
                Risk: {result.currency}{result.risk.toFixed(2)}
              </Text>
              <br />
              <Text>
                Reward: {result.currency}{result.reward.toFixed(2)}
              </Text>
              <br />
              <Text>
                Risk/Reward: 1:{result.riskRewardRatio}
              </Text>
            </div>
          )}
        </div>
      </Card>
    </div>
  );
};

export default SLTPCalculator;
```

### 5.4 Create Calculator/AverageDownCalculator.tsx
Create file: `src/components/Calculator/AverageDownCalculator.tsx`

```typescript
import React, { useState } from 'react';
import {
  Button,
  Input,
  Field,
  MessageBar,
  MessageBarBody,
  Card,
  CardHeader,
  Text,
  makeStyles,
  tokens,
} from '@fluentui/react-components';
import { calculatorService } from '../../services/calculatorService';
import { AverageDownRequest, AverageDownResponse } from '../../types';

const useStyles = makeStyles({
  container: {
    padding: tokens.spacingVerticalXL,
  },
  card: {
    marginTop: tokens.spacingVerticalL,
  },
  resultCard: {
    marginTop: tokens.spacingVerticalL,
    padding: tokens.spacingVerticalL,
    backgroundColor: tokens.colorPaletteYellowBackground2,
  },
});

const AverageDownCalculator: React.FC = () => {
  const styles = useStyles();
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
    <div className={styles.container}>
      <Text as="h2" size={600} weight="semibold">
        Average Down Calculator
      </Text>

      <Card className={styles.card}>
        <CardHeader header={<Text weight="semibold">Input Parameters</Text>} />
        <div style={{ padding: '16px' }}>
          <Field label="Initial Shares" required>
            <Input
              type="number"
              value={initialShares}
              onChange={(_, data) => setInitialShares(data.value)}
            />
          </Field>

          <Field label="Entry Price" required>
            <Input
              type="number"
              value={entryPrice}
              onChange={(_, data) => setEntryPrice(data.value)}
            />
          </Field>

          <Field label="Current Price" required>
            <Input
              type="number"
              value={currentPrice}
              onChange={(_, data) => setCurrentPrice(data.value)}
            />
          </Field>

          <Field label="Target Loss % (e.g., 5 for -5%)" required>
            <Input
              type="number"
              value={targetLossPercent}
              onChange={(_, data) => setTargetLossPercent(data.value)}
            />
          </Field>

          <Field label="Currency">
            <Input
              value={currency}
              onChange={(_, data) => setCurrency(data.value)}
              style={{ width: '150px' }}
            />
          </Field>

          <Button
            appearance="primary"
            onClick={handleCalculate}
            disabled={loading}
            style={{ marginTop: '16px' }}
          >
            {loading ? 'Calculating...' : 'Calculate Average Down'}
          </Button>

          {error && (
            <MessageBar intent={error.includes('Warning') ? 'warning' : 'error'} style={{ marginTop: '16px' }}>
              <MessageBarBody>{error}</MessageBarBody>
            </MessageBar>
          )}

          {result && result.message && !result.message.includes('Warning') && (
            <MessageBar intent="info" style={{ marginTop: '16px' }}>
              <MessageBarBody>{result.message}</MessageBarBody>
            </MessageBar>
          )}

          {result && result.additionalShares > 0 && (
            <div className={styles.resultCard} style={{ marginTop: '16px' }}>
              <Text as="h3" weight="semibold">
                CURRENT POSITION:
              </Text>
              <Text>
                Loss: {result.currentLossPercent.toFixed(2)}% ({result.currency}{result.currentLossAmount.toFixed(2)})
              </Text>
              <br />
              <Text>
                Investment: {result.currency}{result.initialInvestment.toFixed(2)}
              </Text>

              <Text as="h3" weight="semibold" style={{ marginTop: '16px' }}>
                TO REACH -{targetLossPercent}% LOSS:
              </Text>
              <Text>
                Buy Additional: {result.additionalShares.toFixed(2)} shares
              </Text>
              <br />
              <Text>
                Additional Cost: {result.currency}{result.additionalCost.toFixed(2)}
              </Text>

              <Text as="h3" weight="semibold" style={{ marginTop: '16px' }}>
                NEW POSITION:
              </Text>
              <Text>
                Total Shares: {result.totalShares.toFixed(2)}
              </Text>
              <br />
              <Text>
                New Avg Price: {result.currency}{result.newAvgPrice.toFixed(2)}
              </Text>
              <br />
              <Text>
                Total Investment: {result.currency}{result.totalInvestment.toFixed(2)}
              </Text>
              <br />
              <Text>
                New Loss: {result.newLossPercent.toFixed(2)}% ({result.currency}{result.newLossAmount.toFixed(2)})
              </Text>

              <Text as="h3" weight="semibold" style={{ marginTop: '16px' }}>
                BREAKEVEN TARGETS:
              </Text>
              <Text>
                Breakeven Price: {result.currency}{result.breakevenPrice.toFixed(2)}
              </Text>
              <br />
              <Text>
                Gain Needed: {result.gainNeededPercent.toFixed(2)}%
              </Text>
            </div>
          )}
        </div>
      </Card>
    </div>
  );
};

export default AverageDownCalculator;
```

### 5.5 Create Calculator/LossRecoveryCalculator.tsx
Create file: `src/components/Calculator/LossRecoveryCalculator.tsx`

```typescript
import React, { useState } from 'react';
import {
  Button,
  Input,
  Field,
  MessageBar,
  MessageBarBody,
  Card,
  CardHeader,
  Text,
  makeStyles,
  tokens,
} from '@fluentui/react-components';
import { calculatorService } from '../../services/calculatorService';
import { LossRecoveryRequest, LossRecoveryResponse } from '../../types';

const useStyles = makeStyles({
  container: {
    padding: tokens.spacingVerticalXL,
  },
  card: {
    marginTop: tokens.spacingVerticalL,
  },
  resultCard: {
    marginTop: tokens.spacingVerticalL,
    padding: tokens.spacingVerticalL,
    backgroundColor: tokens.colorPaletteOrangeBackground2,
  },
});

const LossRecoveryCalculator: React.FC = () => {
  const styles = useStyles();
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
    <div className={styles.container}>
      <Text as="h2" size={600} weight="semibold">
        Loss Recovery Calculator
      </Text>

      <Card className={styles.card}>
        <CardHeader header={<Text weight="semibold">Input Parameters</Text>} />
        <div style={{ padding: '16px' }}>
          <Field label="Loss Amount" required>
            <Input
              type="number"
              value={lossAmount}
              onChange={(_, data) => setLossAmount(data.value)}
            />
          </Field>

          <Field label="Current Account Balance" required>
            <Input
              type="number"
              value={currentAccountBalance}
              onChange={(_, data) => setCurrentAccountBalance(data.value)}
            />
          </Field>

          <Field label="Win Rate (%)" required>
            <Input
              type="number"
              value={winRate}
              onChange={(_, data) => setWinRate(data.value)}
            />
          </Field>

          <Field label="Average Win" required>
            <Input
              type="number"
              value={averageWin}
              onChange={(_, data) => setAverageWin(data.value)}
            />
          </Field>

          <Field label="Average Loss" required>
            <Input
              type="number"
              value={averageLoss}
              onChange={(_, data) => setAverageLoss(data.value)}
            />
          </Field>

          <Field label="Currency">
            <Input
              value={currency}
              onChange={(_, data) => setCurrency(data.value)}
              style={{ width: '150px' }}
            />
          </Field>

          <Button
            appearance="primary"
            onClick={handleCalculate}
            disabled={loading}
            style={{ marginTop: '16px' }}
          >
            {loading ? 'Calculating...' : 'Calculate Recovery Plan'}
          </Button>

          {error && (
            <MessageBar intent={error.includes('Warning') ? 'warning' : 'error'} style={{ marginTop: '16px' }}>
              <MessageBarBody>{error}</MessageBarBody>
            </MessageBar>
          )}

          {result && (
            <div className={styles.resultCard} style={{ marginTop: '16px' }}>
              <Text as="h3" weight="semibold">
                Results:
              </Text>
              <Text>
                Loss Percentage: {result.lossPercentage.toFixed(2)}%
              </Text>
              <br />
              <Text>
                Recovery % Needed: {result.recoveryPercentNeeded.toFixed(2)}%
              </Text>
              <br />
              <Text>
                Expectancy per Trade: {result.currency}{result.expectancyPerTrade.toFixed(2)}
              </Text>
              <br />

              {result.tradesToRecover !== null ? (
                <Text>
                  Trades to Recover: {result.tradesToRecover.toFixed(1)} trades (at current stats)
                </Text>
              ) : (
                <Text style={{ color: tokens.colorPaletteRedForeground1 }}>
                  Negative Expectancy! Cannot recover
                </Text>
              )}

              <br />
              <Text>
                Consecutive Wins Needed: {result.consecutiveWinsNeeded.toFixed(1)}
              </Text>
              <br />
              <Text>
                Probability: {result.probability.toFixed(4)}%
              </Text>
            </div>
          )}
        </div>
      </Card>
    </div>
  );
};

export default LossRecoveryCalculator;
```

### 5.6 Create Calculator/CalculatorTabs.tsx
Create file: `src/components/Calculator/CalculatorTabs.tsx`

```typescript
import React, { useState } from 'react';
import { TabList, Tab, SelectTabEvent, SelectTabData } from '@fluentui/react-components';
import ProfitLossCalculator from './ProfitLossCalculator';
import PositionSizeCalculator from './PositionSizeCalculator';
import SLTPCalculator from './SLTPCalculator';
import AverageDownCalculator from './AverageDownCalculator';
import LossRecoveryCalculator from './LossRecoveryCalculator';

const CalculatorTabs: React.FC = () => {
  const [value, setValue] = useState('profitloss');

  const onTabSelect = (event: SelectTabEvent, data: SelectTabData) => {
    setValue(data.value as string);
  };

  return (
    <div>
      <TabList selectedValue={value} onTabSelect={onTabSelect}>
        <Tab value="profitloss">Profit/Loss Calculator</Tab>
        <Tab value="positionsize">Position Size Calculator</Tab>
        <Tab value="sltp">SL/TP Calculator</Tab>
        <Tab value="averagedown">Average Down Calculator</Tab>
        <Tab value="lossrecovery">Loss Recovery Calculator</Tab>
      </TabList>

      <div style={{ marginTop: '16px' }}>
        {value === 'profitloss' && <ProfitLossCalculator />}
        {value === 'positionsize' && <PositionSizeCalculator />}
        {value === 'sltp' && <SLTPCalculator />}
        {value === 'averagedown' && <AverageDownCalculator />}
        {value === 'lossrecovery' && <LossRecoveryCalculator />}
      </div>
    </div>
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
import { FluentProvider, webLightTheme } from '@fluentui/react-components';
import { TabList, Tab, SelectTabEvent, SelectTabData } from '@fluentui/react-components';
import { makeStyles, tokens } from '@fluentui/react-components';
import CalculatorTabs from './components/Calculator/CalculatorTabs';

const useStyles = makeStyles({
  app: {
    minHeight: '100vh',
    backgroundColor: tokens.colorNeutralBackground1,
  },
  content: {
    padding: tokens.spacingVerticalXXL,
  },
});

function App() {
  const styles = useStyles();
  const [value, setValue] = useState('portfolio');

  const onTabSelect = (event: SelectTabEvent, data: SelectTabData) => {
    setValue(data.value as string);
  };

  return (
    <FluentProvider theme={webLightTheme}>
      <div className={styles.app}>
        <TabList selectedValue={value} onTabSelect={onTabSelect} size="large">
          <Tab value="portfolio">Portfolio Viewer</Tab>
          <Tab value="calculator">Position Calculator</Tab>
          <Tab value="reader">Stock Reader</Tab>
        </TabList>

        <div className={styles.content}>
          {value === 'portfolio' && (
            <div style={{ textAlign: 'center', padding: '48px' }}>
              Portfolio Viewer - Coming Soon
            </div>
          )}
          {value === 'calculator' && <CalculatorTabs />}
          {value === 'reader' && (
            <div style={{ textAlign: 'center', padding: '48px' }}>
              Stock Reader - Coming Soon
            </div>
          )}
        </div>
      </div>
    </FluentProvider>
  );
}

export default App;
```

### 6.2 Update index.css (Optional)
Update `src/index.css` for basic styling:

```css
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

code {
  font-family: source-code-pro, Menlo, Monaco, Consolas, 'Courier New',
    monospace;
}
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

## Key Differences: Fluent UI vs Material-UI

### Components Used:
- `Button` instead of `Button`
- `Input` instead of `TextField`
- `RadioGroup` + `Radio` instead of `RadioGroup` + `FormControlLabel` + `Radio`
- `MessageBar` + `MessageBarBody` instead of `Alert`
- `Card` + `CardHeader` instead of `Paper`
- `TabList` + `Tab` instead of `Tabs` + `Tab`
- `Text` instead of `Typography`
- `Field` for form field labels
- `FluentProvider` + `webLightTheme` for theming
- `makeStyles` + `tokens` for styling (similar to Material-UI)

### Styling:
- Uses Fluent UI design tokens (`tokens.spacingVerticalXL`, etc.)
- Uses `makeStyles` hook (similar to Material-UI)
- Microsoft Fluent Design System styling

---

## Checklist

- [ ] Created React app with TypeScript
- [ ] Installed Fluent UI dependencies
- [ ] Created folder structure
- [ ] Created type definitions
- [ ] Created API service layer
- [ ] Created all 5 calculator components with Fluent UI
- [ ] Created CalculatorTabs component
- [ ] Updated App.tsx with FluentProvider
- [ ] Tested all calculators
- [ ] Verified API connection

---

## Troubleshooting

### Fluent UI Installation Issues
- Make sure you're using `@fluentui/react-components` (not `@fluentui/react`)
- Check Node.js version (should be 16+)

### Styling Issues
- Fluent UI uses design tokens - check `tokens` import
- Use `makeStyles` for custom styling
- Check Fluent UI documentation for component APIs

### API Connection Error
- Check backend is running on `http://localhost:5036`
- Update `baseURL` in `services/api.ts` if using different port
- Check browser console for errors

---

## Fluent UI Resources

- [Fluent UI React Components](https://react.fluentui.dev/)
- [Fluent UI Design Tokens](https://react.fluentui.dev/?path=/docs/theme-design-tokens--page)
- [Fluent UI Components Storybook](https://react.fluentui.dev/)

