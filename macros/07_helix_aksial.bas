'#Language "WWB-COM"
' Antena helical mode aksial 5 lilitan (RHCP), 437 MHz, status: disimulasi di CST 2025.
' Dimensi awal dari tools/helix_calc.py 437 (lambda = 686,02 mm).
' Jalankan di project CST MWS BARU yang kosong. Satuan mm dan GHz.
'
' Pilihan geometri: AnalyticalCurve + Circle + SweepCurve (solid 3D tembaga).
' Di CST VBA tidak ada objek primitif "Helix" tersendiri (tombol GUI Curves > Helix
' menghasilkan kurva analitik/spline). AnalyticalCurve + SweepCurve dipilih karena:
'   1. Sepenuhnya parametrik lewat Parameter List (ubah Dh, S, N, rw lalu tekan F7).
'   2. Menghasilkan konduktor solid 3D, lebih stabil di Hexahedral Time Domain Solver
'      dan tersambung langsung ke riser/transformer dibanding model thin Wire.
'
' Feed 50 ohm & matching:
' Impedansi input helical mode aksial ~140 ohm (rumus Kraus). Untuk mencocokkan ke
' port 50 ohm, dipakai transformer 1/4 lambda berupa strip udara di atas ground plane
' dengan Zt = sqrt(50 * 140) ~ 83,7 ohm (Hammerstad udara: Wt/ht ~ 2,23 -> Wt = 22,3 mm
' pada ht = 10 mm, panjang Lt = 171,51 mm). DiscretePort 50 ohm diletakkan di ujung
' input strip (dari ground z = 0 ke bawah strip z = ht), ujung lain naik lewat silinder
' Riser ke pangkal helix (z = h_feed).
'
' shortcut: catuan memakai DiscretePort + strip udara tanpa model konektor koaksial
' SMA/N-type; ganti ke port waveguide koaksial saat masuk tahap desain fabrikasi.
' shortcut: lebar Wt dan panjang Lt dihitung dari impedansi ideal 140 ohm tanpa efek
' kopling lilitan pertama; lakukan tuning Wt, Lt, dan ht di CST setelah simulasi awal.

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
    s = s & "MakeSureParameterExists ""Dh"", ""218.37""" & vbLf
    s = s & "MakeSureParameterExists ""S"", ""171.51""" & vbLf
    s = s & "MakeSureParameterExists ""N"", ""5""" & vbLf
    s = s & "MakeSureParameterExists ""rw"", ""2.5""" & vbLf
    s = s & "MakeSureParameterExists ""Dg"", ""514.52""" & vbLf
    s = s & "MakeSureParameterExists ""tg"", ""2""" & vbLf
    s = s & "MakeSureParameterExists ""Lt"", ""171.51""" & vbLf
    s = s & "MakeSureParameterExists ""Wt"", ""22.3""" & vbLf
    s = s & "MakeSureParameterExists ""ht"", ""10""" & vbLf
    s = s & "MakeSureParameterExists ""ts"", ""1""" & vbLf
    s = s & "MakeSureParameterExists ""h_feed"", ""15""" & vbLf
    AddToHistory "define parameters", s

    s = ""
    s = s & "Solver.FrequencyRange ""0.3"", ""0.6""" & vbLf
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
    s = s & "With Material" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Copper (annealed)""" & vbLf
    s = s & "    .Folder """"" & vbLf
    s = s & "    .FrqType ""static""" & vbLf
    s = s & "    .Type ""Normal""" & vbLf
    s = s & "    .SetMaterialUnit ""Hz"", ""mm""" & vbLf
    s = s & "    .Epsilon ""1""" & vbLf
    s = s & "    .Mu ""1.0""" & vbLf
    s = s & "    .Kappa ""5.8e+007""" & vbLf
    s = s & "    .TanD ""0.0""" & vbLf
    s = s & "    .TanDFreq ""0.0""" & vbLf
    s = s & "    .TanDGiven ""False""" & vbLf
    s = s & "    .TanDModel ""ConstTanD""" & vbLf
    s = s & "    .KappaM ""0""" & vbLf
    s = s & "    .TanDM ""0.0""" & vbLf
    s = s & "    .TanDMFreq ""0.0""" & vbLf
    s = s & "    .TanDMGiven ""False""" & vbLf
    s = s & "    .TanDMModel ""ConstTanD""" & vbLf
    s = s & "    .DispModelEps ""None""" & vbLf
    s = s & "    .DispModelMu ""None""" & vbLf
    s = s & "    .DispersiveFittingSchemeEps ""Nth Order""" & vbLf
    s = s & "    .DispersiveFittingSchemeMu ""Nth Order""" & vbLf
    s = s & "    .UseGeneralDispersionEps ""False""" & vbLf
    s = s & "    .UseGeneralDispersionMu ""False""" & vbLf
    s = s & "    .FrqType ""all""" & vbLf
    s = s & "    .Type ""Lossy metal""" & vbLf
    s = s & "    .SetMaterialUnit ""GHz"", ""mm""" & vbLf
    s = s & "    .Mu ""1.0""" & vbLf
    s = s & "    .Kappa ""5.8e+007""" & vbLf
    s = s & "    .Rho ""8930.0""" & vbLf
    s = s & "    .ThermalType ""Normal""" & vbLf
    s = s & "    .ThermalConductivity ""401.0""" & vbLf
    s = s & "    .SpecificHeat ""390"", ""J/K/kg""" & vbLf
    s = s & "    .MetabolicRate ""0""" & vbLf
    s = s & "    .BloodFlow ""0""" & vbLf
    s = s & "    .VoxelConvection ""0""" & vbLf
    s = s & "    .MechanicsType ""Isotropic""" & vbLf
    s = s & "    .YoungsModulus ""120""" & vbLf
    s = s & "    .PoissonsRatio ""0.33""" & vbLf
    s = s & "    .ThermalExpansionRate ""17""" & vbLf
    s = s & "    .Colour ""1"", ""0.75"", ""0.1""" & vbLf
    s = s & "    .Wireframe ""False""" & vbLf
    s = s & "    .Reflection ""False""" & vbLf
    s = s & "    .Allowoutline ""True""" & vbLf
    s = s & "    .Transparentoutline ""False""" & vbLf
    s = s & "    .Transparency ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "define material: Copper", s

    ' Ground plane melingkar, diameter Dg >= 0,75 lambda (514,52 mm di 437 MHz)
    s = ""
    s = s & "With Cylinder" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Ground""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .OuterRadius ""Dg/2""" & vbLf
    s = s & "    .InnerRadius ""0""" & vbLf
    s = s & "    .Axis ""z""" & vbLf
    s = s & "    .Zrange ""-tg"", ""0""" & vbLf
    s = s & "    .Xcenter ""0""" & vbLf
    s = s & "    .Ycenter ""0""" & vbLf
    s = s & "    .Segments ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "ground plane", s

    ' Kurva analitik helix (RHCP ke arah +z) dan penampang kawat lingkaran
    s = ""
    s = s & "With AnalyticalCurve" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""helix_path""" & vbLf
    s = s & "    .Curve ""curve1""" & vbLf
    s = s & "    .LawX ""Dh/2*cos(2*pi*t)""" & vbLf
    s = s & "    .LawY ""Dh/2*sin(2*pi*t)""" & vbLf
    s = s & "    .LawZ ""h_feed+S*t""" & vbLf
    s = s & "    .ParameterRange ""0"", ""N""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    ' Penampang kawat harus tegak lurus awal lilitan (arah +y), jadi digambar di WCS lokal
    s = s & "With WCS" & vbLf
    s = s & "    .SetNormal ""0"", ""1"", ""0""" & vbLf
    s = s & "    .SetOrigin ""Dh/2"", ""0"", ""h_feed""" & vbLf
    s = s & "    .SetUVector ""1"", ""0"", ""0""" & vbLf
    s = s & "    .ActivateWCS ""local""" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "With Circle" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""helix_profile""" & vbLf
    s = s & "    .Curve ""curve2""" & vbLf
    s = s & "    .Radius ""rw""" & vbLf
    s = s & "    .Xcenter ""0""" & vbLf
    s = s & "    .Ycenter ""0""" & vbLf
    s = s & "    .Segments ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "With SweepCurve" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Helix""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Twistangle ""0.0""" & vbLf
    s = s & "    .Taperangle ""0.0""" & vbLf
    s = s & "    .ProjectProfileToPathAdvanced ""True""" & vbLf
    s = s & "    .CutEndOff ""True""" & vbLf
    s = s & "    .DeleteProfile ""True""" & vbLf
    s = s & "    .DeletePath ""True""" & vbLf
    s = s & "    .Path ""curve1:helix_path""" & vbLf
    s = s & "    .Curve ""curve2:helix_profile""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "WCS.ActivateWCS ""global""" & vbLf
    AddToHistory "helix wire", s

    ' Transformer 1/4 lambda (strip udara di atas ground) + pin riser ke pangkal helix
    s = ""
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Transformer""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""Dh/2-Lt"", ""Dh/2+rw""" & vbLf
    s = s & "    .Yrange ""-Wt/2"", ""Wt/2""" & vbLf
    s = s & "    .Zrange ""ht"", ""ht+ts""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "With Cylinder" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Riser""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .OuterRadius ""rw""" & vbLf
    s = s & "    .InnerRadius ""0""" & vbLf
    s = s & "    .Axis ""z""" & vbLf
    s = s & "    .Zrange ""ht"", ""h_feed""" & vbLf
    s = s & "    .Xcenter ""Dh/2""" & vbLf
    s = s & "    .Ycenter ""0""" & vbLf
    s = s & "    .Segments ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "Solid.Add ""Antenna:Helix"", ""Antenna:Riser""" & vbLf
    s = s & "Solid.Add ""Antenna:Helix"", ""Antenna:Transformer""" & vbLf
    AddToHistory "transformer dan feed riser", s

    ' Discrete port 50 ohm dari ground plane (z = 0) ke ujung input strip (z = ht)
    s = ""
    s = s & "With DiscretePort" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .PortNumber ""1""" & vbLf
    s = s & "    .Type ""SParameter""" & vbLf
    s = s & "    .Label """"" & vbLf
    s = s & "    .Impedance ""50.0""" & vbLf
    s = s & "    .Voltage ""1.0""" & vbLf
    s = s & "    .Current ""1.0""" & vbLf
    s = s & "    .SetP1 ""False"", ""Dh/2-Lt"", ""0"", ""0""" & vbLf
    s = s & "    .SetP2 ""False"", ""Dh/2-Lt"", ""0"", ""ht""" & vbLf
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
    s = s & "    .Name ""farfield (f=0.437)""" & vbLf
    s = s & "    .Domain ""Frequency""" & vbLf
    s = s & "    .FieldType ""Farfield""" & vbLf
    s = s & "    .MonitorValue ""0.437""" & vbLf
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
