' Penghubung ke CST 2020 ke bawah lewat COM. Dijalankan oleh cst_lama.py, satu perintah di perintah.txt per baris masukan.
Option Explicit
Dim fso, cst, proyek, isi, balasan
Set fso = CreateObject("Scripting.FileSystemObject")
Set proyek = CreateObject("Scripting.Dictionary")
On Error Resume Next
Set cst = CreateObject(WScript.Arguments(0))
If Err.Number <> 0 Then
    WScript.StdOut.WriteLine "GALAT CST tidak bisa dibuka: " & Err.Description
    WScript.Quit 1
End If
cst.SetQuietMode True
Err.Clear
WScript.StdOut.WriteLine "OK"
Do Until WScript.StdIn.AtEndOfStream
    WScript.StdIn.ReadLine
    Err.Clear
    Kerjakan
    If Err.Number <> 0 Then
        balasan = "GALAT " & Replace(Replace(Err.Description, vbCr, " "), vbLf, " ") & " (" & Err.Number & ")"
    Else
        balasan = "OK"
    End If
    WScript.StdOut.WriteLine balasan
Loop
cst.SetQuietMode False

' Galat di dalam sini langsung kembali ke pemanggil, lalu dilaporkan ke Python.
Sub Kerjakan()
    On Error GoTo 0
    Dim f, op, n, p, x
    Set f = fso.OpenTextFile("perintah.txt", 1, False, -1)
    op = f.ReadLine
    n = f.ReadLine
    x = f.ReadLine
    isi = ""
    If Not f.AtEndOfStream Then isi = f.ReadAll
    f.Close
    If op = "baru" Then
        proyek.Add n, cst.NewMWS
        Exit Sub
    End If
    Set p = proyek.Item(n)
    Select Case op
        Case "riwayat"
            x = p.AddToHistory(x, isi)
            If VarType(x) = vbBoolean Then
                If Not x Then Err.Raise 1000, "CST", "perintah ini ditolak CST"
            End If
        Case "simpan"
            If x = "" Then
                p.Save
            Else
                p.SaveAs x, True
            End If
        Case "jalan"
            Set x = p.Solver
            x.Start
        Case "skrip"
            p.RunScript x
        Case "tutup"
            proyek.Remove n
            p.Quit
    End Select
End Sub
