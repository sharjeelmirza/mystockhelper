namespace MyStockHelper.API.Models;

/// <summary>
/// Request to fetch stock data
/// </summary>
public class StockDataRequest
{
    public string Symbol { get; set; } = string.Empty;
    public string Source { get; set; } = "Alpha Vantage"; // "Alpha Vantage", "Yahoo Finance", "IBKR"
    public string Interval { get; set; } = "60min"; // "1min", "5min", "15min", "30min", "60min"
    public int LookbackDays { get; set; } = 7;
    public string Timezone { get; set; } = "New York"; // "UTC", "New York", "Qatar"
    public string? AlphaVantageApiKey { get; set; }
    public string? IBKRHost { get; set; }
    public int? IBKRPort { get; set; }
    public int? IBKRClientId { get; set; }
}

/// <summary>
/// Represents a single OHLCV bar
/// </summary>
public class StockBar
{
    public DateTime Timestamp { get; set; }
    public decimal Open { get; set; }
    public decimal High { get; set; }
    public decimal Low { get; set; }
    public decimal Close { get; set; }
    public long Volume { get; set; }
}

/// <summary>
/// Response containing stock data
/// </summary>
public class StockDataResponse
{
    public string Symbol { get; set; } = string.Empty;
    public List<StockBar> Bars { get; set; } = new();
    public DateTime StartDate { get; set; }
    public DateTime EndDate { get; set; }
    public int TotalBars { get; set; }
    public decimal HighestPrice { get; set; }
    public DateTime HighestPriceDate { get; set; }
    public decimal LowestPrice { get; set; }
    public DateTime LowestPriceDate { get; set; }
    public decimal PriceRange { get; set; }
    public long TotalVolume { get; set; }
    public List<HourlyAnalysis> HourlyAnalysis { get; set; } = new();
}

/// <summary>
/// Hourly analysis data
/// </summary>
public class HourlyAnalysis
{
    public string Time { get; set; } = string.Empty; // "HH:mm" format
    public decimal? AverageClose { get; set; }
    public string AverageVolume { get; set; } = string.Empty; // Formatted (e.g., "1.5M")
    public int HighCount { get; set; } // Number of times this hour had the daily high
    public int LowCount { get; set; } // Number of times this hour had the daily low
    public bool IsExtendedHours { get; set; }
}

/// <summary>
/// Daily aggregation for tree view
/// </summary>
public class DailyAggregation
{
    public DateTime Date { get; set; }
    public decimal Open { get; set; }
    public decimal High { get; set; }
    public decimal Low { get; set; }
    public decimal Close { get; set; }
    public long Volume { get; set; }
    public List<StockBar> Bars { get; set; } = new();
}

/// <summary>
/// Tree view response with daily aggregations
/// </summary>
public class StockDataTreeResponse
{
    public string Symbol { get; set; } = string.Empty;
    public List<DailyAggregation> DailyData { get; set; } = new();
}