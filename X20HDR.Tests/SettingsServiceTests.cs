using X20HDR.Models;
using X20HDR.Services;
using Xunit;

namespace X20HDR.Tests;

public class SettingsServiceTests
{
    [Fact]
    public void X20DefaultCurve_ContainsAll61PointsAndMeasuredAnchors()
    {
        var settings = new SettingsService();
        Assert.Equal(40, settings.Current.MinimumBrightness);
        Assert.Equal(61, settings.Current.CurvePoints.Count);
        Assert.Equal(Enumerable.Range(40, 61), settings.Current.CurvePoints.Select(p => (int)p.Brightness));
        Assert.Equal(3, settings.GetSdrValue(40));
        Assert.Equal(59, settings.GetSdrValue(75));
        Assert.Equal(100, settings.GetSdrValue(89));
        Assert.Equal(100, settings.GetSdrValue(100));
        Assert.Equal(0, settings.GetSdrValue(39));
    }

    [Fact]
    public void Normalize_RepairsInvalidScalarValuesAndCurve()
    {
        var settings = new AppSettings
        {
            MinimumBrightness = 100,
            Theme = "Unknown",
            CurvePoints =
            [
                new(double.NaN, 50),
                new(79.6, -5),
                new(80.4, 120),
                new(80.2, 40),
                new(95, 60)
            ]
        };

        SettingsService.Normalize(settings);

        Assert.Equal(AppSettings.MaximumMinimumBrightness, settings.MinimumBrightness);
        Assert.Equal("System", settings.Theme);
        Assert.Equal([80d, 95d, 100d], settings.CurvePoints.Select(point => point.Brightness));
        Assert.Equal([40d, 60d, 60d], settings.CurvePoints.Select(point => point.SdrValue));
    }

    [Fact]
    public void Normalize_UsesDefaultsWhenCurveHasNoValidPoints()
    {
        var settings = new AppSettings
        {
            MinimumBrightness = 42,
            CurvePoints = [new(double.PositiveInfinity, double.NaN)]
        };

        SettingsService.Normalize(settings);

        Assert.NotEmpty(settings.CurvePoints);
        Assert.Equal(42, settings.CurvePoints[0].Brightness);
        Assert.Equal(100, settings.CurvePoints[^1].Brightness);
    }
}
