Attribute VB_Name = "CustomPropsTool"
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
    Dim props As SldWorks.CustomPropertyManager, stem As String, pos As Long
    ' Split at the last underscore. Preserve existing properties.
    stem = Mid$(fileBase, InStrRev(fileBase, "\") + 1)
    pos = InStrRev(stem, "_")
    If pos < 2 Or pos = Len(stem) Then Err.Raise 5, , "Expected PartNo_Revision."
    Set props = doc.Extension.CustomPropertyManager("")
    If props.Add3("PartNo", 30, Left$(stem, pos - 1), 0) <> 0 Then Err.Raise 5, , "Check PartNo."
    If props.Add3("Revision", 30, Mid$(stem, pos + 1), 0) <> 0 Then Err.Raise 5, , "Check Revision."
    Exit Sub
Failed:
    MsgBox Err.Description, vbExclamation
End Sub
