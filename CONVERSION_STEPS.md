# Conversion Steps: Python/Tkinter to React/.NET

## Step 1: Set Up .NET Backend

### 1.1 Create .NET Web API Project
```bash
# In your project root
dotnet new webapi -n MyStockHelper.API -f net8.0
cd MyStockHelper.API
```

### 1.2 Add Required NuGet Packages
```bash
dotnet add package Newtonsoft.Json
dotnet add package CsvHelper
dotnet add package EPPlus  # For Excel export
dotnet add package RestSharp  # For HTTP requests (Alpha Vantage, Yahoo Finance)
dotnet add package System.Text.Json
```

### 1.3 Project Structure
Create these folders in `MyStockHelper.API`:
```
MyStockHelper.API/
├── Controllers/
│   ├── PortfolioController.cs
│   ├── CalculatorController.cs
│   └── ReaderController.cs
├── Services/
│   ├── IBKRService.cs
│   ├── AlphaVantageService.cs
│   ├── YahooFinanceService.cs
│   └── CalculatorService.cs
├── Models/
│   ├── Portfolio.cs
│   ├── Position.cs
│   ├── CalculatorModels.cs
│   └── ReaderModels.cs
└── Program.cs
```

---

## Step 2: Create Backend Models

### 2.1 Create Models/Portfolio.cs
Define classes for:
- Position (Symbol, Shares, AvgCost, MarketPrice, etc.)
- AccountSummary (Equity, Cash, BuyingPower, etc.)
- PortfolioResponse

### 2.2 Create Models/CalculatorModels.cs
Define classes for:
- ProfitLossRequest/Response
- PositionSizeRequest/Response
- StopLossTakeProfitRequest/Response
- AverageDownRequest/Response
- LossRecoveryRequest/Response

### 2.3 Create Models/ReaderModels.cs
Define classes for:
- StockDataRequest
- StockBar (OHLCV)
- HourlyAnalysis

---

## Step 3: Implement IBKR Service (C#)

### 3.1 Research IB API for .NET
- IB API is primarily C++/Java
- Options:
  - Use Interactive Brokers API wrapper for C#
  - Use TWS/Gateway REST API
  - Use third-party library like IBController

### 3.2 Create Services/IBKRService.cs
Convert the Python `fetch_portfolio()` function:
- Connect to IB Gateway (127.0.0.1:7497)
- Get positions
- Get account summary
- Calculate buying power for cash accounts

**Note:** You may need to use IB Gateway's REST API or a C# wrapper library.

---

## Step 4: Implement Data Fetching Services

### 4.1 Create Services/AlphaVantageService.cs
Convert `fetch_alpha_vantage()`:
- HTTP GET request to Alpha Vantage API
- Parse CSV response
- Return structured data

### 4.2 Create Services/YahooFinanceService.cs
Convert `fetch_yahoo()`:
- Use yfinance alternative for .NET (or REST API)
- Options: YahooFinanceAPI NuGet package or direct HTTP calls

### 4.3 Create Services/IBKRService.cs (for Reader)
Convert `fetch_ibkr()`:
- Similar to portfolio service but for historical data

---

## Step 5: Implement Calculator Service

### 5.1 Create Services/CalculatorService.cs
Convert all calculator functions:
- `calculate_profit_loss()` → ProfitLoss method
- `calculate_position_size()` → PositionSize method
- `calculate_sl_tp()` → StopLossTakeProfit method
- `calculate_average_down()` → AverageDown method
- `calculate_loss_recovery()` → LossRecovery method

---

## Step 6: Create API Controllers

### 6.1 Create Controllers/PortfolioController.cs
```csharp
[ApiController]
[Route("api/[controller]")]
public class PortfolioController : ControllerBase
{
    // GET api/portfolio
    // POST api/portfolio/refresh
    // POST api/portfolio/export
}
```

### 6.2 Create Controllers/CalculatorController.cs
```csharp
[ApiController]
[Route("api/[controller]")]
public class CalculatorController : ControllerBase
{
    // POST api/calculator/profitloss
    // POST api/calculator/positionsize
    // POST api/calculator/sltp
    // POST api/calculator/averagedown
    // POST api/calculator/lossrecovery
}
```

### 6.3 Create Controllers/ReaderController.cs
```csharp
[ApiController]
[Route("api/[controller]")]
public class ReaderController : ControllerBase
{
    // POST api/reader/fetch
    // POST api/reader/export
}
```

---

## Step 7: Configure CORS and Settings

### 7.1 Update Program.cs
```csharp
// Add CORS
builder.Services.AddCors(options =>
{
    options.AddPolicy("AllowReactApp",
        policy => policy.WithOrigins("http://localhost:3000")
                        .AllowAnyHeader()
                        .AllowAnyMethod());
});

// Add services
builder.Services.AddScoped<IBKRService>();
builder.Services.AddScoped<AlphaVantageService>();
builder.Services.AddScoped<YahooFinanceService>();
builder.Services.AddScoped<CalculatorService>();
```

### 7.2 Create appsettings.json
```json
{
  "IBKR": {
    "Host": "127.0.0.1",
    "Port": 7497,
    "ClientId": 1
  },
  "AlphaVantage": {
    "ApiKey": ""
  },
  "Portfolio": {
    "ThresholdNormalPct": 5.0,
    "ThresholdLargePct": 15.0,
    "BuyingPowerMultiplier": 4.0
  }
}
```

---

## Step 8: Set Up React Frontend

### 8.1 Create React App
```bash
# In project root (sibling to MyStockHelper.API)
npx create-react-app my-stock-helper-frontend --template typescript
cd my-stock-helper-frontend
```

### 8.2 Install Dependencies
```bash
npm install axios
npm install @mui/material @emotion/react @emotion/styled  # Material-UI for better UI
npm install react-router-dom
npm install @mui/x-data-grid  # For tables
```

---

## Step 9: Create React Component Structure

### 9.1 Folder Structure
```
my-stock-helper-frontend/
├── src/
│   ├── components/
│   │   ├── Portfolio/
│   │   │   ├── PortfolioViewer.tsx
│   │   │   └── PositionTable.tsx
│   │   ├── Calculator/
│   │   │   ├── CalculatorTabs.tsx
│   │   │   ├── ProfitLossCalculator.tsx
│   │   │   ├── PositionSizeCalculator.tsx
│   │   │   ├── SLTPCalculator.tsx
│   │   │   ├── AverageDownCalculator.tsx
│   │   │   └── LossRecoveryCalculator.tsx
│   │   └── Reader/
│   │       ├── StockReader.tsx
│   │       └── HourlyAnalysis.tsx
│   ├── services/
│   │   ├── api.ts
│   │   ├── portfolioService.ts
│   │   ├── calculatorService.ts
│   │   └── readerService.ts
│   ├── App.tsx
│   └── index.tsx
```

---

## Step 10: Create API Service Layer

### 10.1 Create src/services/api.ts
```typescript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:5000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

export default api;
```

### 10.2 Create src/services/portfolioService.ts
```typescript
import api from './api';

export const portfolioService = {
  getPortfolio: () => api.get('/portfolio'),
  refreshPortfolio: () => api.post('/portfolio/refresh'),
  exportPortfolio: () => api.post('/portfolio/export'),
};
```

### 10.3 Create similar services for calculator and reader

---

## Step 11: Build React Components

### 11.1 Create Main App with Tabs
Convert `app.py` main window to `App.tsx`:
- Use Material-UI Tabs component
- Three tabs: Portfolio Viewer, Position Calculator, Stock Reader

### 11.2 Convert Portfolio Tab
Convert `portfolio_tab.py`:
- Table component (use DataGrid)
- Info bar with account summary
- Refresh button
- Export button
- Copy summary functionality

### 11.3 Convert Calculator Tab
Convert `calculator_tab.py`:
- Sub-tabs for each calculator
- Form inputs matching Python version
- Results display
- Settings panel (currency, default risk %)

### 11.4 Convert Reader Tab
Convert `reader_tab.py`:
- Control panel (symbol, source, interval, etc.)
- Tree view for stock data (use TreeView or custom)
- Hourly analysis table
- Statistics panel

---

## Step 12: Add Styling

### 12.1 Use Material-UI Theme
- Match the color scheme from your Python app
- Use MUI's styling system

### 12.2 Convert style.css
- Port CSS rules to MUI theme or styled components

---

## Step 13: Handle Configuration

### 13.1 Frontend Config
Create `src/config.ts`:
```typescript
export const config = {
  apiUrl: 'http://localhost:5000/api',
  defaultCurrency: '$',
  defaultRiskPercent: 2,
};
```

### 13.2 Settings Management
- Store settings in localStorage
- Or fetch from backend

---

## Step 14: Testing

### 14.1 Test Backend
```bash
cd MyStockHelper.API
dotnet run
# Test endpoints with Postman or Swagger UI
```

### 14.2 Test Frontend
```bash
cd my-stock-helper-frontend
npm start
```

---

## Step 15: Git Setup

### 15.1 Create .gitignore
```
# .NET
**/bin/
**/obj/
*.user
*.suo

# React
node_modules/
build/
.env

# Python (keep old files for reference)
__pycache__/
*.pyc
```

### 15.2 Add to Git
```bash
git add .
git commit -m "Convert to React/.NET architecture"
git push
```

---

## Step 16: Deployment Considerations

### 16.1 Backend
- Publish .NET API to Azure/IIS/Container
- Configure production appsettings.json

### 16.2 Frontend
- Build React app: `npm run build`
- Serve static files or deploy to Netlify/Vercel
- Update API URL for production

---

## Key Conversion Notes

1. **IBKR Integration**: This is the most challenging part. You'll need to:
   - Research C# IB API wrappers
   - Or use IB Gateway REST API
   - Or keep Python service and call it from .NET

2. **Async Operations**: Python uses asyncio, .NET uses async/await (similar concept)

3. **DataFrames**: Python uses pandas, .NET - use custom classes or libraries like Deedle

4. **Timezone**: Use NodaTime library for .NET timezone handling

5. **Excel Export**: Use EPPlus instead of pandas ExcelWriter

---

## Recommended Order of Implementation

1. ✅ Set up project structure (Steps 1-2)
2. ✅ Implement Calculator Service first (easiest, no external dependencies)
3. ✅ Implement Calculator Controller and test
4. ✅ Build Calculator React component
5. ✅ Implement Reader Service (Alpha Vantage, Yahoo)
6. ✅ Build Reader React component
7. ✅ Implement Portfolio Service (IBKR - most complex)
8. ✅ Build Portfolio React component
9. ✅ Polish UI and styling
10. ✅ Test and deploy


