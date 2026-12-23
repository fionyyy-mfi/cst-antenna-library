'#Language "WWB-COM"
' Vivaldi antipodal UWB, FR4 1,6 mm, feed mikrostrip dengan ground meruncing.
' Status: disimulasi di CST 2025, S11 < -10 dB dari 2,34 sampai 9 GHz (batas simulasi).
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
    s = s & "MakeSureParameterExists ""h"", ""1.6""" & vbLf
    s = s & "MakeSureParameterExists ""t"", ""0.035""" & vbLf
    s = s & "MakeSureParameterExists ""Wf"", ""3.1""" & vbLf
    s = s & "MakeSureParameterExists ""W"", ""80""" & vbLf
    s = s & "MakeSureParameterExists ""Lf"", ""25""" & vbLf
    s = s & "MakeSureParameterExists ""Lt"", ""75""" & vbLf
    s = s & "MakeSureParameterExists ""ri"", ""0.05""" & vbLf
    s = s & "MakeSureParameterExists ""Lo"", ""20""" & vbLf
    s = s & "MakeSureParameterExists ""ro"", ""0.1837""" & vbLf
    s = s & "MakeSureParameterExists ""Wg"", ""30""" & vbLf
    s = s & "MakeSureParameterExists ""c1"", ""(W/2+Wf/2)/(exp(ri*Lt)-1)""" & vbLf
    s = s & "MakeSureParameterExists ""c2"", ""(W/2-Wf/2)/(exp(ro*Lo)-1)""" & vbLf
    AddToHistory "define parameters", s

    s = ""
    s = s & "Solver.FrequencyRange ""1.0"", ""9.0""" & vbLf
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
    s = s & "    .Name ""FR4""" & vbLf
    s = s & "    .Folder """"" & vbLf
    s = s & "    .FrqType ""all""" & vbLf
    s = s & "    .Type ""Normal""" & vbLf
    s = s & "    .SetMaterialUnit ""GHz"", ""mm""" & vbLf
    s = s & "    .Epsilon ""4.3""" & vbLf
    s = s & "    .Mu ""1.0""" & vbLf
    s = s & "    .Kappa ""0.0""" & vbLf
    s = s & "    .TanD ""0.025""" & vbLf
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
    s = s & "    .ThermalConductivity ""0.3""" & vbLf
    s = s & "    .SetActiveMaterial ""all""" & vbLf
    s = s & "    .Colour ""0.55"", ""0.75"", ""0.45""" & vbLf
    s = s & "    .Wireframe ""False""" & vbLf
    s = s & "    .Transparency ""0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "define material: FR4", s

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
    s = s & "    .Name ""Substrate""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""FR4""" & vbLf
    s = s & "    .Xrange ""-W/2"", ""W/2""" & vbLf
    s = s & "    .Yrange ""0"", ""Lf+Lt""" & vbLf
    s = s & "    .Zrange ""0"", ""h""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "substrate", s

    s = ""
    s = s & "With Extrude" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Atas""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Mode ""Pointlist""" & vbLf
    s = s & "    .Height ""t""" & vbLf
    s = s & "    .Twist ""0.0""" & vbLf
    s = s & "    .Taper ""0.0""" & vbLf
    s = s & "    .Origin ""0.0"", ""0.0"", ""h""" & vbLf
    s = s & "    .Uvector ""1.0"", ""0.0"", ""0.0""" & vbLf
    s = s & "    .Vvector ""0.0"", ""1.0"", ""0.0""" & vbLf
    s = s & "    .Point ""(c1*exp(ri*Lt*0)-c1-Wf/2)"", ""Lf+Lt*0""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.05)-c1-Wf/2)"", ""Lf+Lt*0.05""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.1)-c1-Wf/2)"", ""Lf+Lt*0.1""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.15)-c1-Wf/2)"", ""Lf+Lt*0.15""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.2)-c1-Wf/2)"", ""Lf+Lt*0.2""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.25)-c1-Wf/2)"", ""Lf+Lt*0.25""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.3)-c1-Wf/2)"", ""Lf+Lt*0.3""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.35)-c1-Wf/2)"", ""Lf+Lt*0.35""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.4)-c1-Wf/2)"", ""Lf+Lt*0.4""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.45)-c1-Wf/2)"", ""Lf+Lt*0.45""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.5)-c1-Wf/2)"", ""Lf+Lt*0.5""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.55)-c1-Wf/2)"", ""Lf+Lt*0.55""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.6)-c1-Wf/2)"", ""Lf+Lt*0.6""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.65)-c1-Wf/2)"", ""Lf+Lt*0.65""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.7)-c1-Wf/2)"", ""Lf+Lt*0.7""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.75)-c1-Wf/2)"", ""Lf+Lt*0.75""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.8)-c1-Wf/2)"", ""Lf+Lt*0.8""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.85)-c1-Wf/2)"", ""Lf+Lt*0.85""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.9)-c1-Wf/2)"", ""Lf+Lt*0.9""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0.95)-c1-Wf/2)"", ""Lf+Lt*0.95""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*1)-c1-Wf/2)"", ""Lf+Lt*1""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*1)-c2+Wf/2)"", ""Lf+Lo*1""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.95)-c2+Wf/2)"", ""Lf+Lo*0.95""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.9)-c2+Wf/2)"", ""Lf+Lo*0.9""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.85)-c2+Wf/2)"", ""Lf+Lo*0.85""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.8)-c2+Wf/2)"", ""Lf+Lo*0.8""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.75)-c2+Wf/2)"", ""Lf+Lo*0.75""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.7)-c2+Wf/2)"", ""Lf+Lo*0.7""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.65)-c2+Wf/2)"", ""Lf+Lo*0.65""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.6)-c2+Wf/2)"", ""Lf+Lo*0.6""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.55)-c2+Wf/2)"", ""Lf+Lo*0.55""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.5)-c2+Wf/2)"", ""Lf+Lo*0.5""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.45)-c2+Wf/2)"", ""Lf+Lo*0.45""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.4)-c2+Wf/2)"", ""Lf+Lo*0.4""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.35)-c2+Wf/2)"", ""Lf+Lo*0.35""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.3)-c2+Wf/2)"", ""Lf+Lo*0.3""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.25)-c2+Wf/2)"", ""Lf+Lo*0.25""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.2)-c2+Wf/2)"", ""Lf+Lo*0.2""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.15)-c2+Wf/2)"", ""Lf+Lo*0.15""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.1)-c2+Wf/2)"", ""Lf+Lo*0.1""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0.05)-c2+Wf/2)"", ""Lf+Lo*0.05""" & vbLf
    s = s & "    .LineTo ""(c2*exp(ro*Lo*0)-c2+Wf/2)"", ""Lf+Lo*0""" & vbLf
    s = s & "    .LineTo ""Wf/2"", ""0""" & vbLf
    s = s & "    .LineTo ""-Wf/2"", ""0""" & vbLf
    s = s & "    .LineTo ""(c1*exp(ri*Lt*0)-c1-Wf/2)"", ""Lf+Lt*0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "lengan atas", s

    s = ""
    s = s & "With Extrude" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""Bawah""" & vbLf
    s = s & "    .Component ""Antenna""" & vbLf
    s = s & "    .Material ""Copper (annealed)""" & vbLf
    s = s & "    .Mode ""Pointlist""" & vbLf
    s = s & "    .Height ""t""" & vbLf
    s = s & "    .Twist ""0.0""" & vbLf
    s = s & "    .Taper ""0.0""" & vbLf
    s = s & "    .Origin ""0.0"", ""0.0"", ""-t""" & vbLf
    s = s & "    .Uvector ""1.0"", ""0.0"", ""0.0""" & vbLf
    s = s & "    .Vvector ""0.0"", ""1.0"", ""0.0""" & vbLf
    s = s & "    .Point ""-(c1*exp(ri*Lt*0)-c1-Wf/2)"", ""Lf+Lt*0""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.05)-c1-Wf/2)"", ""Lf+Lt*0.05""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.1)-c1-Wf/2)"", ""Lf+Lt*0.1""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.15)-c1-Wf/2)"", ""Lf+Lt*0.15""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.2)-c1-Wf/2)"", ""Lf+Lt*0.2""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.25)-c1-Wf/2)"", ""Lf+Lt*0.25""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.3)-c1-Wf/2)"", ""Lf+Lt*0.3""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.35)-c1-Wf/2)"", ""Lf+Lt*0.35""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.4)-c1-Wf/2)"", ""Lf+Lt*0.4""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.45)-c1-Wf/2)"", ""Lf+Lt*0.45""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.5)-c1-Wf/2)"", ""Lf+Lt*0.5""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.55)-c1-Wf/2)"", ""Lf+Lt*0.55""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.6)-c1-Wf/2)"", ""Lf+Lt*0.6""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.65)-c1-Wf/2)"", ""Lf+Lt*0.65""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.7)-c1-Wf/2)"", ""Lf+Lt*0.7""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.75)-c1-Wf/2)"", ""Lf+Lt*0.75""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.8)-c1-Wf/2)"", ""Lf+Lt*0.8""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.85)-c1-Wf/2)"", ""Lf+Lt*0.85""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.9)-c1-Wf/2)"", ""Lf+Lt*0.9""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0.95)-c1-Wf/2)"", ""Lf+Lt*0.95""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*1)-c1-Wf/2)"", ""Lf+Lt*1""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*1)-c2+Wf/2)"", ""Lf+Lo*1""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.95)-c2+Wf/2)"", ""Lf+Lo*0.95""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.9)-c2+Wf/2)"", ""Lf+Lo*0.9""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.85)-c2+Wf/2)"", ""Lf+Lo*0.85""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.8)-c2+Wf/2)"", ""Lf+Lo*0.8""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.75)-c2+Wf/2)"", ""Lf+Lo*0.75""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.7)-c2+Wf/2)"", ""Lf+Lo*0.7""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.65)-c2+Wf/2)"", ""Lf+Lo*0.65""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.6)-c2+Wf/2)"", ""Lf+Lo*0.6""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.55)-c2+Wf/2)"", ""Lf+Lo*0.55""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.5)-c2+Wf/2)"", ""Lf+Lo*0.5""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.45)-c2+Wf/2)"", ""Lf+Lo*0.45""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.4)-c2+Wf/2)"", ""Lf+Lo*0.4""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.35)-c2+Wf/2)"", ""Lf+Lo*0.35""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.3)-c2+Wf/2)"", ""Lf+Lo*0.3""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.25)-c2+Wf/2)"", ""Lf+Lo*0.25""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.2)-c2+Wf/2)"", ""Lf+Lo*0.2""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.15)-c2+Wf/2)"", ""Lf+Lo*0.15""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.1)-c2+Wf/2)"", ""Lf+Lo*0.1""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0.05)-c2+Wf/2)"", ""Lf+Lo*0.05""" & vbLf
    s = s & "    .LineTo ""-(c2*exp(ro*Lo*0)-c2+Wf/2)"", ""Lf+Lo*0""" & vbLf
    s = s & "    .LineTo ""-Wg/2"", ""0""" & vbLf
    s = s & "    .LineTo ""Wg/2"", ""0""" & vbLf
    s = s & "    .LineTo ""-(c1*exp(ri*Lt*0)-c1-Wf/2)"", ""Lf+Lt*0""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    AddToHistory "lengan bawah", s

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
    s = s & "    .Xrange ""0-(Wf/2+4*h)"", ""0+(Wf/2+4*h)""" & vbLf
    s = s & "    .Yrange ""0"", ""0""" & vbLf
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
    s = s & "    .Name ""farfield (f=3)""" & vbLf
    s = s & "    .Domain ""Frequency""" & vbLf
    s = s & "    .FieldType ""Farfield""" & vbLf
    s = s & "    .MonitorValue ""3""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "With Monitor" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""farfield (f=5)""" & vbLf
    s = s & "    .Domain ""Frequency""" & vbLf
    s = s & "    .FieldType ""Farfield""" & vbLf
    s = s & "    .MonitorValue ""5""" & vbLf
    s = s & "    .Create" & vbLf
    s = s & "End With" & vbLf
    s = s & "" & vbLf
    s = s & "With Monitor" & vbLf
    s = s & "    .Reset" & vbLf
    s = s & "    .Name ""farfield (f=7)""" & vbLf
    s = s & "    .Domain ""Frequency""" & vbLf
    s = s & "    .FieldType ""Farfield""" & vbLf
    s = s & "    .MonitorValue ""7""" & vbLf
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
