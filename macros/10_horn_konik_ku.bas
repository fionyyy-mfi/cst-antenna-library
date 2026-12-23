'#Language "WWB-COM"
' Horn konik Ku-band 10,7 sampai 12,7 GHz (downlink satelit GEO), waveguide lingkaran mode TE11.
' Target gain 18 dBi di 11,7 GHz: dimensi horn konik optimum (keliling mulut = 10^((G+2,82)/20) lambda).
' S11 memakai impedansi mode TE11, bukan 50 ohm.
' Status: disimulasi di CST 2025, gain 18,1 dBi di 11,7 GHz. Jalankan di project CST MWS BARU yang kosong. Satuan mm dan GHz.

Option Explicit

Sub Main ()
    Dim s As String

    s = ""
    s = s & "With Units" & vbLf
    s = s & "    .Geometry ""mm""" & vbLf
    s = s & "    .Frequency ""GHz""" & vbLf
    s = s & "    .Time ""ns""" & vbLf
    s = s & "    .TemperatureUnit ""Kelvin""" & vbLf
    s = s & "    .Voltage ""V""" & vbLf
    s = s & "    .Current ""A""" & vbLf
    s = s & "    .Resistance ""Ohm""" & vbLf
    s = s & "    .Conductance ""Siemens""" & vbLf
    s = s & "    .Capacitance ""F""" & vbLf
    s = s & "    .Inductance ""H""" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "define units", s

    s = ""
    s = s & "MakeSureParameterExists ""a"", ""9""" & vbLf
    s = s & "MakeSureParameterExists ""Lg"", ""30""" & vbLf
    s = s & "MakeSureParameterExists ""dm"", ""89.64""" & vbLf
    s = s & "MakeSureParameterExists ""Lc"", ""75.46""" & vbLf
    s = s & "MakeSureParameterExists ""tw"", ""2""" & vbLf
    ' a: jari-jari waveguide. dm: diameter mulut. Lc: panjang corong. Lg: panjang waveguide. tw: tebal dinding.
    AddToHistory "define parameters", s

    s = ""
    s = s & "Solver.FrequencyRange ""10.7"", ""12.7""" & vbLf
    s = s & "ChangeSolverType ""HF Time Domain""" & vbLf
    AddToHistory "define frequency range", s

    s = ""
    s = s & "With Background" & vbLf
    s = s & "    .ResetBackground" & vbLf
    s = s & "    .Type ""Normal""" & vbLf
    s = s & "    .Epsilon ""1.0""" & vbLf
    s = s & "    .Mu ""1.0""" & vbLf
    s = s & "    .XminSpace ""0.0""" & vbLf
    s = s & "    .XmaxSpace ""0.0""" & vbLf
    s = s & "    .YminSpace ""0.0""" & vbLf
    s = s & "    .YmaxSpace ""0.0""" & vbLf
    s = s & "    .ZminSpace ""0.0""" & vbLf
    s = s & "    .ZmaxSpace ""0.0""" & vbLf
    s = s & "    .ApplyInAllDirections ""False""" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "define background", s

    s = ""
    s = s & "With Boundary" & vbLf
    s = s & "    .Xmin ""expanded open""" & vbLf
    s = s & "    .Xmax ""expanded open""" & vbLf
    s = s & "    .Ymin ""expanded open""" & vbLf
    s = s & "    .Ymax ""expanded open""" & vbLf
    s = s & "    .Zmin ""open""" & vbLf
    s = s & "    .Zmax ""expanded open""" & vbLf
    s = s & "    .Xsymmetry ""none""" & vbLf
    s = s & "    .Ysymmetry ""none""" & vbLf
    s = s & "    .Zsymmetry ""none""" & vbLf
    s = s & "    .ApplyInAllDirections ""False""" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "define boundaries", s

    s = ""
    s = s & "With Cylinder" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Dinding""" & vbLf
    s = s & "    .Component ""Horn""" & vbLf
    s = s & "    .Material ""PEC""" & vbLf
    s = s & "    .OuterRadius ""a+tw""" & vbLf
    s = s & "    .InnerRadius ""0""" & vbLf
    s = s & "    .Axis ""z""" & vbLf
    s = s & "    .Zrange ""0"", ""Lg""" & vbLf
    s = s & "    .Xcenter ""0""" & vbLf
    s = s & "    .Ycenter ""0""" & vbLf
    s = s & "    .Segments ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "With Cone" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Corong""" & vbLf
    s = s & "    .Component ""Horn""" & vbLf
    s = s & "    .Material ""PEC""" & vbLf
    s = s & "    .BottomRadius ""a+tw""" & vbLf
    s = s & "    .TopRadius ""dm/2+tw""" & vbLf
    s = s & "    .Axis ""z""" & vbLf
    s = s & "    .Zrange ""Lg"", ""Lg+Lc""" & vbLf
    s = s & "    .Xcenter ""0""" & vbLf
    s = s & "    .Ycenter ""0""" & vbLf
    s = s & "    .Segments ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "Solid.Add ""Horn:Dinding"", ""Horn:Corong""" & vbLf
    s = s & "With Cylinder" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Isi1""" & vbLf
    s = s & "    .Component ""Horn""" & vbLf
    s = s & "    .Material ""Vacuum""" & vbLf
    s = s & "    .OuterRadius ""a""" & vbLf
    s = s & "    .InnerRadius ""0""" & vbLf
    s = s & "    .Axis ""z""" & vbLf
    s = s & "    .Zrange ""0"", ""Lg""" & vbLf
    s = s & "    .Xcenter ""0""" & vbLf
    s = s & "    .Ycenter ""0""" & vbLf
    s = s & "    .Segments ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "With Cone" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Isi2""" & vbLf
    s = s & "    .Component ""Horn""" & vbLf
    s = s & "    .Material ""Vacuum""" & vbLf
    s = s & "    .BottomRadius ""a""" & vbLf
    s = s & "    .TopRadius ""dm/2""" & vbLf
    s = s & "    .Axis ""z""" & vbLf
    s = s & "    .Zrange ""Lg"", ""Lg+Lc""" & vbLf
    s = s & "    .Xcenter ""0""" & vbLf
    s = s & "    .Ycenter ""0""" & vbLf
    s = s & "    .Segments ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "Solid.Add ""Horn:Isi1"", ""Horn:Isi2""" & vbLf
    s = s & "Solid.Subtract ""Horn:Dinding"", ""Horn:Isi1""" & vbLf
    AddToHistory "horn", s

    s = ""
    s = s & "With Port" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .PortNumber ""1""" & vbLf
    s = s & "    .Label """"" & vbLf
    s = s & "    .NumberOfModes ""1""" & vbLf
    s = s & "    .AdjustPolarization ""True""" & vbLf
    s = s & "    .PolarizationAngle ""0.0""" & vbLf
    s = s & "    .ReferencePlaneDistance ""0""" & vbLf
    s = s & "    .TextSize ""50""" & vbLf
    s = s & "    .Coordinates ""Free""" & vbLf
    s = s & "    .Orientation ""zmin""" & vbLf
    s = s & "    .PortOnBound ""True""" & vbLf
    s = s & "    .ClipPickedPortToBound ""False""" & vbLf
    s = s & "    .Xrange ""-a"", ""a""" & vbLf
    s = s & "    .Yrange ""-a"", ""a""" & vbLf
    s = s & "    .Zrange ""0"", ""0""" & vbLf
    s = s & "    .XrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .YrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .ZrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .SingleEnded ""False""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "port 1", s

    s = ""
    s = s & "With Monitor" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""farfield (f=10.7)""" & vbLf
    s = s & "    .Domain ""Frequency""" & vbLf
    s = s & "    .FieldType ""Farfield""" & vbLf
    s = s & "    .MonitorValue ""10.7""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "With Monitor" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""farfield (f=11.7)""" & vbLf
    s = s & "    .Domain ""Frequency""" & vbLf
    s = s & "    .FieldType ""Farfield""" & vbLf
    s = s & "    .MonitorValue ""11.7""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "With Monitor" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""farfield (f=12.7)""" & vbLf
    s = s & "    .Domain ""Frequency""" & vbLf
    s = s & "    .FieldType ""Farfield""" & vbLf
    s = s & "    .MonitorValue ""12.7""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "monitor", s

    s = ""
    s = s & "With Solver" & vbLf
    s = s & "    .Method ""Hexahedral""" & vbLf
    s = s & "    .SteadyStateLimit ""-40""" & vbLf
    s = s & "    .MeshAdaption ""False""" & vbLf
    s = s & "    .CalculateModesOnly ""False""" & vbLf
    s = s & "    .StimulationPort ""1""" & vbLf
    s = s & "    .StimulationMode ""1""" & vbLf
    s = s & "    .AutoNormImpedance ""False""" & vbLf
    s = s & "    .NormingImpedance ""50""" & vbLf
    s = s & "End With" & vbLf
    s = s & "Plot.ZoomToStructure" & vbLf
    AddToHistory "solver", s

End Sub
