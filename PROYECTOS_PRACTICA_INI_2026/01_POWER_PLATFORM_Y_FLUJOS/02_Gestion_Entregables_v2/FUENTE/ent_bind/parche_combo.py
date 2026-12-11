p = 'D:/ClaudeTemp/Entregables/ent_bind/Program.cs'
s = open(p, encoding='utf-8').read()
s = s.replace('''    else if (t.StartsWith("Gallery"))
    {''', '''    else if (t.Contains("ComboBox"))
    {
        r = r.Add("SearchText", S);
        if (galleryItem.TryGetValue(c.Name, out var it2)) r = r.Add("Selected", it2).Add("SelectedItems", it2.ToTable());
    }
    else if (t.StartsWith("HtmlViewer")) r = r.Add("HtmlText", S);
    else if (t.StartsWith("Gallery"))
    {''', 1)
s = s.replace('foreach (var c in data.Controls.Where(c => !(c.Type ?? "").StartsWith("Gallery"))) baseSyms.AddVariable(c.Name, CtrlType(c), new SymbolProperties(), null);',
 '''bool EsLista(Ctl c) => (c.Type ?? "").StartsWith("Gallery") || (c.Type ?? "").Contains("ComboBox");
foreach (var c in data.Controls.Where(c => !EsLista(c))) baseSyms.AddVariable(c.Name, CtrlType(c), new SymbolProperties(), null);
foreach (var c in data.Controls.Where(c => (c.Type ?? "").Contains("ComboBox")))
{
    var fi = data.Formulas.FirstOrDefault(f => f.Control == c.Name && f.Prop == "Items");
    var fs = fi?.FText;
    if (fs != null)
    {
        var rule0 = R(("SelfX", Common().Add("SearchText", S)), ("ParentX", Common()));
        var res0 = engine.Check(Prep(fs), parser, ReadOnlySymbolTable.Compose(ReadOnlySymbolTable.NewFromRecord(rule0, "rule", false, false), baseSyms));
        if (res0.ReturnType is TableType tt0) galleryItem[c.Name] = tt0.ToRecord();
        else Console.WriteLine($"!! {c.Name}.Items no es tabla: {string.Join(" | ", res0.Errors.Select(e => e.Message))}");
    }
    baseSyms.AddVariable(c.Name, CtrlType(c), new SymbolProperties(), null);
}''', 1)
s = s.replace('foreach (var c in data.Controls.Where(c => (c.Type ?? "").StartsWith("Gallery")))\n{', 'foreach (var c in data.Controls.Where(c => (c.Type ?? "").StartsWith("Gallery")))\n{', 1)
s = s.replace('    var rule = R(("SelfX", Common()), ("ParentX", Common()));\n    var outer = ItemOf(c.Gallery);', '    var rule = R(("SelfX", Common().Add("SearchText", S)), ("ParentX", Common()));\n    var outer = ItemOf(c.Gallery);', 1)
open(p, 'w', encoding='utf-8').write(s)
print("ok")
