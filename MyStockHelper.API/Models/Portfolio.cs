namespace MyStockHelper.API.Models;

/// <summary>
/// Represents a single position in the portfolio
/// </summary>
public class Position
{
    public string Symbol { get; set; } = string.Empty;
    public int Shares { get; set; }
    public decimal AvgCost { get; set; }
    public decimal MarketPrice { get; set; }
    public decimal MarketValue { get; set; }
    public decimal UnrealizedPL { get; set; }
    public decimal UnrealizedPLPercent { get; set; }
    public int AvgDownShares { get; set; }
    public string Cost { get; set; } = "N/A";
    public int BuyShares { get; set; }
    public decimal BuyPrice { get; set; }
    public string NewAvgPrice { get; set; } = string.Empty;
}

/// <summary>
/// Account summary information
/// </summary>
public class AccountSummary
{
    public string Tag { get; set; } = string.Empty;
    public string Value { get; set; } = string.Empty;
    public string Currency { get; set; } = string.Empty;
    public string Account { get; set; } = string.Empty;
}

/// <summary>
/// Portfolio response containing positions and account info
/// </summary>
public class PortfolioResponse
{
    public List<Position> Positions { get; set; } = new();
    public List<AccountSummary> AccountSummaries { get; set; } = new();
    public decimal NetLiquidation { get; set; }
    public decimal TotalCashValue { get; set; }
    public decimal BuyingPower { get; set; }
    public decimal CashBalance { get; set; }
    public decimal TotalPnl { get; set; }
    public decimal TotalPnlPercent { get; set; }
    public int PositionCount { get; set; }
}

/// <summary>
/// Request to update average down calculations for portfolio positions
/// </summary>
public class PortfolioAverageDownRequest
{
    public decimal RecoverPercent { get; set; }
}