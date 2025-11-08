using Microsoft.AspNetCore.Mvc;
using MyStockHelper.API.Models;
using MyStockHelper.API.Services;

namespace MyStockHelper.API.Controllers;

[ApiController]
[Route("api/[controller]")]
public class CalculatorController : ControllerBase
{
    private readonly CalculatorService _calculatorService;
    private readonly ILogger<CalculatorController> _logger;

    public CalculatorController(CalculatorService calculatorService, ILogger<CalculatorController> logger)
    {
        _calculatorService = calculatorService;
        _logger = logger;
    }

    /// <summary>
    /// Calculate Profit/Loss for a position
    /// </summary>
    [HttpPost("profitloss")]
    [ProducesResponseType(typeof(ProfitLossResponse), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public IActionResult CalculateProfitLoss([FromBody] ProfitLossRequest request)
    {
        try
        {
            var result = _calculatorService.CalculateProfitLoss(request);
            return Ok(result);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error calculating profit/loss");
            return BadRequest(new { error = ex.Message });
        }
    }

    /// <summary>
    /// Calculate Position Size based on risk management
    /// </summary>
    [HttpPost("positionsize")]
    [ProducesResponseType(typeof(PositionSizeResponse), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public IActionResult CalculatePositionSize([FromBody] PositionSizeRequest request)
    {
        try
        {
            var result = _calculatorService.CalculatePositionSize(request);
            return Ok(result);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error calculating position size");
            return BadRequest(new { error = ex.Message });
        }
    }

    /// <summary>
    /// Calculate Stop Loss and Take Profit levels
    /// </summary>
    [HttpPost("sltp")]
    [ProducesResponseType(typeof(StopLossTakeProfitResponse), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public IActionResult CalculateStopLossTakeProfit([FromBody] StopLossTakeProfitRequest request)
    {
        try
        {
            var result = _calculatorService.CalculateStopLossTakeProfit(request);
            return Ok(result);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error calculating stop loss/take profit");
            return BadRequest(new { error = ex.Message });
        }
    }

    /// <summary>
    /// Calculate Average Down strategy
    /// </summary>
    [HttpPost("averagedown")]
    [ProducesResponseType(typeof(AverageDownResponse), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public IActionResult CalculateAverageDown([FromBody] AverageDownRequest request)
    {
        try
        {
            var result = _calculatorService.CalculateAverageDown(request);
            return Ok(result);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error calculating average down");
            return BadRequest(new { error = ex.Message });
        }
    }

    /// <summary>
    /// Calculate Loss Recovery plan
    /// </summary>
    [HttpPost("lossrecovery")]
    [ProducesResponseType(typeof(LossRecoveryResponse), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public IActionResult CalculateLossRecovery([FromBody] LossRecoveryRequest request)
    {
        try
        {
            var result = _calculatorService.CalculateLossRecovery(request);
            return Ok(result);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error calculating loss recovery");
            return BadRequest(new { error = ex.Message });
        }
    }
}


