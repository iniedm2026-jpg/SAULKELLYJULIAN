# -*- coding: utf-8 -*-
"""PP-5: el banco de pruebas de los botones simula también OPPSinformeAdjunto.Run y el control de adjuntos, y corre
cada caso sin informe y con informe. Trabaja sobre la copia pp5/pfx_botones (el original no se toca)."""
p = "D:/ClaudeTemp/OPPS-final/pp5/pfx_botones/Program.cs"
s = open(p, encoding="utf-8-sig").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)


rep(r'''foreach (var clave in formulas.Keys)
{
    Console.WriteLine($"\n=== {clave}");
    foreach (var c in casos)
    {''', r'''foreach (var clave in formulas.Keys)
foreach (var conInforme in new[] { false, true })
{
    Console.WriteLine($"\n=== {clave} " + (conInforme ? "CON informe" : "SIN informe"));
    foreach (var c in casos)
    {''')
rep(r'''        engine.UpdateVariable("Label10", Rec(("Text", "pdf")));''',
    r'''        engine.UpdateVariable("Label10", Rec(("Text", "pdf")));
        var tAdj = R(("Name", S), ("Value", S));
        var adj = conInforme ? new[] { FormulaValue.NewRecordFromFields(tAdj, new NamedValue("Name", FormulaValue.New("Informe técnico.pdf")), new NamedValue("Value", FormulaValue.New("blob:informe"))) } : new RecordValue[0];
        engine.UpdateVariable("attInformeEdicion_2", FormulaValue.NewRecordFromFields(new NamedValue("Attachments", FormulaValue.NewTable(tAdj, adj))));''')
rep(r'''    config.AddFunction(new NavegarFn(log));''',
    r'''    config.AddFunction(new NavegarFn(log));
    config.AddFunction(new InformeRunFn(log));
    config.AddFunction(new ResetInformeFn(log));''')
rep(r'''        p = Regex.Replace(p, @"\bReset\(\s*galEditadas_3\s*\)", "true");''',
    r'''        p = Regex.Replace(p, @"\bReset\(\s*galEditadas_3\s*\)", "true");
        p = Regex.Replace(p, @"\bOPPSinformeAdjunto\.Run\(", "InformeRunX(");
        p = Regex.Replace(p, @"\bReset\(\s*attInformeEdicion_2\s*\)", "ResetInformeX()");''')
s += r'''public class InformeRunFn : ReflectionFunction
{
    readonly List<string> log;
    static readonly RecordType Arch = RecordType.Empty().Add("name", FormulaType.String).Add("contentBytes", FormulaType.String);
    public InformeRunFn(List<string> log) : base("InformeRunX", FormulaType.Boolean, FormulaType.String, FormulaType.String, FormulaType.String, Arch) { this.log = log; }
    public BooleanValue Execute(StringValue tipo, StringValue destino, StringValue proy, RecordValue a)
    {
        log.Add($"OPPSinformeAdjunto.Run(tipo=\"{tipo.Value}\", destino=\"{destino.Value}\", proy={proy.Value}, archivo=\"{((StringValue)a.GetField("name")).Value}\" {((StringValue)a.GetField("contentBytes")).Value})");
        return FormulaValue.New(true);
    }
}
public class ResetInformeFn : ReflectionFunction
{
    readonly List<string> log;
    public ResetInformeFn(List<string> log) : base("ResetInformeX", FormulaType.Boolean) { this.log = log; }
    public BooleanValue Execute() { log.Add("Reset(attInformeEdicion_2)"); return FormulaValue.New(true); }
}
'''
open(p, "w", encoding="utf-8-sig").write(s)
print("ok")
