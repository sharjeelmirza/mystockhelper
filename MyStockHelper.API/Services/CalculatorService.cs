using MyStockHelper.API.Models;

namespace MyStockHelper.API.Services;

public class CalculatorService
{
    /// <summary>
    /// Calculate Profit/Loss for a position
    /// </summary>
    public ProfitLossResponse CalculateProfitLoss(ProfitLossRequest request)
    {
        decimal profitLoss;
        decimal profitLossPercent;
        string type;

        if (request.PositionType == "Long")
        {
            profitLoss = (request.ExitPrice - request.EntryPrice) * request.Shares;
            profitLossPercent = ((request.ExitPrice - request.EntryPrice) / request.EntryPrice) * 100;
        }
        else // Short
        {
            profitLoss = (request.EntryPrice - request.ExitPrice) * request.Shares;
            profitLossPercent = ((request.EntryPrice - request.ExitPrice) / request.EntryPrice) * 100;
        }

        if (profitLoss > 0)
            type = "Profit";
        else if (profitLoss < 0)
            type = "Loss";
        else
            type = "Breakeven";

        return new ProfitLossResponse
        {
            ProfitLoss = profitLoss,
            ProfitLossPercent = profitLossPercent,
            Type = type,
            Currency = request.Currency
        };
    }

    /// <summary>
    /// Calculate Position Size based on risk management
    /// </summary>
    public PositionSizeResponse CalculatePositionSize(PositionSizeRequest request)
    {
        decimal riskAmount = request.AccountSize * (request.RiskPercent / 100);
        decimal riskPerShare = Math.Abs(request.EntryPrice - request.StopLossPrice);

        if (riskPerShare == 0)
        {
            throw new ArgumentException("Stop loss cannot equal entry price");
        }

        decimal positionSize = riskAmount / riskPerShare;
        decimal positionValue = positionSize * request.EntryPrice;

        return new PositionSizeResponse
        {
            PositionSize = positionSize,
            PositionValue = positionValue,
            RiskAmount = riskAmount,
            RiskPerShare = riskPerShare,
            Currency = request.Currency
        };
    }

    /// <summary>
    /// Calculate Stop Loss and Take Profit levels
    /// </summary>
    public StopLossTakeProfitResponse CalculateStopLossTakeProfit(StopLossTakeProfitRequest request)
    {
        decimal riskPerShare = request.RiskAmount / request.Shares;
        decimal reward = request.RiskAmount * request.RiskRewardRatio;
        decimal stopLoss;
        decimal takeProfit;

        if (request.PositionType == "Long")
        {
            stopLoss = request.EntryPrice - riskPerShare;
            takeProfit = request.EntryPrice + (riskPerShare * request.RiskRewardRatio);
        }
        else // Short
        {
            stopLoss = request.EntryPrice + riskPerShare;
            takeProfit = request.EntryPrice - (riskPerShare * request.RiskRewardRatio);
        }

        return new StopLossTakeProfitResponse
        {
            StopLoss = stopLoss,
            TakeProfit = takeProfit,
            Risk = request.RiskAmount,
            Reward = reward,
            RiskRewardRatio = request.RiskRewardRatio,
            Currency = request.Currency
        };
    }

    /// <summary>
    /// Calculate Average Down strategy
    /// </summary>
    public AverageDownResponse CalculateAverageDown(AverageDownRequest request)
    {
        // Check if current price is at or above entry
        if (request.CurrentPrice >= request.EntryPrice)
        {
            return new AverageDownResponse
            {
                Message = "Current price is at or above entry. No averaging needed.",
                Currency = request.Currency
            };
        }

        decimal initialInvestment = request.InitialShares * request.EntryPrice;
        decimal targetLoss = request.TargetLossPercent / 100;
        decimal numerator = request.InitialShares * request.EntryPrice * (1 + targetLoss) - request.InitialShares * request.CurrentPrice;
        decimal denominator = request.CurrentPrice - request.CurrentPrice * (1 + targetLoss);

        if (Math.Abs(denominator) < 0.0001m)
        {
            return new AverageDownResponse
            {
                Message = "Cannot calculate - target equals current loss",
                Currency = request.Currency
            };
        }

        decimal additionalShares = numerator / denominator;

        if (additionalShares < 0)
        {
            return new AverageDownResponse
            {
                Message = "Current loss is already better than target.",
                Currency = request.Currency
            };
        }

        decimal additionalCost = additionalShares * request.CurrentPrice;
        decimal totalShares = request.InitialShares + additionalShares;
        decimal totalInvestment = initialInvestment + additionalCost;
        decimal newAvgPrice = totalInvestment / totalShares;
        decimal newValue = totalShares * request.CurrentPrice;
        decimal newLoss = newValue - totalInvestment;
        decimal newLossPercent = (newLoss / totalInvestment) * 100;
        decimal gainNeeded = ((newAvgPrice - request.CurrentPrice) / request.CurrentPrice) * 100;
        decimal currentLossPercent = ((request.CurrentPrice - request.EntryPrice) / request.EntryPrice) * 100;
        decimal currentLossAmount = (request.CurrentPrice - request.EntryPrice) * request.InitialShares;

        string message = string.Empty;
        if (additionalCost > initialInvestment)
        {
            message = "Warning: Additional investment exceeds original investment!";
        }

        return new AverageDownResponse
        {
            CurrentLossPercent = currentLossPercent,
            CurrentLossAmount = currentLossAmount,
            InitialInvestment = initialInvestment,
            AdditionalShares = additionalShares,
            AdditionalCost = additionalCost,
            TotalShares = totalShares,
            NewAvgPrice = newAvgPrice,
            TotalInvestment = totalInvestment,
            NewLossPercent = newLossPercent,
            NewLossAmount = newLoss,
            BreakevenPrice = newAvgPrice,
            GainNeededPercent = gainNeeded,
            Currency = request.Currency,
            Message = message
        };
    }

    /// <summary>
    /// Calculate Loss Recovery plan
    /// </summary>
    public LossRecoveryResponse CalculateLossRecovery(LossRecoveryRequest request)
    {
        if (request.WinRate <= 0 || request.WinRate >= 100)
        {
            throw new ArgumentException("Win rate must be between 0 and 100");
        }

        if (request.CurrentAccountBalance == 0)
        {
            throw new ArgumentException("Current account balance cannot be zero");
        }

        decimal lossPercentage = (request.LossAmount / (request.CurrentAccountBalance + request.LossAmount)) * 100;
        decimal recoveryPercentNeeded = (request.LossAmount / request.CurrentAccountBalance) * 100;
        decimal winRate = request.WinRate / 100;
        decimal expectancy = (winRate * request.AverageWin) - ((1 - winRate) * request.AverageLoss);

        decimal? tradesToRecover = null;
        if (expectancy > 0)
        {
            tradesToRecover = request.LossAmount / expectancy;
        }

        decimal consecutiveWinsNeeded = request.AverageWin > 0 
            ? request.LossAmount / request.AverageWin 
            : 0;

        decimal probability = consecutiveWinsNeeded > 0 
            ? (decimal)Math.Pow((double)winRate, (double)consecutiveWinsNeeded) * 100 
            : 0;

        string message = string.Empty;
        if (recoveryPercentNeeded > 50)
        {
            message = $"Warning: Recovering {recoveryPercentNeeded:F1}% is very difficult.";
        }

        return new LossRecoveryResponse
        {
            LossPercentage = lossPercentage,
            RecoveryPercentNeeded = recoveryPercentNeeded,
            ExpectancyPerTrade = expectancy,
            TradesToRecover = tradesToRecover,
            ConsecutiveWinsNeeded = consecutiveWinsNeeded,
            Probability = probability,
            Currency = request.Currency,
            Message = message
        };
    }
}

