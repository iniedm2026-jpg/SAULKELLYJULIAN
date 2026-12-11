' Word post-processing: language, cover content controls, TOC/fields, save, PDF
Option Explicit
Dim inPath, outPath, pdfPath, word, doc
inPath = WScript.Arguments(0)
outPath = WScript.Arguments(1)
pdfPath = WScript.Arguments(2)

Set word = CreateObject("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
Set doc = Nothing

On Error Resume Next
Main
If Err.Number <> 0 Then WScript.Echo "ERROR " & Err.Number & ": " & Err.Description
Err.Clear
If Not doc Is Nothing Then doc.Close 0
If word.Documents.Count = 0 Then word.Quit
On Error GoTo 0

Sub Step(msg)
  If Err.Number <> 0 Then
    WScript.Echo "ERROR before '" & msg & "' " & Err.Number & ": " & Err.Description
    Err.Raise Err.Number
  End If
  WScript.Echo msg
End Sub

Sub Main()
  Dim sec, hf, t, i, cr, ph, r, st, cc, titles, toc, txt
  Set doc = word.Documents.Open(inPath, False, False, False)
  If Err.Number <> 0 Then Exit Sub
  Step "opened readonly=" & doc.ReadOnly & " protection=" & doc.ProtectionType

  doc.Content.LanguageID = 3082
  For Each sec In doc.Sections
    For Each hf In sec.Headers : hf.Range.LanguageID = 3082 : Next
    For Each hf In sec.Footers : hf.Range.LanguageID = 3082 : Next
  Next
  Step "lang ok"

  titles = Array("Institución", "Departamento", "Elaborado por", "Fecha", "Versión")
  Set t = doc.Tables(1)
  For i = 1 To 5
    Set cr = t.Cell(i, 2).Range
    txt = cr.Text
    ph = Left(txt, Len(txt) - 2)
    Set r = doc.Range(cr.Start, cr.End - 1)
    r.Text = ""
    st = t.Cell(i, 2).Range.Start
    Set r = doc.Range(st, st)
    If i = 4 Then
      Set cc = doc.ContentControls.Add(6, r)
      cc.DateDisplayFormat = "d 'de' MMMM 'de' yyyy"
      cc.DateDisplayLocale = 3082
    Else
      Set cc = doc.ContentControls.Add(1, r)
    End If
    cc.Title = titles(i - 1)
    cc.Tag = "portada_" & i
    cc.SetPlaceholderText Nothing, Nothing, ph
    Step "cc " & i
  Next

  For Each toc In doc.TablesOfContents : toc.Update : Next
  doc.Fields.Update
  For Each sec In doc.Sections
    For Each hf In sec.Headers : hf.Range.Fields.Update : Next
    For Each hf In sec.Footers : hf.Range.Fields.Update : Next
  Next
  For Each toc In doc.TablesOfContents : toc.Update : Next
  Step "fields ok"

  doc.BuiltInDocumentProperties("Title").Value = "Manual de uso, mantenimiento y solución de problemas de la UltiMaker S5"
  doc.SaveAs2 outPath, 16
  Step "saved"
  WScript.Echo "pages=" & doc.ComputeStatistics(2) & " inline=" & doc.InlineShapes.Count & " links=" & doc.Hyperlinks.Count & " tables=" & doc.Tables.Count & " cc=" & doc.ContentControls.Count & " toc_paras=" & doc.TablesOfContents(1).Range.Paragraphs.Count
  doc.ExportAsFixedFormat pdfPath, 17
  Step "pdf ok"
End Sub
