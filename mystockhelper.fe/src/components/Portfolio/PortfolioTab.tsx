import React, { useState, useEffect, useRef, useCallback } from 'react';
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
  Table,
  TableHeader,
  TableRow,
  TableHeaderCell,
  TableBody,
  TableCell,
  TableCellLayout,
  PresenceBadge,
  Tooltip,
  Spinner,
} from '@fluentui/react-components';
import { CopyRegular, ArrowDownloadRegular, ArrowSyncRegular } from '@fluentui/react-icons';
import { portfolioService } from '../../services';
import { PortfolioResponse, Position, AccountSummary } from '../../types';

const useStyles = makeStyles({
  container: {
    padding: tokens.spacingVerticalXL,
  },
  infoBar: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: `${tokens.spacingVerticalM} ${tokens.spacingHorizontalL}`,
    backgroundColor: '#f0f0f0',
    borderRadius: tokens.borderRadiusMedium,
    marginBottom: tokens.spacingVerticalM,
  },
  infoLabel: {
    fontSize: '14px',
    fontWeight: tokens.fontWeightSemibold,
  },
  controlBar: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: tokens.spacingVerticalL,
  },
  inputGroup: {
    display: 'flex',
    alignItems: 'center',
    gap: tokens.spacingHorizontalM,
  },
  tableCard: {
    marginTop: tokens.spacingVerticalL,
  },
  table: {
    width: '100%',
  },
  cellCenter: {
    textAlign: 'center',
  },
  cellRight: {
    textAlign: 'right',
  },
  cellBold: {
    fontWeight: tokens.fontWeightSemibold,
  },
  lossLarge: { backgroundColor: '#ff8a80' },
  lossNormal: { backgroundColor: '#ffcccc' },
  profitLarge: { backgroundColor: '#bdbdbd' },
  profitNormal: { backgroundColor: '#e0e0e0' },
  even: { backgroundColor: '#e6f3ff' },
  odd: { backgroundColor: '#ffffff' },
  done: { color: '#757575' },
  na: { color: '#9e9e9e' },
  buyInput: {
    width: '80px',
    textAlign: 'center',
  },
  resultLabel: {
    fontWeight: tokens.fontWeightSemibold,
    color: tokens.colorBrandForeground1,
  },
});

interface RowData extends Position {
  buyShares: string;
  buyPrice: string;
  newAvgPrice: string;
}

export const PortfolioTab: React.FC = () => {
  const styles = useStyles();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [status, setStatus] = useState('Not connected');
  const [recoverPct, setRecoverPct] = useState('0');
  const [positions, setPositions] = useState<RowData[]>([]);
  const [summary, setSummary] = useState<AccountSummary | null>(null);
  const [totalAvgDownShares, setTotalAvgDownShares] = useState(0);
  const [totalAvgDownCost, setTotalAvgDownCost] = useState(0);
  const tableRef = useRef<HTMLTableElement>(null);

  const config = {
    THRESH_N: 5.0,
    THRESH_L: 15.0,
    C_LOSS_N: '#ffcccc',
    C_LOSS_L: '#ff8a80',
    C_PROFIT_N: '#e0e0e0',
    C_PROFIT_L: '#bdbdbd',
    C_EVEN: '#e6f3ff',
    C_ODD: '#ffffff',
  };

  const fetchPortfolio = async () => {
    setLoading(true);
    setError('');
    setStatus('Loading...');
    try {
      const data: PortfolioResponse = await portfolioService.fetchPortfolio();
      setSummary(data.summary);
      const enriched = data.positions.map(pos => ({
        ...pos,
        buyShares: '0',
        buyPrice: pos.marketPrice.toFixed(4),
        newAvgPrice: '',
      }));
      setPositions(enriched);
      setStatus('Loaded');
    } catch (err: any) {
      setError(err.message || 'Failed to fetch portfolio');
      setStatus('Error');
    } finally {
      setLoading(false);
    }
  };

  const calcAvgDown = (shares: number, avgCost: number, marketPrice: number, pct: number) => {
    if (pct <= 0 || marketPrice <= 0) return { extra: 'N/A', cost: 'N/A' };
    const targetAvg = avgCost * (1 - pct / 100);
    if (marketPrice >= avgCost) return { extra: 'Profit', cost: 'N/A' };
    if (marketPrice >= targetAvg) return { extra: 'Done', cost: 'N/A' };
    const extra = Math.max(0, Math.round(shares * (avgCost - targetAvg) / (targetAvg - marketPrice)));
    const cost = `$${(extra * marketPrice).toLocaleString('en-US', { minimumFractionDigits: 2 })}`;
    return { extra, cost };
  };

  const decideRowClass = (pct: number, extra: any) => {
    const classes = new Set<string>();
    if (Math.abs(pct) >= config.THRESH_L) {
      classes.add(pct < 0 ? 'lossLarge' : 'profitLarge');
    } else if (Math.abs(pct) >= config.THRESH_N) {
      classes.add(pct < 0 ? 'lossNormal' : 'profitNormal');
    }
    if (extra === 'Profit' || extra === 'Done') classes.add('done');
    if (extra === 'N/A') classes.add('na');
    return Array.from(classes);
  };

  const updateAvgDown = useCallback(() => {
    const pct = parseFloat(recoverPct) || 0;
    let totalShares = 0;
    let totalCost = 0;

    const updated = positions.map(pos => {
      const { extra, cost } = calcAvgDown(pos.shares, pos.avgCost, pos.marketPrice, pct);
      if (typeof extra === 'number') {
        totalShares += extra;
        if (cost !== 'N/A') {
          totalCost += parseFloat(cost.replace(/[$,]/g, ''));
        }
      }
      return { ...pos, avgDownShares: extra, avgDownCost: cost };
    });

    setPositions(updated);
    setTotalAvgDownShares(totalShares);
    setTotalAvgDownCost(totalCost);
    setStatus(
      totalShares
        ? `Updated: ${pct}% → ${totalShares} shares | $${totalCost.toLocaleString()}`
        : 'No avg-down needed'
    );
  }, [positions, recoverPct]);

  useEffect(() => {
    updateAvgDown();
  }, [recoverPct, updateAvgDown]);

  const handleBuyChange = (index: number, field: 'buyShares' | 'buyPrice', value: string) => {
    const updated = [...positions];
    updated[index][field] = value;

    const bs = parseFloat(value) || 0;
    const bp = parseFloat(updated[index].buyPrice) || 0;
    const shares = updated[index].shares;
    const avgCost = updated[index].avgCost;

    updated[index].newAvgPrice =
  bs > 0 && bp > 0
    ? `$${((shares * avgCost + bs * bp) / (shares + bs)).toFixed(4)}`
    : '';

    setPositions(updated);
  };

  const copySummary = () => {
    if (!summary) return;
    const text = [
      `Equity: $${summary.netLiquidation.toLocaleString()}`,
      `Cash: $${summary.totalCashValue.toLocaleString()}`,
      `Settled: $${summary.cashBalance.toLocaleString()}`,
      `Buying Power: $${summary.buyingPower.toLocaleString()}`,
      `Positions: ${positions.length}`,
      `Total P&L: ${summary.totalPnL >= 0 ? '+' : ''}${summary.totalPnL.toLocaleString()} (${summary.totalPnLPercent.toFixed(2)}%)`,
    ].join(' | ');
    navigator.clipboard.writeText(text);
    setStatus('Summary copied!');
    setTimeout(() => setStatus('Loaded'), 1500);
  };

  const exportToExcel = async () => {
    if (positions.length === 0 || !summary) {
      setError('No data to export');
      return;
    }
    try {
      const blob = await portfolioService.exportPortfolio({
        positions,
        summary,
      });
  
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `portfolio_${new Date().toISOString().slice(0, 10)}.xlsx`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err: any) {
      setError(err.message || 'Export failed');
    }
  };

  return (
    <div className={styles.container}>
      <Text as="h2" size={600} weight="semibold">
        IBKR Portfolio (Cash Account)
      </Text>

      {/* INFO BAR */}
      <div className={styles.infoBar}>
        <div style={{ display: 'flex', gap: '24px' }}>
          <Text className={styles.infoLabel}>
            Equity: {summary ? `$${summary.netLiquidation.toLocaleString()}` : '--'}
          </Text>
          <Text className={styles.infoLabel}>
            Cash: {summary ? `$${summary.totalCashValue.toLocaleString()}` : '--'}
          </Text>
          <Text className={styles.infoLabel}>
            Settled: {summary ? `$${summary.cashBalance.toLocaleString()}` : '--'}
          </Text>
          <Text className={styles.infoLabel}>
            Buying Power: {summary ? `$${summary.buyingPower.toLocaleString()}` : '--'}
          </Text>
          <Text className={styles.infoLabel}>Positions: {positions.length}</Text>
          <Text
            className={styles.infoLabel}
            style={{
              color: summary && summary.totalPnL >= 0 ? 'green' : 'red',
            }}
          >
            Total P&L:{' '}
            {summary
              ? `${summary.totalPnL >= 0 ? '+' : ''}${summary.totalPnL.toLocaleString()} (${summary.totalPnLPercent.toFixed(2)}%)`
              : '--'}
          </Text>
        </div>
        <Button appearance="primary" icon={<CopyRegular />} onClick={copySummary}>
          Copy Summary
        </Button>
      </div>

      {/* CONTROL BAR */}
      <div className={styles.controlBar}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <PresenceBadge status={loading ? 'busy' : error ? 'away' : 'available'} />
          <Text weight="medium">{status}</Text>
        </div>

        <div className={styles.inputGroup}>
          <Field label="Recover % Loss:" size="small">
            <Input
              type="number"
              value={recoverPct}
              onChange={(_, d) => setRecoverPct(d.value)}
              style={{ width: '80px' }}
            />
          </Field>
          <Button appearance="secondary" onClick={updateAvgDown}>
            Update
          </Button>
        </div>

        <div style={{ display: 'flex', gap: '8px' }}>
          <Button
            appearance="primary"
            icon={<ArrowSyncRegular />}
            onClick={fetchPortfolio}
            disabled={loading}
          >
            {loading ? 'Refreshing...' : 'Refresh'}
          </Button>
          <Button
            appearance="primary"
            icon={<ArrowDownloadRegular />}
            onClick={exportToExcel}
            disabled={loading || positions.length === 0}
          >
            Export
          </Button>
        </div>
      </div>

      {/* ERROR */}
      {error && (
        <MessageBar intent="error" style={{ marginBottom: '16px' }}>
          <MessageBarBody>{error}</MessageBarBody>
        </MessageBar>
      )}

      {/* TABLE CARD */}
      <Card className={styles.tableCard}>
        <CardHeader header={<Text weight="semibold">Positions</Text>} />
        <div style={{ padding: '16px', overflow: 'auto' }}>
          {loading && positions.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '32px' }}>
              <Spinner size="large" label="Loading portfolio..." />
            </div>
          ) : (
            <Table ref={tableRef} className={styles.table}>
              <TableHeader>
                <TableRow>
                  {[
                    'Symbol',
                    'Shares',
                    'Avg Cost',
                    'Market Price',
                    'Market Value',
                    'Unrealized P&L',
                    'Unrealized P&L %',
                    'Avg-Down Shares',
                    'Cost',
                    'Buy Shares',
                    'Buy Price',
                    'New Avg Price',
                  ].map((h, i) => (
                    <TableHeaderCell key={i} style={{ textAlign: i >= 1 ? 'center' : 'left' }}>
                      {h}
                    </TableHeaderCell>
                  ))}
                </TableRow>
              </TableHeader>
              <TableBody>
                {positions.map((pos, i) => {
                  const rowClasses = decideRowClass(pos.unrealizedPnLPercent, pos.avgDownShares);
                  const isEven = i % 2 === 0;
                  const bgClass = rowClasses.length > 0 ? '' : isEven ? 'even' : 'odd';
                  const finalClasses = [...rowClasses, bgClass].filter(Boolean);

                  return (
                    <TableRow key={i} className={finalClasses.map(c => styles[c as keyof typeof styles]).join(' ')}>
                      <TableCell>{pos.symbol}</TableCell>
                      <TableCell className={styles.cellCenter}>{pos.shares}</TableCell>
                      <TableCell className={styles.cellRight}>${pos.avgCost.toFixed(4)}</TableCell>
                      <TableCell className={styles.cellRight}>${pos.marketPrice.toFixed(4)}</TableCell>
                      <TableCell className={styles.cellRight}>${pos.marketValue.toLocaleString()}</TableCell>
                      <TableCell
                        className={styles.cellRight}
                        style={{ color: pos.unrealizedPnL >= 0 ? 'green' : 'red' }}
                      >
                        ${pos.unrealizedPnL.toLocaleString()}
                      </TableCell>
                      <TableCell
                        className={styles.cellRight}
                        style={{ color: pos.unrealizedPnLPercent >= 0 ? 'green' : 'red' }}
                      >
                        {pos.unrealizedPnLPercent >= 0 ? '+' : ''}
                        {pos.unrealizedPnLPercent.toFixed(2)}%
                      </TableCell>
                      <TableCell className={styles.cellCenter}>
                        {typeof pos.avgDownShares === 'number' ? pos.avgDownShares : pos.avgDownShares}
                      </TableCell>
                      <TableCell className={styles.cellRight}>{pos.avgDownCost}</TableCell>
                      <TableCell>
                        <Input
                          className={styles.buyInput}
                          value={pos.buyShares}
                          onChange={(_, d) => handleBuyChange(i, 'buyShares', d.value)}
                        />
                      </TableCell>
                      <TableCell>
                        <Input
                          className={styles.buyInput}
                          value={pos.buyPrice}
                          onChange={(_, d) => handleBuyChange(i, 'buyPrice', d.value)}
                        />
                      </TableCell>
                      <TableCell className={styles.cellBold}>{pos.newAvgPrice}</TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          )}
        </div>
      </Card>

      {/* AVG-DOWN SUMMARY */}
      {totalAvgDownShares > 0 && (
        <MessageBar intent="info" style={{ marginTop: '16px' }}>
          <MessageBarBody>
            <Text className={styles.resultLabel}>
              To reach -{recoverPct}% loss: Buy {totalAvgDownShares} shares for ${totalAvgDownCost.toLocaleString()}
            </Text>
          </MessageBarBody>
        </MessageBar>
      )}
    </div>
  );
};

export default PortfolioTab;