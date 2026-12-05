using System.Globalization;
using System.Windows.Data;

namespace X20HDR.Converters;

[ValueConversion(typeof(double), typeof(string))]
public class SdrToNitsConverter : IValueConverter
{
    public object Convert(object value, Type targetType, object parameter, CultureInfo culture)
    {
        if (value is double d) return $"{X20HDR.Services.SettingsService.SdrValueToNits((int)d)} nits";
        return "—";
    }
    public object ConvertBack(object value, Type targetType, object parameter, CultureInfo culture) =>
        throw new NotImplementedException();
}
