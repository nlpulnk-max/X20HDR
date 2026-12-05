using CommunityToolkit.Mvvm.ComponentModel;

namespace X20HDR.Models;

public partial class CurvePoint : ObservableObject
{
    [ObservableProperty] private double _brightness;
    [ObservableProperty] private double _sdrValue;

    public int Nits => X20HDR.Services.SettingsService.SdrValueToNits((int)Brightness);

    partial void OnBrightnessChanged(double value) => OnPropertyChanged(nameof(Nits));

    public CurvePoint() { }
    public CurvePoint(double brightness, double sdrValue) { _brightness = brightness; _sdrValue = sdrValue; }
}

public class AppSettings
{
    public const int MinimumAllowedBrightness = 1;
    public const int MaximumMinimumBrightness = 80;
    public const int DefaultMinimumBrightness = 40;

    public List<CurvePoint> CurvePoints { get; set; } = DefaultCurve();
    public bool MinimizeToTray { get; set; } = true;
    public bool StartMinimized { get; set; }
    public bool StartWithWindows { get; set; }
    public string Theme { get; set; } = "System";
    public int MinimumBrightness { get; set; } = DefaultMinimumBrightness;
    public bool IsEnabled { get; set; } = true;
    public bool CheckUpdatesOnStartup { get; set; }

    public static List<CurvePoint> DefaultCurve(int minBrightness = DefaultMinimumBrightness)
    {
        (int b, double s)[] curve =
        [
            (40, 3), (41, 3), (42, 4), (43, 5), (44, 6),
            (45, 7), (46, 8), (47, 9), (48, 10), (49, 11),
            (50, 13), (51, 14), (52, 15), (53, 16), (54, 18),
            (55, 19), (56, 21), (57, 22), (58, 24), (59, 26),
            (60, 27), (61, 29), (62, 31), (63, 33), (64, 35),
            (65, 37), (66, 40), (67, 42), (68, 44), (69, 47),
            (70, 49), (71, 51), (72, 53), (73, 55), (74, 57),
            (75, 59), (76, 62), (77, 65), (78, 68), (79, 71),
            (80, 74), (81, 77), (82, 80), (83, 82), (84, 85),
            (85, 88), (86, 91), (87, 94), (88, 97), (89, 100),
            (90, 100), (91, 100), (92, 100), (93, 100), (94, 100),
            (95, 100), (96, 100), (97, 100), (98, 100), (99, 100),
            (100, 100),
        ];
        // Preserve the calibrated value at the first supported brightness.
        var pts = new List<CurvePoint> { new(minBrightness, 3) };
        foreach (var (b, s) in curve)
            if (b > minBrightness) pts.Add(new(b, s));
        return pts;
    }
}
