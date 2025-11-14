import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { BarData, StockDataResponse, StockDataRequest, HourlyStats, TreeNode } from '../../types'; // ← import here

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
  Combobox,
  Option,
  Table,
  TableHeader,
  TableRow,
  TableHeaderCell,
  TableBody,
  TableCell,
  TableCellLayout,
  Tree,
  TreeItem,
  TreeItemLayout,
  TreeItemValue,
  Spinner,
  Label,
  SearchBox,
} from '@fluentui/react-components';
import { saveAs } from 'file-saver';
import * as XLSX from 'xlsx';

// ------------------------------------------------------------------
// SERVICE (replace with real backend later)
// ------------------------------------------------------------------
const calculatorService = {
  async fetchStockData(req: StockDataRequest): Promise<StockDataResponse> {
    // MOCK DATA — replace with real API
    console.log('Fetching:', req);
    await new Promise(r => setTimeout(r, 1000));

    const mockBars = Array.from({ length: 100 }, (_, i) => ({
      timestamp: new Date(Date.now() - i * 60 * 1000).toISOString(),
      open: 100 + Math.random() * 10,
      high: 105 + Math.random() * 10,
      low: 95 + Math.random() * 10,
      close: 100 + Math.random() * 10,
      volume: Math.floor(Math.random() * 1_000_000),
    }));

    const summary = {
      symbol: req.symbol,
      start: mockBars[mockBars.length - 1].timestamp.split('T')[0],
      end: mockBars[0].timestamp.split('T')[0],
      days: 7,
      totalBars: mockBars.length,
      highest: Math.max(...mockBars.map(b => b.high)),
      highDate: mockBars.find(b => b.high === Math.max(...mockBars.map(x => x.high)))?.timestamp.split('T')[0] || '',
      lowest: Math.min(...mockBars.map(b => b.low)),
      lowDate: mockBars.find(b => b.low === Math.min(...mockBars.map(x => x.low)))?.timestamp.split('T')[0] || '',
      range: 0,
      totalVolume: mockBars.reduce((s, b) => s + b.volume, 0),
    };
    summary.range = summary.highest - summary.lowest;

    const hourly = Array.from({ length: 24 }, (_, h) => ({
      time: `${h.toString().padStart(2, '0')}:00`,
      avgClose: 100 + Math.random() * 5,
      avgVolume: Math.floor(Math.random() * 500_000),
      highCount: Math.random() > 0.9 ? 1 : 0,
      lowCount: Math.random() > 0.9 ? 1 : 0,
      isExtended: h < 9 || h >= 16,
      isMaxAvg: false,
      isMinAvg: false,
    }));

    const maxAvg = Math.max(...hourly.map(h => h.avgClose));
    const minAvg = Math.min(...hourly.map(h => h.avgClose));
    hourly.forEach(h => {
      if (Math.abs(h.avgClose - maxAvg) < 1e-6) h.isMaxAvg = true;
      if (Math.abs(h.avgClose - minAvg) < 1e-6) h.isMinAvg = true;
    });

    return { rawData: mockBars, hourlyAnalysis: hourly, summary };
  },

  async exportToExcel(data: any): Promise<void> {
    const wb = XLSX.utils.book_new();

    // Raw Data
    const rawWS = XLSX.utils.json_to_sheet(data.rawData.map((r: any) => ({
      Timestamp: new Date(r.timestamp).toLocaleString(),
      Open: r.open.toFixed(2),
      High: r.high.toFixed(2),
      Low: r.low.toFixed(2),
      Close: r.close.toFixed(2),
      Volume: r.volume,
    })));
    XLSX.utils.book_append_sheet(wb, rawWS, 'Raw Data');

    // Hourly Analysis
    const hourlyWS = XLSX.utils.json_to_sheet(data.hourlyAnalysis.map((h: any) => ({
      Hour: h.time,
      'Avg Close': h.avgClose?.toFixed(2) || '',
      'Avg Volume': h.avgVolume,
      'High Count': h.highCount,
      'Low Count': h.lowCount,
    })));
    XLSX.utils.book_append_sheet(wb, hourlyWS, 'Hourly Analysis');

    const excelBuffer = XLSX.write(wb, { bookType: 'xlsx', type: 'array' });
    const blob = new Blob([excelBuffer], { type: 'application/octet-stream' });
    saveAs(blob, `${data.summary.symbol}_dashboard_${new Date().toISOString().split('T')[0]}.xlsx`);
  },
};

// ------------------------------------------------------------------
// COMPONENT
// ------------------------------------------------------------------
const useStyles = makeStyles({
  container: { padding: tokens.spacingVerticalXL },
  card: { marginTop: tokens.spacingVerticalL },
  controlsGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
    gap: '12px',
    marginBottom: '16px',
  },
  statsGrid: {
    display: 'grid',
    gridTemplateColumns: '1fr 1fr',
    gap: '12px',
    marginTop: '16px',
  },
  treeContainer: {
    border: `1px solid ${tokens.colorNeutralStroke1}`,
    borderRadius: tokens.borderRadiusMedium,
    maxHeight: '400px',
    overflow: 'auto',
    marginTop: '12px',
    padding: '8px',
  },
  tableContainer: {
    marginTop: '16px',
    border: `1px solid ${tokens.colorNeutralStroke1}`,
    borderRadius: tokens.borderRadiusMedium,
  },
  searchBox: { marginBottom: '12px' },
});

const ReaderTab: React.FC = () => {
  const styles = useStyles();

  // === INPUTS ===
  const [symbol, setSymbol] = useState('');
  const [source, setSource] = useState<'Alpha Vantage' | 'Yahoo Finance' | 'IBKR'>('Alpha Vantage');
  const [apiKey, setApiKey] = useState('');
  const [interval, setInterval] = useState('60min');
  const [timezone, setTimezone] = useState('New York');
  const [lookback, setLookback] = useState('7');
  const [ibHost, setIbHost] = useState('127.0.0.1');
  const [ibPort, setIbPort] = useState('7497');
  const [ibClient, setIbClient] = useState('1');

  // === RESULTS ===
  const [treeData, setTreeData] = useState<TreeNode[]>([]);
  const [hourlyStats, setHourlyStats] = useState<HourlyStats[]>([]);
  const [stats, setStats] = useState<any>({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [stocks, setStocks] = useState<string[]>([]);
  const [openItems, setOpenItems] = useState<string[]>([]);
  const [searchQuery, setSearchQuery] = useState('');

  // Load config
  useEffect(() => {
    const config = localStorage.getItem('stockDashboardConfig');
    if (config) {
      const parsed = JSON.parse(config);
      setSymbol(parsed.stocks?.[parsed.stocks.length - 1] || '');
      setSource(parsed.source || 'Alpha Vantage');
      setApiKey(parsed.av_api || '');
      setInterval(parsed.interval || '60min');
      setTimezone(parsed.timezone || 'New York');
      setLookback(String(parsed.lookback || '7'));
      setIbHost(parsed.ib_host || '127.0.0.1');
      setIbPort(String(parsed.ib_port || 7497));
      setIbClient(String(parsed.ib_client || 1));
      setStocks(parsed.stocks || []);
    }
  }, []);

  const saveConfig = useCallback(() => {
    const config = {
      interval,
      timezone,
      stocks: symbol ? Array.from(new Set([...stocks, symbol.toUpperCase()])) : stocks,
      lookback: parseInt(lookback) || 7,
      av_api: apiKey,
      ib_host: ibHost,
      ib_port: parseInt(ibPort) || 7497,
      ib_client: parseInt(ibClient) || 1,
      source,
    };
    localStorage.setItem('stockDashboardConfig', JSON.stringify(config));
  }, [interval, timezone, symbol, lookback, apiKey, ibHost, ibPort, ibClient, source, stocks]);

  const handleFetch = async () => {
    setError('');
    setTreeData([]);
    setHourlyStats([]);
    setStats({});
    setOpenItems([]);

    if (!symbol.trim()) {
      setError('Enter a symbol');
      return;
    }

    const lookbackNum = parseInt(lookback);
    if (isNaN(lookbackNum) || lookbackNum <= 0) {
      setError('Lookback days must be a positive number');
      return;
    }

    saveConfig();

    try {
      setLoading(true);

      const request: StockDataRequest = {
        symbol: symbol.toUpperCase(),
        source,
        interval,
        lookback: lookbackNum,
        timezone,
        apiKey: source === 'Alpha Vantage' ? apiKey : undefined,
        ibHost: source === 'IBKR' ? ibHost : undefined,
        ibPort: source === 'IBKR' ? parseInt(ibPort) || 7497 : undefined,
        ibClient: source === 'IBKR' ? parseInt(ibClient) || 1 : undefined,
      };

      const response: StockDataResponse = await calculatorService.fetchStockData(request);

      const tree = buildTree(response.rawData, timezone);
      setTreeData(tree);

      const dayIds = tree.map(n => n.id);
      setOpenItems(dayIds);

      setHourlyStats(response.hourlyAnalysis);
      setStats(response.summary);

      if (!stocks.includes(symbol.toUpperCase())) {
        setStocks(prev => Array.from(new Set([...prev, symbol.toUpperCase()])));
      }
    } catch (err: any) {
      setError(err.message || 'Failed to fetch data');
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async () => {
    if (!treeData.length || !hourlyStats.length) {
      setError('Fetch data first');
      return;
    }

    try {
      await calculatorService.exportToExcel({
        rawData: treeData.flatMap(day =>
          day.children?.map(bar => ({
            timestamp: bar.id,
            open: parseFloat(bar.label.split('O:')[1]?.split(' ')[0] || '0'),
            high: parseFloat(bar.label.split('H:')[1]?.split(' ')[0] || '0'),
            low: parseFloat(bar.label.split('L:')[1]?.split(' ')[0] || '0'),
            close: parseFloat(bar.label.split('C:')[1]?.split(' ')[0] || '0'),
            volume: parseInt(bar.label.split('V:')[1]?.split(' ')[0].replace(/[BMK]/g, '') || '0') * 
                    (bar.label.includes('B') ? 1e9 : bar.label.includes('M') ? 1e6 : bar.label.includes('K') ? 1e3 : 1),
          })) || []
        ),
        hourlyAnalysis: hourlyStats,
        summary: stats,
      });
    } catch (err: any) {
      setError(err.message || 'Export failed');
    }
  };

  // === TREE BUILDER ===
  const buildTree = (df: BarData[], tz: string): TreeNode[] => {
    if (!df.length) return [];
  
    // daily high / low lookup
    const dailyHighs: Record<string, number> = {};
    const dailyLows: Record<string, number> = {};
  
    df.forEach(row => {
      const date = new Date(row.timestamp).toLocaleDateString('en-CA');
      dailyHighs[date] = Math.max(dailyHighs[date] ?? 0, row.high);
      dailyLows[date] = Math.min(dailyLows[date] ?? Infinity, row.low);
    });
  
    // group bars by date
    const grouped = df.reduce((acc, row) => {
      const date = new Date(row.timestamp).toLocaleDateString('en-CA');
      if (!acc[date]) acc[date] = [];
      acc[date].push(row);
      return acc;
    }, {} as Record<string, BarData[]>);
  
    const nodes: TreeNode[] = [];
  
    Object.keys(grouped)
      .sort((a, b) => b.localeCompare(a))               // newest day first
      .forEach(date => {
        // ---- sort bars newest → oldest inside the day ----
        const dayBars = grouped[date].sort(
          (a: BarData, b: BarData) =>
            new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime()
        );
  
        // ---- OHLCV for the whole day (header) ----
        const o = dayBars[dayBars.length - 1].open;
        const h = Math.max(...dayBars.map(r => r.high));
        const l = Math.min(...dayBars.map(r => r.low));
        const c = dayBars[0].close;
        const v = dayBars.reduce((s, r) => s + r.volume, 0);
  
        const dayId = `day-${date}`;
  
        nodes.push({
          id: dayId,
          label: `${date} | O:${o.toFixed(2)} H:${h.toFixed(2)} L:${l.toFixed(2)} C:${c.toFixed(2)} V:${formatVolume(v)}`,
          isDayHeader: true,
          children: dayBars.map((r, i) => {
            const ts = new Date(r.timestamp);
            const local = convertTimezone(ts, tz);
            const timeStr = local.toLocaleTimeString('en-US', {
              hour: '2-digit',
              minute: '2-digit',
            });
  
            const isHigh = Math.abs(r.high - dailyHighs[date]) < 1e-6;
            const isLow = Math.abs(r.low - dailyLows[date]) < 1e-6;
  
            return {
              id: `${dayId}-bar-${i}`,
              label: `${timeStr} | O:${r.open.toFixed(2)} H:${r.high.toFixed(2)} L:${r.low.toFixed(2)} C:${r.close.toFixed(2)} V:${formatVolume(r.volume)}`,
              isHigh,
              isLow,
            };
          }),
        });
      });
  
    return nodes;
  };

  const formatVolume = (vol: number): string => {
    if (!vol) return '';
    if (vol >= 1e9) return `${(vol / 1e9).toFixed(2)}B`;
    if (vol >= 1e6) return `${(vol / 1e6).toFixed(2)}M`;
    if (vol >= 1e3) return `${(vol / 1e3).toFixed(2)}K`;
    return `${vol}`;
  };

  const convertTimezone = (date: Date, tz: string): Date => {
    const map: Record<string, string> = {
      'New York': 'America/New_York',
      'Qatar': 'Asia/Qatar',
      'UTC': 'UTC',
    };
    return new Date(date.toLocaleString('en-US', { timeZone: map[tz] || 'UTC' }));
  };

  // === FILTERED TREE ===
  const filteredTree = useMemo(() => {
    if (!searchQuery.trim()) return treeData;

    const query = searchQuery.toLowerCase();

    const filterNode = (node: TreeNode): TreeNode | null => {
      const matchesLabel = node.label.toLowerCase().includes(query);
      const filteredChildren = node.children
        ?.map(filterNode)
        .filter((n): n is TreeNode => n !== null);

      if (matchesLabel || (filteredChildren && filteredChildren.length > 0)) {
        return {
          ...node,
          children: filteredChildren,
        };
      }
      return null;
    };

    return treeData.map(filterNode).filter((n): n is TreeNode => n !== null);
  }, [treeData, searchQuery]);

  const renderTree = (nodes: TreeNode[]) => (
    <Tree
      aria-label="Stock Data"
      openItems={openItems}
      onOpenChange={(_, data) => {
        setOpenItems(Array.from(data.openItems as Set<string>));
      }}
    >
      {nodes.map(node => (
        <TreeItem
          key={node.id}
          itemID={node.id}
          itemType={node.children && node.children.length > 0 ? 'branch' : 'leaf'}   // ← FIXED
        >
          <TreeItemLayout
            style={{
              backgroundColor:
                node.isDayHeader ? '#FFD700' :
                node.isHigh ? '#90EE90' :
                node.isLow ? '#FFB6C1' :
                undefined,
              fontWeight: node.isDayHeader ? 'bold' : 'normal',
            }}
          >
            {node.label}
          </TreeItemLayout>
  
          {node.children && node.children.length > 0 && (
            <Tree>{renderTree(node.children)}</Tree>
          )}
        </TreeItem>
      ))}
    </Tree>
  );

  return (
    <div className={styles.container}>
      <Text as="h2" size={600} weight="semibold">
        Stock Dashboard – Tree + Hourly Analysis
      </Text>

      <Card className={styles.card}>
        <CardHeader header={<Text weight="semibold">Controls</Text>} />
        <div style={{ padding: '16px' }}>
          <div className={styles.controlsGrid}>
            <Field label="Symbol" required>
              <Combobox
                freeform
                value={symbol}
                onOptionSelect={(_, data) => setSymbol(data.optionValue || '')}
                onChange={e => setSymbol(e.target.value)}
              >
                {stocks.map(s => (
                  <Option key={s} value={s}>{s}</Option>
                ))}
              </Combobox>
            </Field>

            <Field label="Source" required>
              <Combobox value={source} onOptionSelect={(_, d) => setSource(d.optionValue as any)}>
                {['Alpha Vantage', 'Yahoo Finance', 'IBKR'].map(s => (
                  <Option key={s}>{s}</Option>
                ))}
              </Combobox>
            </Field>

            {source === 'Alpha Vantage' && (
              <Field label="API Key (AV)">
                <Input value={apiKey} onChange={(_, d) => setApiKey(d.value)} />
              </Field>
            )}

            <Field label="Interval" required>
              <Combobox value={interval} onOptionSelect={(_, d) => setInterval(d.optionValue || '')}>
                {['1min', '5min', '15min', '30min', '60min'].map(i => (
                  <Option key={i}>{i}</Option>
                ))}
              </Combobox>
            </Field>

            <Field label="Timezone" required>
              <Combobox value={timezone} onOptionSelect={(_, d) => setTimezone(d.optionValue || '')}>
                {['UTC', 'New York', 'Qatar'].map(t => (
                  <Option key={t}>{t}</Option>
                ))}
              </Combobox>
            </Field>

            <Field label="Lookback (days)" required>
              <Combobox value={lookback} onOptionSelect={(_, d) => setLookback(d.optionValue || '')}>
                {['7', '30', '90', '180', '365'].map(d => (
                  <Option key={d}>{d}</Option>
                ))}
              </Combobox>
            </Field>

            {source === 'IBKR' && (
              <>
                <Field label="IB Host">
                  <Input value={ibHost} onChange={(_, d) => setIbHost(d.value)} />
                </Field>
                <Field label="Port">
                  <Input value={ibPort} onChange={(_, d) => setIbPort(d.value)} />
                </Field>
                <Field label="Client">
                  <Input value={ibClient} onChange={(_, d) => setIbClient(d.value)} />
                </Field>
              </>
            )}
          </div>

          <div style={{ display: 'flex', gap: '12px', marginTop: '16px' }}>
            <Button appearance="primary" onClick={handleFetch} disabled={loading}>
              {loading ? <><Spinner size="tiny" /> Fetching...</> : 'Fetch Data'}
            </Button>
            <Button onClick={handleExport} disabled={loading || !treeData.length}>
              Export Excel
            </Button>
          </div>

          {error && (
            <MessageBar intent="error" style={{ marginTop: '16px' }}>
              <MessageBarBody>{error}</MessageBarBody>
            </MessageBar>
          )}
        </div>
      </Card>

      {/* === STATISTICS === */}
      {Object.keys(stats).length > 0 && (
        <Card className={styles.card}>
          <CardHeader header={<Text weight="semibold">Statistics</Text>} />
          <div style={{ padding: '16px' }} className={styles.statsGrid}>
            <div><Label weight="semibold">Stock Name:</Label> <Text>{stats.symbol}</Text></div>
            <div><Label weight="semibold">Date Range:</Label> <Text>{stats.start} to {stats.end}</Text> <Text size={200} style={{ color: '#666' }}>({stats.days} days)</Text></div>
            <div><Label weight="semibold">Total Bars:</Label> <Text>{stats.totalBars?.toLocaleString()}</Text></div>
            <div><Label weight="semibold">Highest Price:</Label> <Text weight="semibold" style={{ color: '#006400' }}>${stats.highest?.toFixed(2)}</Text> <Text size={200} style={{ color: '#006400' }}>on {stats.highDate}</Text></div>
            <div><Label weight="semibold">Lowest Price:</Label> <Text weight="semibold" style={{ color: '#FF0000' }}>${stats.lowest?.toFixed(2)}</Text> <Text size={200} style={{ color: '#FF0000' }}>on {stats.lowDate}</Text></div>
            <div><Label weight="semibold">Price Range:</Label> <Text>${stats.range?.toFixed(2)}</Text></div>
            <div><Label weight="semibold">Total Volume:</Label> <Text>{formatVolume(stats.totalVolume)}</Text></div>
          </div>
        </Card>
      )}

      {/* === TREE WITH SEARCH === */}
      {treeData.length > 0 && (
        <Card className={styles.card}>
          <CardHeader header={<Text weight="semibold">Stock Data (Tree)</Text>} />
          <div style={{ padding: '16px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <SearchBox
                placeholder="Search by time, price, volume..."
                value={searchQuery}
                onChange={(_, d) => setSearchQuery(d.value)}
                style={{ flex: 1 }}
              />
              {searchQuery && (
                <Button appearance="subtle" size="small" onClick={() => setSearchQuery('')}>
                  Clear
                </Button>
              )}
            </div>
            <div className={styles.treeContainer}>
              {renderTree(filteredTree)}
            </div>
          </div>
        </Card>
      )}

      {/* === HOURLY TABLE === */}
      {hourlyStats.length > 0 && (
        <Card className={styles.card}>
          <CardHeader header={<Text weight="semibold">Hourly Analysis Table</Text>} />
          <div className={styles.tableContainer}>
            <Table>
              <TableHeader>
                <TableRow>
                  {['Hour', 'Average Close', 'Average Volume', 'High Count', 'Low Count'].map(h => (
                    <TableHeaderCell key={h} style={{ textAlign: 'center' }}>
                      <Text weight="semibold">{h}</Text>
                    </TableHeaderCell>
                  ))}
                </TableRow>
              </TableHeader>
              <TableBody>
                {hourlyStats.map((row, i) => {
                  const isMax = row.isMaxAvg;
                  const isMin = row.isMinAvg;
                  const isExt = row.isExtended;

                  return (
                    <TableRow
                      key={i}
                      style={{
                        backgroundColor:
                          isMax && isExt ? '#006400' :
                          isMin && isExt ? '#FF0000' :
                          isMax ? '#006400' :
                          isMin ? '#FF0000' :
                          isExt ? '#d9d9d9' : undefined,
                        color: (isMax || isMin) && !isExt ? 'white' : undefined,
                        fontWeight: (isMax || isMin) ? 'bold' : 'normal',
                      }}
                    >
                      <TableCell><TableCellLayout>{row.time}</TableCellLayout></TableCell>
                      <TableCell><TableCellLayout>{row.avgClose !== null ? row.avgClose.toFixed(2) : ''}</TableCellLayout></TableCell>
                      <TableCell><TableCellLayout>{formatVolume(row.avgVolume)}</TableCellLayout></TableCell>
                      <TableCell><TableCellLayout>{row.highCount}</TableCellLayout></TableCell>
                      <TableCell><TableCellLayout>{row.lowCount}</TableCellLayout></TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </div>
        </Card>
      )}
    </div>
  );
};

export default ReaderTab;