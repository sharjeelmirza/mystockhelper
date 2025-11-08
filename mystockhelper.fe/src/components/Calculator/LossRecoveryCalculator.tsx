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
    backgroundColor: tokens.colorPaletteDarkOrangeBackground2 ,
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