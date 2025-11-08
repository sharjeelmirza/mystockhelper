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