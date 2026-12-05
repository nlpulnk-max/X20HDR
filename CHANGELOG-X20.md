# X20HDR 1.0.0 X20 screen luminance correction

- Screen luminance lookup is indexed by Windows screen brightness (0–100), not the HDR content brightness slider.
- The dashboard and read-only luminance previews and table use this lookup; 89% = 482.3 nits (482 rounded), 100% = 634 nits.
- HDR content brightness labels replace SDR white level labels in the UI. The underlying Windows DisplayConfig SDR white level API is unchanged.
- The original 61-entry PQ compensation profile is unchanged. Screen luminance is a calibration estimate, not a live measurement; editing HDR compensation values does not alter the screen luminance graph.
- Retains original WPF / offline installer and X20 icon resources. The binary patch is verified structurally; Windows runtime and installation have not been tested in this Linux environment.
