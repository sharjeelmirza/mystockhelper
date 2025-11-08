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