using X20HDR.ViewModels;
using Microsoft.Extensions.DependencyInjection;
using System.Windows.Controls;

namespace X20HDR.Views.Pages;

public partial class SdrCurvePage : Page
{
    public SdrCurvePage()
    {
        InitializeComponent();
        DataContext = App.Services.GetRequiredService<SdrCurveViewModel>();
    }
}
