# Quick Start Checklist

## Phase 1: Backend Setup (Day 1-2)

### Initial Setup
- [ ] Install .NET 8.0 SDK
- [ ] Create new Web API project: `dotnet new webapi -n MyStockHelper.API`
- [ ] Add NuGet packages (Newtonsoft.Json, CsvHelper, EPPlus, RestSharp)
- [ ] Create folder structure (Controllers, Services, Models)
- [ ] Configure CORS in Program.cs
- [ ] Create appsettings.json with configuration

### Calculator Service (Start here - easiest)
- [ ] Create Models/CalculatorModels.cs with all request/response classes
- [ ] Create Services/CalculatorService.cs
- [ ] Implement all 5 calculator methods:
  - [ ] Profit/Loss
  - [ ] Position Size
  - [ ] Stop Loss/Take Profit
  - [ ] Average Down
  - [ ] Loss Recovery
- [ ] Create Controllers/CalculatorController.cs
- [ ] Test with Postman/Swagger

### Reader Service
- [ ] Create Models/ReaderModels.cs
- [ ] Create Services/AlphaVantageService.cs
- [ ] Create Services/YahooFinanceService.cs
- [ ] Research and implement IBKR historical data fetch
- [ ] Create Controllers/ReaderController.cs
- [ ] Test API endpoints

### Portfolio Service (Most complex)
- [ ] Research IBKR C# integration options
- [ ] Choose approach (REST API, wrapper, or Python service)
- [ ] Create Models/Portfolio.cs
- [ ] Create Services/IBKRService.cs
- [ ] Implement portfolio fetching
- [ ] Implement account summary fetching
- [ ] Create Controllers/PortfolioController.cs
- [ ] Test with actual IB Gateway connection

---

## Phase 2: Frontend Setup (Day 3-4)

### Initial Setup
- [ ] Install Node.js (v18+)
- [ ] Create React app: `npx create-react-app my-stock-helper-frontend --template typescript`
- [ ] Install dependencies (axios, @mui/material, react-router-dom)
- [ ] Create folder structure (components, services, types)
- [ ] Set up API service layer (api.ts)

### Calculator UI
- [ ] Create CalculatorTabs component
- [ ] Create ProfitLossCalculator component
- [ ] Create PositionSizeCalculator component
- [ ] Create SLTPCalculator component
- [ ] Create AverageDownCalculator component
- [ ] Create LossRecoveryCalculator component
- [ ] Create calculatorService.ts
- [ ] Test all calculators

### Reader UI
- [ ] Create StockReader component
- [ ] Create control panel (symbol, source, interval, etc.)
- [ ] Create tree view for stock data
- [ ] Create hourly analysis table
- [ ] Create statistics panel
- [ ] Create readerService.ts
- [ ] Test data fetching and display

### Portfolio UI
- [ ] Create PortfolioViewer component
- [ ] Create PositionTable component (use DataGrid)
- [ ] Create info bar (equity, cash, buying power, etc.)
- [ ] Implement refresh functionality
- [ ] Implement export functionality
- [ ] Implement copy summary functionality
- [ ] Create portfolioService.ts
- [ ] Test with real IB Gateway data

### Main App
- [ ] Create App.tsx with tabs
- [ ] Set up routing (if needed)
- [ ] Apply Material-UI theme
- [ ] Port styling from style.css
- [ ] Test navigation between tabs

---

## Phase 3: Integration & Testing (Day 5)

### Backend Testing
- [ ] Test all calculator endpoints
- [ ] Test reader endpoints with different sources
- [ ] Test portfolio endpoint with IB Gateway
- [ ] Handle error cases
- [ ] Add input validation

### Frontend Testing
- [ ] Test calculator calculations match Python version
- [ ] Test reader displays data correctly
- [ ] Test portfolio table updates
- [ ] Test responsive design
- [ ] Test error handling and user feedback

### Integration
- [ ] Connect frontend to backend
- [ ] Test full flow for each tab
- [ ] Fix CORS issues (if any)
- [ ] Test with real data

---

## Phase 4: Polish & Git (Day 6)

### Polish
- [ ] Improve UI/UX
- [ ] Add loading states
- [ ] Add error messages
- [ ] Add success notifications
- [ ] Review and match Python functionality

### Git Setup
- [ ] Create .gitignore
- [ ] Stage all files
- [ ] Commit changes
- [ ] Push to repository

---

## Daily Progress Tracker

### Day 1: Backend Foundation
- Focus: Calculator Service + API
- Goal: All calculator endpoints working

### Day 2: Backend Data Services
- Focus: Reader Service + Portfolio Service
- Goal: All API endpoints working

### Day 3: Frontend Foundation
- Focus: Calculator UI components
- Goal: All calculators working in browser

### Day 4: Frontend Data UI
- Focus: Reader UI + Portfolio UI
- Goal: All tabs functional

### Day 5: Integration
- Focus: Connect frontend to backend, testing
- Goal: Full application working end-to-end

### Day 6: Polish & Deploy
- Focus: Bug fixes, styling, git
- Goal: Production-ready application

---

## Troubleshooting Guide

### Backend Issues
- **IBKR Connection**: Research IB Gateway REST API or use Python service bridge
- **CORS Errors**: Check Program.cs CORS configuration
- **Port Conflicts**: Change API port in launchSettings.json

### Frontend Issues
- **API Calls Failing**: Check baseURL in api.ts
- **CORS Errors**: Ensure backend CORS is configured correctly
- **Build Errors**: Check TypeScript types match backend models

### IBKR Integration
- **Option 1**: Use IB Gateway REST API (if available)
- **Option 2**: Keep Python service, call via HTTP
- **Option 3**: Use IB API C# wrapper (research required)

---

## Resources

### .NET
- [ASP.NET Core Documentation](https://learn.microsoft.com/en-us/aspnet/core/)
- [C# Language Reference](https://learn.microsoft.com/en-us/dotnet/csharp/)

### React
- [React Documentation](https://react.dev/)
- [Material-UI Documentation](https://mui.com/)

### IBKR
- [Interactive Brokers API](https://www.interactivebrokers.com/en/index.php?f=5041)
- [IB Gateway Documentation](https://www.interactivebrokers.com/en/index.php?f=16457)

---

## Quick Commands Reference

```bash
# Backend
cd MyStockHelper.API
dotnet restore
dotnet build
dotnet run

# Frontend
cd my-stock-helper-frontend
npm install
npm start

# Git
git add .
git commit -m "Your message"
git push
```

