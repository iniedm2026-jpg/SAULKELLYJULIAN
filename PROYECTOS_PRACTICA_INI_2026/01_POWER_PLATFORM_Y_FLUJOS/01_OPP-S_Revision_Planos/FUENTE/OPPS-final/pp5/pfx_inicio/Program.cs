// PP-5: ejecuta con el intérprete de Power Fx (modo clásico) las fórmulas NUEVAS de scrInicio, tal como quedaron en
// pp5/borradores/scrInicio.pa.yaml: Gallery2.Items (filtro y orden por defecto), btnEliminarInicio.Visible, la lista de
// comentarios que recibe el informe de revisión (Button3_1) y HtmlText1.HtmlText (enlaces a los informes).
// Uso: PfxInicio <formulas.json>
using System.Globalization;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.PowerFx;
using Microsoft.PowerFx.Types;

Console.OutputEncoding = System.Text.Encoding.UTF8;
var F = JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(args[0]))!;
var parser = new ParserOptions { AllowsSideEffects = true, Culture = CultureInfo.GetCultureInfo("en-US"), NumberIsFloat = true };
FormulaType N = FormulaType.Number, S = FormulaType.String, B = FormulaType.Boolean, DT = FormulaType.DateTime;
RecordType R(params (string, FormulaType)[] c) { var r = RecordType.Empty(); foreach (var (n, t) in c) r = r.Add(n, t); return r; }
RecordValue Rec(RecordType t, params (string, FormulaValue)[] c) => FormulaValue.NewRecordFromFields(t, c.Select(x => new NamedValue(x.Item1, x.Item2)).ToArray());
FormulaValue Txt(string s) => s == null ? FormulaValue.NewBlank(S) : FormulaValue.New(s);
var tVal = R(("Value", S));
var tMail = R(("Email", S));
var tProy = R(("ID", N), ("No", S), ("Estado", tVal), ("Encargado_INI: Email", tVal), ("Supervisor_OPPS: Email", tVal),
              ("Encargado_OPPS: Email", tVal), ("Encargado_OPPS", tVal), ("Created By", tMail), ("Created", DT), ("Fecha_vencimiento", DT),
              ("Comentarios", R(("Id", N)).ToTable()));

RecalcEngine Motor()
{
    var featNone = (Features)typeof(Features).GetField("None", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static)!.GetValue(null)!;
    var ctor = typeof(Features).GetConstructor(System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance, null, new[] { typeof(Features) }, null)!;
    var feature = (Features)ctor.Invoke(new object[] { featNone });
    typeof(Features).GetProperty("ConsistentOneColumnTableResult", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.Instance)!.SetValue(feature, true);
    var config = new PowerFxConfig(feature);
    config.EnableSetFunction();
    return new RecalcEngine(config);
}
string Prep(string f)
{
    f = f.StartsWith("=") ? f.Substring(1) : f;
    var parts = Regex.Split(f, "(\"(?:[^\"]|\"\")*\"|//[^\n]*)");
    for (int i = 0; i < parts.Length; i += 2)
        parts[i] = Regex.Replace(parts[i], @"\bUser\(\)\.Email\b", "\"Ini.Uno@Pancanal.com\"");
    return string.Concat(parts);
}
var hoy = DateTime.Today;
RecordValue P(int id, string estado, int anio, int? vence, string ini = "ini.uno@pancanal.com", string esp = null, int com = 0) => Rec(tProy,
    ("ID", FormulaValue.New((double)id)), ("No", FormulaValue.New($"P{id}_{estado}_{anio}")), ("Estado", Rec(tVal, ("Value", Txt(estado)))),
    ("Encargado_INI: Email", Rec(tVal, ("Value", Txt(ini)))), ("Supervisor_OPPS: Email", Rec(tVal, ("Value", Txt("sup@pancanal.com")))),
    ("Encargado_OPPS: Email", Rec(tVal, ("Value", Txt(esp)))), ("Encargado_OPPS", Rec(tVal, ("Value", Txt(esp == null ? null : "7")))),
    ("Created By", Rec(tMail, ("Email", Txt("caejaen@pancanal.com")))),
    ("Created", FormulaValue.New(new DateTime(anio, 3, 1))),
    ("Fecha_vencimiento", vence is int v ? FormulaValue.New(hoy.AddDays(v)) : FormulaValue.NewBlank(DT)),
    ("Comentarios", FormulaValue.NewTable(R(("Id", N)), Enumerable.Range(1, com).Select(k => Rec(R(("Id", N)), ("Id", FormulaValue.New((double)k)))).ToArray())));
int Y = hoy.Year;
var proyectos = new[] {
    P(1, "En revisión", Y, 3, esp: "esp@pancanal.com", com: 2),
    P(2, "Completado", Y, -10, esp: "esp@pancanal.com", com: 3),
    P(3, "Pendiente por asignar especialista", Y, 15),
    P(4, "Comentarios rechazados", Y, 9, esp: "esp@pancanal.com", com: 1),
    P(5, "Pendiente aprobación", Y - 1, -40, esp: "esp@pancanal.com", com: 2),
    P(6, "Completado", Y - 1, -100, esp: "esp@pancanal.com", com: 2),
    P(7, "Pendiente por asignar especialista", Y - 1, null),
    P(8, "En revisión", Y, 1, ini: "otra@pancanal.com", esp: "esp@pancanal.com"),
};

void Galeria(string titulo, string estado, string anio)
{
    var e = Motor();
    e.UpdateVariable("OPPSproyectos", FormulaValue.NewTable(tProy, proyectos));
    e.UpdateVariable("varEsAdmin", FormulaValue.New(false));
    e.UpdateVariable("varPersonaAdmin", Rec(R(("Correo", S)), ("Correo", FormulaValue.NewBlank(S))));
    e.UpdateVariable("Combobox2", Rec(R(("Selected", tVal)), ("Selected", Rec(tVal, ("Value", Txt(estado))))));
    e.UpdateVariable("Combobox2_1", Rec(R(("Selected", tVal)), ("Selected", Rec(tVal, ("Value", Txt(anio))))));
    var r = e.Eval(Prep(F["Gallery2.Items"]), null, parser);
    if (r is ErrorValue ev) { Console.WriteLine($"{titulo}: ERROR {string.Join("; ", ev.Errors.Select(x => x.Message))}"); return; }
    Console.WriteLine($"{titulo}: " + string.Join(", ", ((TableValue)r).Rows.Select(x => ((StringValue)x.Value.GetField("No")).Value)));
}
Console.WriteLine("== Gallery2.Items (usuario INI ini.uno, no Admin)");
Galeria("por defecto (sin estado ni año)", null, null);
Galeria("estado Completado, sin año", "Completado", null);
Galeria($"estado Completado, año {Y - 1}", "Completado", (Y - 1).ToString());
Galeria($"sin estado, año {Y - 1}", null, (Y - 1).ToString());
Galeria("estado En revisión, sin año", "En revisión", null);

Console.WriteLine("\n== btnEliminarInicio.Visible (usuario ini.uno)");
foreach (var (p, admin) in proyectos.SelectMany(p => new[] { (p, false), (p, true) }))
{
    var e = Motor();
    e.UpdateVariable("varEsAdmin", FormulaValue.New(admin));
    e.UpdateVariable("ThisItemX", p);
    var src = Regex.Replace(Prep(F["btnEliminarInicio.Visible"]), @"\bThisItem\b", "ThisItemX");
    var r = e.Eval(src, null, parser);
    Console.WriteLine($"  {((StringValue)p.GetField("No")).Value} admin={admin}: {(r is BooleanValue b ? b.Value.ToString() : "ERROR " + string.Join("; ", ((ErrorValue)r).Errors.Select(x => x.Message)))}");
}

Console.WriteLine("\n== Comentarios que reciben el informe de revisión (Button3_1)");
{
    var tImg = R(("IDRep", N), ("IDComentario", N), ("Estado", S));
    var tRev = R(("ID", N), ("AprobadoRechazado", S));
    var e = Motor();
    e.UpdateVariable("colImagenesAExportar", FormulaValue.NewTable(tImg,
        Rec(tImg, ("IDRep", FormulaValue.New(101.0)), ("IDComentario", FormulaValue.New(11.0)), ("Estado", FormulaValue.New("Aprobar"))),
        Rec(tImg, ("IDRep", FormulaValue.New(102.0)), ("IDComentario", FormulaValue.New(12.0)), ("Estado", FormulaValue.New("Rechazar"))),
        Rec(tImg, ("IDRep", FormulaValue.New(103.0)), ("IDComentario", FormulaValue.New(13.0)), ("Estado", FormulaValue.New("Aprobar"))),
        Rec(tImg, ("IDRep", FormulaValue.New(104.0)), ("IDComentario", FormulaValue.NewBlank(N)), ("Estado", FormulaValue.New("Aprobar")))));
    // 101 ya estaba aprobado en la revisión anterior (no se vuelve a evaluar); 102 estaba rechazado; 103 sin evaluar.
    e.UpdateVariable("colRevision", FormulaValue.NewTable(tRev,
        Rec(tRev, ("ID", FormulaValue.New(101.0)), ("AprobadoRechazado", FormulaValue.New("Aprobar"))),
        Rec(tRev, ("ID", FormulaValue.New(102.0)), ("AprobadoRechazado", FormulaValue.New("Rechazar"))),
        Rec(tRev, ("ID", FormulaValue.New(103.0)), ("AprobadoRechazado", FormulaValue.NewBlank(S))),
        Rec(tRev, ("ID", FormulaValue.New(104.0)), ("AprobadoRechazado", FormulaValue.NewBlank(S)))));
    var r = e.Eval(F["revision.ids"], null, parser);
    Console.WriteLine("  IDs: " + (r is StringValue s ? $"\"{s.Value}\"" : "ERROR " + string.Join("; ", ((ErrorValue)r).Errors.Select(x => x.Message))));
}

Console.WriteLine("\n== HtmlText1.HtmlText (comentario + informes)");
{
    var tAdj = R(("AbsoluteUri", S), ("DisplayName", S));
    var tCom = R(("ID", N), ("Comentario", S), ("ComentarioRechazado", S), ("Attachments", tAdj.ToTable()));
    RecordValue Com(int id, params string[] adj) => Rec(tCom, ("ID", FormulaValue.New((double)id)), ("Comentario", FormulaValue.New($"<p>Comentario {id}</p>")),
        ("ComentarioRechazado", FormulaValue.New($"<p>Motivo {id}</p>")),
        ("Attachments", FormulaValue.NewTable(tAdj, adj.Select(a => Rec(tAdj, ("AbsoluteUri", FormulaValue.New("https://pancanal.sharepoint.com/sites/OPPS/Lists/OPPScomentarios/Attachments/" + id + "/" + a)), ("DisplayName", FormulaValue.New(a)))).ToArray())));
    var comentarios = FormulaValue.NewTable(tCom, Com(21), Com(22, "Informe edición - a.pdf"), Com(23, "Informe edición - a.pdf", "Informe revisión 20261118_1030 - b.docx"));
    foreach (var (id, unidad, estado, combo) in new[] { (21, "INI", "Pendiente aprobación", (string)null), (22, "INI", "Pendiente aprobación", null), (23, "OPPS", "Comentarios rechazados", "Rechazar"), (99, "INI", "Pendiente aprobación", null) })
    {
        var e = Motor();
        e.UpdateVariable("OPPScomentarios", comentarios);
        e.UpdateVariable("varUserUnidad", FormulaValue.New(unidad));
        e.UpdateVariable("varProyEstado", FormulaValue.New(estado));
        e.UpdateVariable("Combobox3X", Rec(R(("Selected", tVal)), ("Selected", Rec(tVal, ("Value", Txt(combo))))));
        e.UpdateVariable("ThisItemX", Rec(R(("ComentariosImagen", tVal)), ("ComentariosImagen", Rec(tVal, ("Value", FormulaValue.New(id.ToString()))))));
        var src = Regex.Replace(Regex.Replace(Prep(F["HtmlText1.HtmlText"]), @"\bThisItem\b", "ThisItemX"), @"\bCombobox3\b", "Combobox3X");
        var r = e.Eval(src, null, parser);
        Console.WriteLine($"  comentario {id} ({unidad}, {estado}, {combo ?? "-"}): " + (r is StringValue s ? s.Value : r is BlankValue ? "(blank)" : "ERROR " + string.Join("; ", ((ErrorValue)r).Errors.Select(x => x.Message))));
    }
}
