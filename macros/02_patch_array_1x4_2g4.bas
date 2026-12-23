'#Language "WWB-COM"
' Array 1x4 patch 2,4 GHz, satu port per elemen, jarak d = 0,5 lambda.
' Status: disimulasi di CST 2025. Elemen 01 dengan Lp 40,57 (di array, 40,98 beresonansi di 2,376 GHz).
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
    s = s & "MakeSureParameterExists ""h"", ""1.575""" & vbLf
    s = s & "MakeSureParameterExists ""t"", ""0.035""" & vbLf
    s = s & "MakeSureParameterExists ""Wp"", ""49.38""" & vbLf
    s = s & "MakeSureParameterExists ""Lp"", ""40.57""" & vbLf
    s = s & "MakeSureParameterExists ""Wf"", ""4.96""" & vbLf
    s = s & "MakeSureParameterExists ""y0"", ""14""" & vbLf
    s = s & "MakeSureParameterExists ""g"", ""1.5""" & vbLf
    s = s & "MakeSureParameterExists ""d"", ""62.5""" & vbLf
    s = s & "MakeSureParameterExists ""Ws"", ""3*d+Wp+33""" & vbLf
    s = s & "MakeSureParameterExists ""Ls"", ""80""" & vbLf
    AddToHistory "define parameters", s

    s = ""
    s = s & "Solver.FrequencyRange ""1.8"", ""3.0""" & vbLf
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
    s = s & "    .Yrange ""-Ls/2"", ""Ls/2""" & vbLf
    s = s & "    .Zrange ""-t"", ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Substrate""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Rogers RT-duroid 5880 (lossy)""" & vbLf
    s = s & "    .Xrange ""-Ws/2"", ""Ws/2""" & vbLf
    s = s & "    .Yrange ""-Ls/2"", ""Ls/2""" & vbLf
    s = s & "    .Zrange ""0"", ""h""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "ground dan substrate", s

    s = ""
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Patch1""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""-1.5*d-Wp/2"", ""-1.5*d+Wp/2""" & vbLf
    s = s & "    .Yrange ""-Lp/2"", ""Lp/2""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Cut1""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Vacuum""" & vbLf
    s = s & "    .Xrange ""-1.5*d-(Wf/2+g)"", ""-1.5*d+(Wf/2+g)""" & vbLf
    s = s & "    .Yrange ""-Lp/2"", ""-Lp/2+y0""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "Solid.Subtract ""Antenna:Patch1"", ""Antenna:Cut1""" & vbLf
    s = s & "" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Feed1""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""-1.5*d-Wf/2"", ""-1.5*d+Wf/2""" & vbLf
    s = s & "    .Yrange ""-Ls/2"", ""-Lp/2+y0""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "Solid.Add ""Antenna:Patch1"", ""Antenna:Feed1""" & vbLf
    AddToHistory "patch 1", s

    s = ""
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Patch2""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""-0.5*d-Wp/2"", ""-0.5*d+Wp/2""" & vbLf
    s = s & "    .Yrange ""-Lp/2"", ""Lp/2""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Cut2""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Vacuum""" & vbLf
    s = s & "    .Xrange ""-0.5*d-(Wf/2+g)"", ""-0.5*d+(Wf/2+g)""" & vbLf
    s = s & "    .Yrange ""-Lp/2"", ""-Lp/2+y0""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "Solid.Subtract ""Antenna:Patch2"", ""Antenna:Cut2""" & vbLf
    s = s & "" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Feed2""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""-0.5*d-Wf/2"", ""-0.5*d+Wf/2""" & vbLf
    s = s & "    .Yrange ""-Ls/2"", ""-Lp/2+y0""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "Solid.Add ""Antenna:Patch2"", ""Antenna:Feed2""" & vbLf
    AddToHistory "patch 2", s

    s = ""
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Patch3""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""0.5*d-Wp/2"", ""0.5*d+Wp/2""" & vbLf
    s = s & "    .Yrange ""-Lp/2"", ""Lp/2""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Cut3""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Vacuum""" & vbLf
    s = s & "    .Xrange ""0.5*d-(Wf/2+g)"", ""0.5*d+(Wf/2+g)""" & vbLf
    s = s & "    .Yrange ""-Lp/2"", ""-Lp/2+y0""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "Solid.Subtract ""Antenna:Patch3"", ""Antenna:Cut3""" & vbLf
    s = s & "" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Feed3""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""0.5*d-Wf/2"", ""0.5*d+Wf/2""" & vbLf
    s = s & "    .Yrange ""-Ls/2"", ""-Lp/2+y0""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "Solid.Add ""Antenna:Patch3"", ""Antenna:Feed3""" & vbLf
    AddToHistory "patch 3", s

    s = ""
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Patch4""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""1.5*d-Wp/2"", ""1.5*d+Wp/2""" & vbLf
    s = s & "    .Yrange ""-Lp/2"", ""Lp/2""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Cut4""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Vacuum""" & vbLf
    s = s & "    .Xrange ""1.5*d-(Wf/2+g)"", ""1.5*d+(Wf/2+g)""" & vbLf
    s = s & "    .Yrange ""-Lp/2"", ""-Lp/2+y0""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "Solid.Subtract ""Antenna:Patch4"", ""Antenna:Cut4""" & vbLf
    s = s & "" & vbLf
    s = s & "With Brick" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Feed4""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Xrange ""1.5*d-Wf/2"", ""1.5*d+Wf/2""" & vbLf
    s = s & "    .Yrange ""-Ls/2"", ""-Lp/2+y0""" & vbLf
    s = s & "    .Zrange ""h"", ""h+t""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "Solid.Add ""Antenna:Patch4"", ""Antenna:Feed4""" & vbLf
    AddToHistory "patch 4", s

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
    s = s & "    .Xrange ""-1.5*d-(Wf/2+4*h)"", ""-1.5*d+(Wf/2+4*h)""" & vbLf
    s = s & "    .Yrange ""-Ls/2"", ""-Ls/2""" & vbLf
    s = s & "    .Zrange ""-t"", ""6*h""" & vbLf
    s = s & "    .XrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .YrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .ZrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .SingleEnded ""False""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "port 1", s

    s = ""
    s = s & "With Port" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .PortNumber ""2""" & vbLf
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
    s = s & "    .Xrange ""-0.5*d-(Wf/2+4*h)"", ""-0.5*d+(Wf/2+4*h)""" & vbLf
    s = s & "    .Yrange ""-Ls/2"", ""-Ls/2""" & vbLf
    s = s & "    .Zrange ""-t"", ""6*h""" & vbLf
    s = s & "    .XrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .YrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .ZrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .SingleEnded ""False""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "port 2", s

    s = ""
    s = s & "With Port" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .PortNumber ""3""" & vbLf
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
    s = s & "    .Xrange ""0.5*d-(Wf/2+4*h)"", ""0.5*d+(Wf/2+4*h)""" & vbLf
    s = s & "    .Yrange ""-Ls/2"", ""-Ls/2""" & vbLf
    s = s & "    .Zrange ""-t"", ""6*h""" & vbLf
    s = s & "    .XrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .YrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .ZrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .SingleEnded ""False""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "port 3", s

    s = ""
    s = s & "With Port" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .PortNumber ""4""" & vbLf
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
    s = s & "    .Xrange ""1.5*d-(Wf/2+4*h)"", ""1.5*d+(Wf/2+4*h)""" & vbLf
    s = s & "    .Yrange ""-Ls/2"", ""-Ls/2""" & vbLf
    s = s & "    .Zrange ""-t"", ""6*h""" & vbLf
    s = s & "    .XrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .YrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .ZrangeAdd ""0.0"", ""0.0""" & vbLf
    s = s & "    .SingleEnded ""False""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "port 4", s

    s = ""
    s = s & "With Monitor" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""farfield (f=2.4)""" & vbLf
    s = s & "    .Domain ""Frequency""" & vbLf
    s = s & "    .FieldType ""Farfield""" & vbLf
    s = s & "    .MonitorValue ""2.4""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "monitor", s

    s = ""
    s = s & "With Solver" & vbLf
    s = s & "    .Method ""Hexahedral""" & vbLf
    s = s & "    .SteadyStateLimit ""-40""" & vbLf
    s = s & "    .MeshAdaption ""False""" & vbLf
    s = s & "    .CalculateModesOnly ""False""" & vbLf
    s = s & "    .StimulationPort ""All""" & vbLf
    s = s & "    .StimulationMode ""All""" & vbLf
    s = s & "    .AutoNormImpedance ""True""" & vbLf
    s = s & "    .NormingImpedance ""50""" & vbLf
    s = s & "End With" & vbLf
    s = s & "Plot.ZoomToStructure" & vbLf
    AddToHistory "solver", s

End Sub
