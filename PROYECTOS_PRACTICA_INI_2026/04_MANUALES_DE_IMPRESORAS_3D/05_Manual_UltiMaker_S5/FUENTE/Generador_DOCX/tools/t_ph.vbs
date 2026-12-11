Option Explicit
Dim word, doc, cc, r
Set word = CreateObject("Word.Application")
word.Visible = False
Set doc = word.Documents.Add
Set r = doc.Range(0, 0)
Set cc = doc.ContentControls.Add(1, r)
On Error Resume Next
cc.SetPlaceholderText , , "Uno"
WScript.Echo "A: " & Err.Number & " " & Err.Description : Err.Clear
cc.SetPlaceholderText , , CStr("Dos")
WScript.Echo "B: " & Err.Number & " " & Err.Description : Err.Clear
cc.SetPlaceholderText Nothing, Nothing, "Tres"
WScript.Echo "C: " & Err.Number & " " & Err.Description : Err.Clear
cc.SetPlaceholderText Null, Null, "Cuatro"
WScript.Echo "D: " & Err.Number & " " & Err.Description : Err.Clear
WScript.Echo "placeholder now: " & cc.PlaceholderText.Value & " showing=" & cc.ShowingPlaceholderText
doc.Close 0
word.Quit
