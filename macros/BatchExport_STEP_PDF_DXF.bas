Attribute VB_Name = "BatchExportTool"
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
    Dim formats As Variant, ext As Variant, errors As Long, warnings As Long
    ' Export the entire active model or both drawing release formats.
    If doc.GetType = 3 Then
        formats = Array(".pdf", ".dxf")
    Else
        formats = Array(".step")
    End If
    doc.ClearSelection2 True
    For Each ext In formats
        If Not doc.Extension.SaveAs(fileBase & ext, 0, 1, Nothing, errors, warnings) Then
            Err.Raise vbObjectError + 2, , "Export failed " & ext & " code " & errors
        End If
    Next ext
    Exit Sub
Failed:
    MsgBox Err.Description, vbExclamation
End Sub
