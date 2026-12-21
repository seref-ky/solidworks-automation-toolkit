Attribute VB_Name = "MassTool"
Option Explicit

Public Sub main()
    On Error GoTo Failed
    Dim app As SldWorks.SldWorks, doc As SldWorks.ModelDoc2
    Dim path As String, fileBase As String
    Set app = Application.SldWorks
    Set doc = app.ActiveDoc
    If doc Is Nothing Then Err.Raise 5, , "Open a model first."
    path = doc.GetPathName
    If Len(path) = 0 Then Err.Raise 5, , "Save the model first."
    fileBase = Left$(path, InStrRev(path, ".") - 1)
    Dim part As SldWorks.PartDoc, mp As SldWorks.MassProperty
    Dim props As SldWorks.CustomPropertyManager, box As Variant
    Dim i As Long, size As Double, stock As String, dims As String
    If doc.GetType <> 1 Then Err.Raise 5, , "Activate a part."
    Set part = doc
    Set mp = doc.Extension.CreateMassProperty
    mp.UseSystemUnits = True
    box = part.GetPartBox(True)
    ' Approximate box in metres. Add 3 mm on each face.
    For i = 0 To 2
        size = 1000# * (box(i + 3) - box(i))
        If i > 0 Then
            dims = dims & " x "
            stock = stock & " x "
        End If
        dims = dims & Format$(size, "0.000")
        stock = stock & Format$(size + 6#, "0.000")
    Next i
    Set props = doc.Extension.CustomPropertyManager(doc.ConfigurationManager.ActiveConfiguration.Name)
    If props.Add3("MassKg", 30, CStr(mp.Mass), 2) <> 0 Then Err.Raise 5, , "Mass write failed."
    If props.Add3("BBoxMm", 30, dims, 2) <> 0 Then Err.Raise 5, , "Box write failed."
    If props.Add3("StockMm", 30, stock, 2) <> 0 Then Err.Raise 5, , "Stock write failed."
    Exit Sub
Failed:
    MsgBox Err.Description, vbExclamation
End Sub
