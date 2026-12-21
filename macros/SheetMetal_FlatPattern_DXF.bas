Attribute VB_Name = "SheetMetalTool"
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
    Dim part As SldWorks.PartDoc
    Dim alignment As Variant, views As Variant
    If doc.GetType <> 1 Then Err.Raise 5, , "Select a sheet metal part."
    Set part = doc
    doc.ClearSelection2 True
    ' Action 1 exports sheet metal. Mask 1 keeps only flat geometry.
    If Not part.ExportToDWG2(fileBase & ".dxf", path, 1, True, alignment, False, False, 1, views) Then
        Err.Raise 5, , "Cannot flatten this part."
    End If
    Exit Sub
Failed:
    MsgBox Err.Description, vbExclamation
End Sub
