# -*- coding: utf-8 -*-
"""PP-5: agrega a pfx_bind el control de adjuntos y la llamada a OPPSinformeAdjunto.Run (solo para verificar tipos)."""
p = "D:/ClaudeTemp/OPPS-final/pfx_bind/Program.cs"
s = open(p, encoding="utf-8-sig").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)


rep(r'''    else if (t.StartsWith("RichTextEditor")) r = r.Add("HtmlText", S).Add("Default", S);''',
    r'''    else if (t.StartsWith("RichTextEditor")) r = r.Add("HtmlText", S).Add("Default", S);
    // PP-5: control de adjuntos fuera de un formulario (Name y Value; Value es el archivo).
    else if (t.StartsWith("Attachments")) r = r.Add("Attachments", R(("Name", S), ("Value", S)).ToTable());''')
rep(r'''        p = Regex.Replace(p, @"\bOPPSgetImg\.Run\(", "OPPSgetImgRun(");''',
    r'''        p = Regex.Replace(p, @"\bOPPSgetImg\.Run\(", "OPPSgetImgRun(");
        p = Regex.Replace(p, @"\bOPPSinformeAdjunto\.Run\(", "OPPSinformeRun(");''')
rep(r'''config.AddFunction(new OPPSgetImgRunFn());''',
    r'''config.AddFunction(new OPPSgetImgRunFn());
config.AddFunction(new OPPSinformeRunFn());''')
s += r'''
// PP-5: OPPSinformeAdjunto.Run(Tipo, Destino, Proyecto, {name, contentBytes}): registro con resultado.
public class OPPSinformeRunFn : ReflectionFunction
{
    static readonly RecordType Resp = RecordType.Empty().Add("resultado", FormulaType.String);
    static readonly RecordType Arch = RecordType.Empty().Add("name", FormulaType.String).Add("contentBytes", FormulaType.String);
    public OPPSinformeRunFn() : base("OPPSinformeRun", Resp, FormulaType.String, FormulaType.String, FormulaType.String, Arch) { }
    public RecordValue Execute(StringValue a, StringValue b, StringValue c, RecordValue d) => FormulaValue.NewRecordFromFields(Resp, new NamedValue("resultado", FormulaValue.New("")));
}
'''
open(p, "w", encoding="utf-8-sig").write(s)
print("ok")
