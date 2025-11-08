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