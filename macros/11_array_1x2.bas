'#Language "WWB-COM"
' Array patch 1x2 (baris x kolom), satu port 50 ohm, Rogers RT-duroid 5880 (lossy).
' GANTI FREKUENSI: ubah f0 (GHz) di Parameter List, tekan F7. Semua ukuran mengikuti.
' Status: disimulasi di CST 2025 pada f0 = 2,4 GHz (kL sudah dituning), hasil di README.
' Untuk frekuensi jauh lebih tinggi pakai h lebih tipis. Kalau resonansi meleset, kalikan kL dengan f_hasil / f0.
' Dibuat oleh tools/buat_array.py. Jalankan di project CST MWS BARU yang kosong. Satuan mm dan GHz.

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
    s = s & "MakeSureParameterExists ""f0"", ""2.4""" & vbLf
    s = s & "MakeSureParameterExists ""h"", ""1.575""" & vbLf
    s = s & "MakeSureParameterExists ""t"", ""0.035""" & vbLf
    s = s & "MakeSureParameterExists ""er"", ""2.2""" & vbLf
    s = s & "MakeSureParameterExists ""kL"", ""0.9733""" & vbLf
    s = s & "MakeSureParameterExists ""kW"", ""1""" & vbLf
    s = s & "MakeSureParameterExists ""ry"", ""0.2652""" & vbLf
    s = s & "MakeSureParameterExists ""lam0"", ""299.792458/f0""" & vbLf
    s = s & "MakeSureParameterExists ""Wp"", ""kW*lam0/2*sqr(2/(er+1))""" & vbLf
    s = s & "MakeSureParameterExists ""eeP"", ""(er+1)/2+(er-1)/2/sqr(1+12*h/Wp)""" & vbLf
    s = s & "MakeSureParameterExists ""dLp"", ""0.412*h*(eeP+0.3)*(Wp/h+0.264)/((eeP-0.258)*(Wp/h+0.8))""" & vbLf
    s = s & "MakeSureParameterExists ""Lp"", ""kL*(lam0/2/sqr(eeP)-2*dLp)""" & vbLf
    s = s & "MakeSureParameterExists ""y0"", ""ry*Lp""" & vbLf
    s = s & "MakeSureParameterExists ""g"", ""0.95*h""" & vbLf
    s = s & "MakeSureParameterExists ""w50"", ""3.0812*h""" & vbLf
    s = s & "MakeSureParameterExists ""w100"", ""0.8962*h""" & vbLf
    s = s & "MakeSureParameterExists ""dx"", ""0.75*lam0""" & vbLf
    s = s & "MakeSureParameterExists ""s1"", ""0.1*lam0""" & vbLf
    s = s & "MakeSureParameterExists ""yj"", ""-(Lp/2+s1)""" & vbLf
    s = s & "MakeSureParameterExists ""ybawah"", ""yj-0.15*lam0""" & vbLf
    s = s & "MakeSureParameterExists ""yatas"", ""Lp/2+0.15*lam0""" & vbLf
    s = s & "MakeSureParameterExists ""Ws"", ""2*dx""" & vbLf
    AddToHistory "define parameters", s

    s = ""
    s = s & "Solver.FrequencyRange ""0.8*f0"", ""1.2*f0""" & vbLf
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
    s = s & "    .Ymin ""open""" & vbLf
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
    s = s & "    .Name ""Rogers RT-duroid 5880 (lossy)""" & vbLf
    s = s & "    .Folder """"" & vbLf
    s = s & "    .FrqType ""all""" & vbLf
    s = s & "    .Type ""Normal""" & vbLf
    s = s & "    .SetMaterialUnit ""GHz"", ""mm""" & vbLf
    s = s & "    .Epsilon ""2.2""" & vbLf
    s = s & "    .Mu ""1.0""" & vbLf
    s = s & "    .Kappa ""0.0""" & vbLf
    s = s & "    .TanD ""0.0009""" & vbLf
    s = s & "    .TanDFreq ""10.0""" & vbLf
    s = s & "    .TanDGiven ""True""" & vbLf
    s = s & "    .TanDModel ""ConstTanD""" & vbLf
    s = s & "    .KappaM ""0.0""" & vbLf
    s = s & "    .TanDM ""0.0""" & vbLf
    s = s & "    .TanDMFreq ""0.0""" & vbLf
    s = s & "    .TanDMGiven ""False""" & vbLf
    s = s & "    .TanDMModel ""ConstKappa""" & vbLf
    s = s & "    .DispModelEps ""None""" & vbLf
    s = s & "    .DispModelMu ""None""" & vbLf
    s = s & "    .DispersiveFittingSchemeEps ""General 1st""" & vbLf
    s = s & "    .DispersiveFittingSchemeMu ""General 1st""" & vbLf
    s = s & "    .UseGeneralDispersionEps ""False""" & vbLf
    s = s & "    .UseGeneralDispersionMu ""False""" & vbLf
    s = s & "    .Rho ""0.0""" & vbLf
    s = s & "    .ThermalType ""Normal""" & vbLf
    s = s & "    .ThermalConductivity ""0.20""" & vbLf
    s = s & "    .SetActiveMaterial ""all""" & vbLf
    s = s & "    .Colour ""0.94"", ""0.82"", ""0.76""" & vbLf
    s = s & "    .Wireframe ""False""" & vbLf
    s = s & "    .Transparency ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "define material: RT5880", s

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

    s = ""
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Ground""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""-Ws/2"", ""Ws/2""" & vbLf
    s = s & "    .Yrange ""ybawah"", ""yatas""" & vbLf
    s = s & "    .Zrange ""-t"", ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Substrate""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Rogers RT-duroid 5880 (lossy)""" & vbLf
    s = s & "    .Xrange ""-Ws/2"", ""Ws/2""" & vbLf
    s = s & "    .Yrange ""ybawah"", ""yatas""" & vbLf
    s = s & "    .Zrange ""0"", ""h""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "ground dan substrate", s

    s = ""
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Patch11""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""(-0.5)*dx-Wp/2"", ""(-0.5)*dx+Wp/2""" & vbLf
    s = s & "    .Yrange ""0-Lp/2"", ""0+Lp/2""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Celah""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Vacuum""" & vbLf
    s = s & "    .Xrange ""(-0.5)*dx-w100/2-g"", ""(-0.5)*dx+w100/2+g""" & vbLf
    s = s & "    .Yrange ""0-Lp/2"", ""0-Lp/2+y0""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "Solid.Subtract ""Antenna:Patch11"", ""Antenna:Celah""" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Catu11""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""(-0.5)*dx-w100/2"", ""(-0.5)*dx+w100/2""" & vbLf
    s = s & "    .Yrange ""0-(Lp/2+s1)-w100/2"", ""0-Lp/2+y0""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Patch12""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""(0.5)*dx-Wp/2"", ""(0.5)*dx+Wp/2""" & vbLf
    s = s & "    .Yrange ""0-Lp/2"", ""0+Lp/2""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Celah""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Vacuum""" & vbLf
    s = s & "    .Xrange ""(0.5)*dx-w100/2-g"", ""(0.5)*dx+w100/2+g""" & vbLf
    s = s & "    .Yrange ""0-Lp/2"", ""0-Lp/2+y0""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "Solid.Subtract ""Antenna:Patch12"", ""Antenna:Celah""" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Catu12""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""(0.5)*dx-w100/2"", ""(0.5)*dx+w100/2""" & vbLf
    s = s & "    .Yrange ""0-(Lp/2+s1)-w100/2"", ""0-Lp/2+y0""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Datar1""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""-dx/2-w100/2"", ""dx/2+w100/2""" & vbLf
    s = s & "    .Yrange ""0-(Lp/2+s1)-w100/2"", ""0-(Lp/2+s1)+w100/2""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Masukan""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""0-w50/2"", ""0+w50/2""" & vbLf
    s = s & "    .Yrange ""ybawah"", ""yj""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "Solid.Add ""Antenna:Patch11"", ""Antenna:Catu11""" & vbLf
    s = s & "Solid.Add ""Antenna:Patch11"", ""Antenna:Patch12""" & vbLf
    s = s & "Solid.Add ""Antenna:Patch11"", ""Antenna:Catu12""" & vbLf
    s = s & "Solid.Add ""Antenna:Patch11"", ""Antenna:Datar1""" & vbLf
    s = s & "Solid.Add ""Antenna:Patch11"", ""Antenna:Masukan""" & vbLf
    AddToHistory "patch 1", s

    s = ""
    s = s & "With Port" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .PortNumber ""1""" & vbLf
    s = s & "    .Label """"" & vbLf
    s = s & "    .NumberOfModes ""1""" & vbLf
    s = s & "    .AdjustPolarization ""False""" & vbLf
    s = s & "    .PolarizationAngle ""0.0""" & vbLf
    s = s & "    .ReferencePlaneDistance ""0""" & vbLf
    s = s & "    .TextSize ""50""" & vbLf
    s = s & "    .Coordinates ""Free""" & vbLf
    s = s & "    .Orientation ""ymin""" & vbLf
    s = s & "    .PortOnBound ""True""" & vbLf
    s = s & "    .ClipPickedPortToBound ""False""" & vbLf
    s = s & "    .Xrange ""-(w50/2+4*h)"", ""w50/2+4*h""" & vbLf
    s = s & "    .Yrange ""ybawah"", ""ybawah""" & vbLf
    s = s & "    .Zrange ""-t"", ""6*h""" & vbLf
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
    s = s & "    .Name ""farfield (f0)""" & vbLf
    s = s & "    .Domain ""Frequency""" & vbLf
    s = s & "    .FieldType ""Farfield""" & vbLf
    s = s & "    .MonitorValue ""f0""" & vbLf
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
