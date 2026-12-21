Attribute VB_Name = "DrawingTool"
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
    Dim ext As Variant, code As Long
    If doc.GetType <> 3 Then Err.Raise 5, , "Activate a drawing."
    doc.ClearSelection2 True
    ' ModelDoc2.SaveAs3 returns an error bit field. Zero indicates success.
    For Each ext In Array(".pdf", ".dwg")
        code = doc.SaveAs3(fileBase & ext, 0, 1)
        If code <> 0 Then Err.Raise 5, , "Release failed " & ext & " code " & code
    Next ext
    Exit Sub
Failed:
    MsgBox Err.Description, vbExclamation
End Sub
