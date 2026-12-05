using X20HDR.Models;
using System.IO;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace X20HDR.Services;

public class SettingsService
{
    private static readonly string SettingsPath = Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
        "X20HDR", "settings.json");

    private static readonly JsonSerializerOptions JsonOptions = new()
    {
        WriteIndented = true,
        DefaultIgnoreCondition = JsonIgnoreCondition.Never
    };

    public AppSettings Current { get; private set; } = new();

    // Sorted snapshot — rebuilt lazily after every Load/Save, used by hot-path GetSdrValue.
    // volatile so writes from Save() (UI thread) are immediately visible to WMI thread.
    private volatile CurvePoint[]? _sortedPoints;

    public void Load()
    {
        try
        {
            if (File.Exists(SettingsPath))
            {
                var json = File.ReadAllText(SettingsPath);
                Current = JsonSerializer.Deserialize<AppSettings>(json, JsonOptions) ?? new AppSettings();
            }
            Normalize(Current);
        }
        catch (Exception ex)
        {
            AppLog.Write("Loading settings failed; defaults will be used.", ex);
            PreserveInvalidSettingsFile();
            Current = new AppSettings();
        }
        _sortedPoints = null;
    }

    public event Action? Changed;

    public bool Save()
    {
        string temporaryPath = SettingsPath + ".tmp";
        bool saved = false;
        try
        {
            Normalize(Current);
            Directory.CreateDirectory(Path.GetDirectoryName(SettingsPath)!);
            File.WriteAllText(temporaryPath, JsonSerializer.Serialize(Current, JsonOptions));
            if (File.Exists(SettingsPath))
                File.Replace(temporaryPath, SettingsPath, null);
            else
                File.Move(temporaryPath, SettingsPath);
            saved = true;
        }
        catch (Exception ex)
        {
            AppLog.Write("Saving settings failed.", ex);
            try { File.Delete(temporaryPath); }
            catch { }
        }
        _sortedPoints = null;
        Changed?.Invoke();
        return saved;
    }

    public int GetSdrValue(byte brightness)
    {
        if (brightness < Current.MinimumBrightness) return 0;
        var pts = _sortedPoints ??= [.. Current.CurvePoints.OrderBy(p => p.Brightness)];
        if (pts.Length == 0) return 0;
        if (brightness <= pts[0].Brightness) return (int)Math.Round(pts[0].SdrValue);
        if (brightness >= pts[^1].Brightness) return (int)Math.Round(pts[^1].SdrValue);

        for (int i = 1; i < pts.Length; i++)
        {
            if (brightness <= pts[i].Brightness)
            {
                var p0 = pts[i - 1];
                var p1 = pts[i];
                double t = (brightness - p0.Brightness) / (p1.Brightness - p0.Brightness);
                return Math.Clamp((int)Math.Round(p0.SdrValue + t * (p1.SdrValue - p0.SdrValue)), 0, 100);
            }
        }
        return Math.Clamp((int)Math.Round(pts[^1].SdrValue), 0, 100);
    }

    // Display-only X20 screen brightness luminance calibration; do not use this LUT for DisplayConfig encoding.
    private static readonly int[] MeasuredNits = [
        6, 7, 7, 8, 9, 10, 11, 12, 13, 14,
        15, 16, 18, 19, 21, 22, 24, 25, 27, 28,
        30, 33, 35, 38, 40, 43, 45, 48, 50, 53,
        55, 59, 62, 66, 69, 73, 77, 80, 84, 87,
        91, 96, 101, 105, 110, 115, 120, 125, 129, 134,
        139, 145, 152, 158, 164, 171, 177, 183, 189, 196,
        202, 210, 218, 226, 234, 242, 249, 257, 265, 273,
        281, 291, 300, 310, 319, 329, 339, 348, 358, 367,
        377, 389, 400, 412, 424, 436, 447, 459, 471, 482,
        494, 508, 522, 536, 550, 564, 578, 592, 606, 620,
        634];
    public static int SdrValueToNits(int screenBrightness) => MeasuredNits[Math.Clamp(screenBrightness, 0, 100)];
    private static readonly double[] ExactNits = [
        5.600, 6.504, 7.408, 8.312, 9.216, 10.120, 11.024, 11.928, 12.832, 13.736,
        14.640, 16.176, 17.712, 19.248, 20.784, 22.320, 23.856, 25.392, 26.928, 28.464,
        30.000, 32.500, 35.000, 37.500, 40.000, 42.500, 45.000, 47.500, 50.000, 52.500,
        55.000, 58.600, 62.200, 65.800, 69.400, 73.000, 76.600, 80.200, 83.800, 87.400,
        91.000, 95.800, 100.600, 105.400, 110.200, 115.000, 119.800, 124.600, 129.400, 134.200,
        139.000, 145.300, 151.600, 157.900, 164.200, 170.500, 176.800, 183.100, 189.400, 195.700,
        202.000, 209.900, 217.800, 225.700, 233.600, 241.500, 249.400, 257.300, 265.200, 273.100,
        281.000, 290.600, 300.200, 309.800, 319.400, 329.000, 338.600, 348.200, 357.800, 367.400,
        377.000, 388.700, 400.400, 412.100, 423.800, 435.500, 447.200, 458.900, 470.600, 482.300,
        494.000, 508.000, 522.000, 536.000, 550.000, 564.000, 578.000, 592.000, 606.000, 620.000,
        634.000];
    public static int NitsToSdrValue(double nits) => Enumerable.Range(0,101)
        .MinBy(i => Math.Abs(ExactNits[i] - Math.Floor(Math.Clamp(nits, 0, 650) + 0.5)));

    internal static void Normalize(AppSettings settings)
    {
        settings.CheckUpdatesOnStartup = false; // No fork release URL has been configured.
        settings.MinimumBrightness = Math.Clamp(settings.MinimumBrightness,
            AppSettings.MinimumAllowedBrightness, AppSettings.MaximumMinimumBrightness);
        if (settings.Theme is not ("System" or "Light" or "Dark"))
            settings.Theme = "System";

        var points = (settings.CurvePoints ?? [])
            .Where(p => double.IsFinite(p.Brightness) && double.IsFinite(p.SdrValue))
            .Select(p => new CurvePoint(
                Math.Clamp(Math.Round(p.Brightness), settings.MinimumBrightness, 100),
                Math.Clamp(Math.Round(p.SdrValue), 0, 100)))
            .GroupBy(p => p.Brightness)
            .Select(g => g.Last())
            .OrderBy(p => p.Brightness)
            .ToList();

        if (points.Count == 0)
        {
            settings.CurvePoints = AppSettings.DefaultCurve(settings.MinimumBrightness);
            return;
        }

        if (points[0].Brightness > settings.MinimumBrightness)
            points.Insert(0, new CurvePoint(settings.MinimumBrightness, points[0].SdrValue));
        if (points[^1].Brightness < 100)
            points.Add(new CurvePoint(100, points[^1].SdrValue));

        settings.CurvePoints = points;
    }

    private static void PreserveInvalidSettingsFile()
    {
        try
        {
            if (!File.Exists(SettingsPath)) return;
            string directory = Path.GetDirectoryName(SettingsPath)!;
            string backup = Path.Combine(directory,
                $"settings.invalid-{DateTime.Now:yyyyMMdd-HHmmss}.json");
            File.Move(SettingsPath, backup, overwrite: false);
        }
        catch (Exception ex)
        {
            AppLog.Write("Preserving the invalid settings file failed.", ex);
        }
    }
}
