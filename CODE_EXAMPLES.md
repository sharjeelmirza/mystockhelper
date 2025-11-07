# Code Examples for Conversion

## Backend Examples (.NET/C#)

### Example 1: Calculator Service (Profit/Loss)
```csharp
// Services/CalculatorService.cs
public class CalculatorService
{
    public ProfitLossResponse CalculateProfitLoss(ProfitLossRequest request)
    {
        decimal pl;
        decimal plPercent;
        
        if (request.PositionType == "Long")
        {
            pl = (request.ExitPrice - request.EntryPrice) * request.Shares;
            plPercent = ((request.ExitPrice - request.EntryPrice) / request.EntryPrice) * 100;
        }
        else // Short
        {
            pl = (request.EntryPrice - request.ExitPrice) * request.Shares;
            plPercent = ((request.EntryPrice - request.ExitPrice) / request.EntryPrice) * 100;
        }
        
        return new ProfitLossResponse
        {
            ProfitLoss = pl,
            ProfitLossPercent = plPercent,
            Type = pl > 0 ? "Profit" : pl < 0 ? "Loss" : "Breakeven"
        };
    }
}
```

### Example 2: API Controller
```csharp
// Controllers/CalculatorController.cs
[ApiController]
[Route("api/[controller]")]
public class CalculatorController : ControllerBase
{
    private readonly CalculatorService _calculatorService;
    
    public CalculatorController(CalculatorService calculatorService)
    {
        _calculatorService = calculatorService;
    }
    
    [HttpPost("profitloss")]
    public IActionResult CalculateProfitLoss([FromBody] ProfitLossRequest request)
    {
        try
        {
            var result = _calculatorService.CalculateProfitLoss(request);
            return Ok(result);
        }
        catch (Exception ex)
        {
            return BadRequest(new { error = ex.Message });
        }
    }
}
```

### Example 3: Alpha Vantage Service
```csharp
// Services/AlphaVantageService.cs
public class AlphaVantageService
{
    private readonly IHttpClientFactory _httpClientFactory;
    private readonly string _apiKey;
    
    public async Task<List<StockBar>> FetchData(string symbol, string interval, int lookbackDays)
    {
        var client = _httpClientFactory.CreateClient();
        var url = $"https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY&symbol={symbol}&interval={interval}&apikey={_apiKey}&datatype=csv";
        
        var response = await client.GetAsync(url);
        var csv = await response.Content.ReadAsStringAsync();
        
        // Parse CSV (use CsvHelper library)
        using var reader = new StringReader(csv);
        using var csvReader = new CsvReader(reader, CultureInfo.InvariantCulture);
        
        var bars = new List<StockBar>();
        var records = csvReader.GetRecords<StockBar>();
        
        var cutoffDate = DateTime.UtcNow.AddDays(-lookbackDays);
        foreach (var record in records)
        {
            if (record.Timestamp >= cutoffDate)
                bars.Add(record);
        }
        
        return bars.OrderBy(b => b.Timestamp).ToList();
    }
}
```

### Example 4: IBKR Service (Using REST API Approach)
```csharp
// Services/IBKRService.cs
// Note: IB Gateway REST API or use IB API wrapper
public class IBKRService
{
    // Option 1: If using IB Gateway REST API
    public async Task<PortfolioResponse> GetPortfolio()
    {
        // IB Gateway REST API endpoint
        var client = new HttpClient();
        var response = await client.GetAsync("http://localhost:5000/v1/api/portfolio/accounts");
        // Parse response...
    }
    
    // Option 2: Use IB API C# wrapper (requires research)
    // This would involve using a library like IBApi or similar
}
```

---

## Frontend Examples (React/TypeScript)

### Example 1: API Service
```typescript
// src/services/api.ts
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

export default api;
```

### Example 2: Calculator Service
```typescript
// src/services/calculatorService.ts
import api from './api';

export interface ProfitLossRequest {
  positionType: 'Long' | 'Short';
  entryPrice: number;
  exitPrice: number;
  shares: number;
}

export interface ProfitLossResponse {
  profitLoss: number;
  profitLossPercent: number;
  type: string;
}

export const calculatorService = {
  calculateProfitLoss: async (request: ProfitLossRequest): Promise<ProfitLossResponse> => {
    const response = await api.post<ProfitLossResponse>('/calculator/profitloss', request);
    return response.data;
  },
};
```

### Example 3: React Component (Profit/Loss Calculator)
```typescript
// src/components/Calculator/ProfitLossCalculator.tsx
import React, { useState } from 'react';
import { Button, TextField, RadioGroup, FormControlLabel, Radio, Box } from '@mui/material';
import { calculatorService } from '../../services/calculatorService';

const ProfitLossCalculator: React.FC = () => {
  const [positionType, setPositionType] = useState<'Long' | 'Short'>('Long');
  const [entryPrice, setEntryPrice] = useState('');
  const [exitPrice, setExitPrice] = useState('');
  const [shares, setShares] = useState('');
  const [result, setResult] = useState<any>(null);
  const [currency, setCurrency] = useState('$');

  const handleCalculate = async () => {
    try {
      const response = await calculatorService.calculateProfitLoss({
        positionType,
        entryPrice: parseFloat(entryPrice),
        exitPrice: parseFloat(exitPrice),
        shares: parseFloat(shares),
      });
      setResult(response);
    } catch (error) {
      console.error('Calculation error:', error);
    }
  };

  return (
    <Box sx={{ p: 3 }}>
      <h2>Profit/Loss Calculator</h2>
      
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
      
      <Button variant="contained" onClick={handleCalculate} sx={{ mt: 2 }}>
        Calculate P/L
      </Button>
      
      {result && (
        <Box sx={{ mt: 3, p: 2, bgcolor: 'background.paper', border: 1 }}>
          <p>P/L: {currency}{result.profitLoss.toFixed(2)}</p>
          <p>P/L %: {result.profitLossPercent.toFixed(2)}%</p>
          <p>Type: {result.type}</p>
        </Box>
      )}
    </Box>
  );
};

export default ProfitLossCalculator;
```

### Example 4: Main App with Tabs
```typescript
// src/App.tsx
import React, { useState } from 'react';
import { Tabs, Tab, Box } from '@mui/material';
import PortfolioViewer from './components/Portfolio/PortfolioViewer';
import CalculatorTabs from './components/Calculator/CalculatorTabs';
import StockReader from './components/Reader/StockReader';

function App() {
  const [currentTab, setCurrentTab] = useState(0);

  return (
    <Box sx={{ width: '100%' }}>
      <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
        <Tabs value={currentTab} onChange={(e, newValue) => setCurrentTab(newValue)}>
          <Tab label="Portfolio Viewer" />
          <Tab label="Position Calculator" />
          <Tab label="Stock Reader" />
        </Tabs>
      </Box>
      
      <Box sx={{ p: 3 }}>
        {currentTab === 0 && <PortfolioViewer />}
        {currentTab === 1 && <CalculatorTabs />}
        {currentTab === 2 && <StockReader />}
      </Box>
    </Box>
  );
}

export default App;
```

### Example 5: Portfolio Table (Using DataGrid)
```typescript
// src/components/Portfolio/PositionTable.tsx
import { DataGrid, GridColDef } from '@mui/x-data-grid';
import { Position } from '../../services/portfolioService';

interface PositionTableProps {
  positions: Position[];
}

const columns: GridColDef[] = [
  { field: 'symbol', headerName: 'Symbol', width: 100 },
  { field: 'shares', headerName: 'Shares', width: 100 },
  { field: 'avgCost', headerName: 'Avg Cost', width: 120 },
  { field: 'marketPrice', headerName: 'Market Price', width: 120 },
  { field: 'marketValue', headerName: 'Market Value', width: 130 },
  { field: 'unrealizedPL', headerName: 'Unrealized P&L', width: 130 },
  { field: 'unrealizedPLPercent', headerName: 'Unrealized P&L %', width: 130 },
];

const PositionTable: React.FC<PositionTableProps> = ({ positions }) => {
  return (
    <div style={{ height: 400, width: '100%' }}>
      <DataGrid
        rows={positions}
        columns={columns}
        getRowId={(row) => row.symbol}
        getRowClassName={(params) => {
          const pct = params.row.unrealizedPLPercent;
          if (pct < -15) return 'loss-large';
          if (pct < -5) return 'loss-normal';
          if (pct > 15) return 'profit-large';
          if (pct > 5) return 'profit-normal';
          return '';
        }}
      />
    </div>
  );
};

export default PositionTable;
```

---

## IBKR Integration Options

### Option 1: IB Gateway REST API (Easiest)
If IB Gateway supports REST API, use HTTP calls:
```csharp
var client = new HttpClient();
var response = await client.GetAsync("http://localhost:5000/v1/api/portfolio/accounts");
```

### Option 2: Keep Python Service (Hybrid Approach)
Keep a Python microservice for IBKR:
```csharp
// Call Python service via HTTP
var response = await httpClient.PostAsync("http://localhost:8000/api/portfolio", content);
```

### Option 3: IB API C# Wrapper
Research and use a C# wrapper library for IB API (requires more setup)

---

## Data Models Examples

### Backend Models
```csharp
// Models/Position.cs
public class Position
{
    public string Symbol { get; set; }
    public int Shares { get; set; }
    public decimal AvgCost { get; set; }
    public decimal MarketPrice { get; set; }
    public decimal MarketValue { get; set; }
    public decimal UnrealizedPL { get; set; }
    public decimal UnrealizedPLPercent { get; set; }
}

// Models/ProfitLossRequest.cs
public class ProfitLossRequest
{
    public string PositionType { get; set; } // "Long" or "Short"
    public decimal EntryPrice { get; set; }
    public decimal ExitPrice { get; set; }
    public decimal Shares { get; set; }
}
```

### Frontend Types
```typescript
// src/types/portfolio.ts
export interface Position {
  symbol: string;
  shares: number;
  avgCost: number;
  marketPrice: number;
  marketValue: number;
  unrealizedPL: number;
  unrealizedPLPercent: number;
}

export interface ProfitLossRequest {
  positionType: 'Long' | 'Short';
  entryPrice: number;
  exitPrice: number;
  shares: number;
}
```

---

## Configuration Examples

### Backend appsettings.json
```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Information"
    }
  },
  "AllowedHosts": "*",
  "IBKR": {
    "Host": "127.0.0.1",
    "Port": 7497,
    "ClientId": 1
  },
  "AlphaVantage": {
    "ApiKey": "YOUR_API_KEY"
  },
  "Portfolio": {
    "ThresholdNormalPct": 5.0,
    "ThresholdLargePct": 15.0,
    "BuyingPowerMultiplier": 4.0
  }
}
```

### Frontend config.ts
```typescript
export const config = {
  apiUrl: process.env.REACT_APP_API_URL || 'http://localhost:5000/api',
  defaultCurrency: '$',
  defaultRiskPercent: 2,
};
```


