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