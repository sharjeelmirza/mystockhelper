namespace MyStockHelper.API.Models;

/// <summary>
/// Request for Profit/Loss calculation
/// </summary>
public class ProfitLossRequest
{
    public string PositionType { get; set; } = "Long"; // "Long" or "Short"
    public decimal EntryPrice { get; set; }
    public decimal ExitPrice { get; set; }
    public decimal Shares { get; set; }
    public string Currency { get; set; } = "$";
}

/// <summary>
/// Response for Profit/Loss calculation
/// </summary>
public class ProfitLossResponse
{
    public decimal ProfitLoss { get; set; }
    public decimal ProfitLossPercent { get; set; }
    public string Type { get; set; } = string.Empty; // "Profit", "Loss", or "Breakeven"
    public string Currency { get; set; } = "$";
}

/// <summary>
/// Request for Position Size calculation
/// </summary>
public class PositionSizeRequest
{
    public decimal AccountSize { get; set; }
    public decimal RiskPercent { get; set; }
    public decimal EntryPrice { get; set; }
    public decimal StopLossPrice { get; set; }
    public string Currency { get; set; } = "$";
}

/// <summary>
/// Response for Position Size calculation
/// </summary>
public class PositionSizeResponse
{
    public decimal PositionSize { get; set; } // Number of shares
    public decimal PositionValue { get; set; }
    public decimal RiskAmount { get; set; }
    public decimal RiskPerShare { get; set; }
    public string Currency { get; set; } = "$";
}

/// <summary>
/// Request for Stop Loss/Take Profit calculation
/// </summary>
public class StopLossTakeProfitRequest
{
    public string PositionType { get; set; } = "Long"; // "Long" or "Short"
    public decimal EntryPrice { get; set; }
    public decimal Shares { get; set; }
    public decimal RiskAmount { get; set; }
    public decimal RiskRewardRatio { get; set; } = 2.0m;
    public string Currency { get; set; } = "$";
}

/// <summary>
/// Response for Stop Loss/Take Profit calculation
/// </summary>
public class StopLossTakeProfitResponse
{
    public decimal StopLoss { get; set; }
    public decimal TakeProfit { get; set; }
    public decimal Risk { get; set; }
    public decimal Reward { get; set; }
    public decimal RiskRewardRatio { get; set; }
    public string Currency { get; set; } = "$";
}

/// <summary>
/// Request for Average Down calculation
/// </summary>
public class AverageDownRequest
{
    public decimal InitialShares { get; set; }
    public decimal EntryPrice { get; set; }
    public decimal CurrentPrice { get; set; }
    public decimal TargetLossPercent { get; set; } // e.g., 5 for -5%
    public string Currency { get; set; } = "$";
}

/// <summary>
/// Response for Average Down calculation
/// </summary>
public class AverageDownResponse
{
    public decimal CurrentLossPercent { get; set; }
    public decimal CurrentLossAmount { get; set; }
    public decimal InitialInvestment { get; set; }
    public decimal AdditionalShares { get; set; }
    public decimal AdditionalCost { get; set; }
    public decimal TotalShares { get; set; }
    public decimal NewAvgPrice { get; set; }
    public decimal TotalInvestment { get; set; }
    public decimal NewLossPercent { get; set; }
    public decimal NewLossAmount { get; set; }
    public decimal BreakevenPrice { get; set; }
    public decimal GainNeededPercent { get; set; }
    public string Currency { get; set; } = "$";
    public string Message { get; set; } = string.Empty;
}

/// <summary>
/// Request for Loss Recovery calculation
/// </summary>
public class LossRecoveryRequest
{
    public decimal LossAmount { get; set; }
    public decimal CurrentAccountBalance { get; set; }
    public decimal WinRate { get; set; } // Percentage (0-100)
    public decimal AverageWin { get; set; }
    public decimal AverageLoss { get; set; }
    public string Currency { get; set; } = "$";
}

/// <summary>
/// Response for Loss Recovery calculation
/// </summary>
public class LossRecoveryResponse
{
    public decimal LossPercentage { get; set; }
    public decimal RecoveryPercentNeeded { get; set; }
    public decimal ExpectancyPerTrade { get; set; }
    public decimal? TradesToRecover { get; set; } // Null if negative expectancy
    public decimal ConsecutiveWinsNeeded { get; set; }
    public decimal Probability { get; set; }
    public string Currency { get; set; } = "$";
    public string Message { get; set; } = string.Empty;
}

/// <summary>
/// Calculator settings
/// </summary>
public class CalculatorSettings
{
    public string DefaultCurrency { get; set; } = "$";
    public decimal DefaultRiskPercent { get; set; } = 2.0m;
}