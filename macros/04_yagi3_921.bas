'#Language "WWB-COM"
' Yagi 3 elemen 921 MHz, boom non-logam. Arah pancar utama +x.
' Status: dimensi dioptimasi dengan NEC2, macro CST belum dijalankan.
' Jalankan di project CST MWS BARU yang kosong. Satuan mm dan GHz.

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
    s = s & "MakeSureParameterExists ""Lr"", ""157""" & vbLf
    s = s & "MakeSureParameterExists ""Ld"", ""151""" & vbLf
    s = s & "MakeSureParameterExists ""Ldir"", ""133""" & vbLf
    s = s & "MakeSureParameterExists ""sr"", ""61""" & vbLf
    s = s & "MakeSureParameterExists ""sd"", ""50""" & vbLf
    s = s & "MakeSureParameterExists ""r"", ""1""" & vbLf
    s = s & "MakeSureParameterExists ""g"", ""2""" & vbLf
    AddToHistory "define parameters", s

    s = ""
    s = s & "Solver.FrequencyRange ""0.7"", ""1.2""" & vbLf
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
    s = s & "    .Zmin ""expanded open""" & vbLf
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
    s = s & "    .Name ""Reflektor""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""PEC""" & vbLf
    s = s & "    .OuterRadius ""r""" & vbLf
    s = s & "    .InnerRadius ""0""" & vbLf
    s = s & "    .Axis ""z""" & vbLf
    s = s & "    .Zrange ""-Lr/2"", ""Lr/2""" & vbLf
    s = s & "    .Xcenter ""-sr""" & vbLf
    s = s & "    .Ycenter ""0""" & vbLf
    s = s & "    .Segments ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "reflektor", s

    s = ""
    s = s & "With Cylinder" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Atas""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""PEC""" & vbLf
    s = s & "    .OuterRadius ""r""" & vbLf
    s = s & "    .InnerRadius ""0""" & vbLf
    s = s & "    .Axis ""z""" & vbLf
    s = s & "    .Zrange ""g/2"", ""Ld/2""" & vbLf
    s = s & "    .Xcenter ""0""" & vbLf
    s = s & "    .Ycenter ""0""" & vbLf
    s = s & "    .Segments ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "With Cylinder" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Bawah""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""PEC""" & vbLf
    s = s & "    .OuterRadius ""r""" & vbLf
    s = s & "    .InnerRadius ""0""" & vbLf
    s = s & "    .Axis ""z""" & vbLf
    s = s & "    .Zrange ""-Ld/2"", ""-g/2""" & vbLf
    s = s & "    .Xcenter ""0""" & vbLf
    s = s & "    .Ycenter ""0""" & vbLf
    s = s & "    .Segments ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "driven", s

    s = ""
    s = s & "With Cylinder" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Direktor""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""PEC""" & vbLf
    s = s & "    .OuterRadius ""r""" & vbLf
    s = s & "    .InnerRadius ""0""" & vbLf
    s = s & "    .Axis ""z""" & vbLf
    s = s & "    .Zrange ""-Ldir/2"", ""Ldir/2""" & vbLf
    s = s & "    .Xcenter ""sd""" & vbLf
    s = s & "    .Ycenter ""0""" & vbLf
    s = s & "    .Segments ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "direktor", s

    s = ""
    s = s & "With DiscretePort" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .PortNumber ""1""" & vbLf
    s = s & "    .Type ""SParameter""" & vbLf
    s = s & "    .Label """"" & vbLf
    s = s & "    .Impedance ""50.0""" & vbLf
    s = s & "    .Voltage ""1.0""" & vbLf
    s = s & "    .Current ""1.0""" & vbLf
    s = s & "    .SetP1 ""False"", ""0"", ""0"", ""-g/2""" & vbLf
    s = s & "    .SetP2 ""False"", ""0"", ""0"", ""g/2""" & vbLf
    s = s & "    .InvertDirection ""False""" & vbLf
    s = s & "    .LocalCoordinates ""False""" & vbLf
    s = s & "    .Monitor ""True""" & vbLf
    s = s & "    .Radius ""0.0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "port 1", s

    s = ""
    s = s & "With Monitor" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""farfield (f=0.921)""" & vbLf
    s = s & "    .Domain ""Frequency""" & vbLf
    s = s & "    .FieldType ""Farfield""" & vbLf
    s = s & "    .MonitorValue ""0.921""" & vbLf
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
    s = s & "    .AutoNormImpedance ""True""" & vbLf
    s = s & "    .NormingImpedance ""50""" & vbLf
    s = s & "End With" & vbLf
    s = s & "Plot.ZoomToStructure" & vbLf
    AddToHistory "solver", s

End Sub
