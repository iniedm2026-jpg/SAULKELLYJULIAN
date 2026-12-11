// PP-6: ejecuta con el intérprete de Power Fx (modo clásico) las fórmulas NUEVAS tal como quedaron en pp6/borradores:
// cuadro de confirmación de eliminar (scrInicio), miniatura sin informes (scrInicio), apartado de informes y galería de
// adjuntos de la trazabilidad (scrTrazabilidad). Uso: PfxPP6 <formulas.json>
using System.Globalization;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.PowerFx;
using Microsoft.PowerFx.Types;

Console.OutputEncoding = System.Text.Encoding.UTF8;
var F = JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(args[0]))!;
var parser = new ParserOptions { AllowsSideEffects = true, Culture = CultureInfo.GetCultureInfo("en-US"), NumberIsFloat = true };
FormulaType N = FormulaType.Number, S = FormulaType.String, B = FormulaType.Boolean;
RecordType R(params (string, FormulaType)[] c) { var r = RecordType.Empty(); foreach (var (n, t) in c) r = r.Add(n, t); return r; }
RecordValue Rec(RecordType t, params (string, FormulaValue)[] c) => FormulaValue.NewRecordFromFields(t, c.Select(x => new NamedValue(x.Item1, x.Item2)).ToArray());
FormulaValue Txt(string s) => s == null ? FormulaValue.NewBlank(S) : FormulaValue.New(s);
int fallas = 0;
void Ver(string caso, bool ok, string detalle) { if (!ok) fallas++; Console.WriteLine($"{(ok ? "OK  " : "FALLA")} {caso}: {detalle}"); }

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
string Prep(string f, params (string, string)[] reemplazos)
{
    f = f.StartsWith("=") ? f.Substring(1) : f;
    // Quita comentarios // (fuera de cadenas) y aplica reemplazos de nombres de controles por variables de prueba.
    var parts = Regex.Split(f, "(\"(?:[^\"]|\"\")*\")");
    for (int i = 0; i < parts.Length; i += 2)
    {
        parts[i] = Regex.Replace(parts[i], @"//[^\n]*", "");
        foreach (var (a, b) in reemplazos) parts[i] = parts[i].Replace(a, b);
    }
    return string.Concat(parts);
}
string Str(FormulaValue v) => v switch { StringValue s => s.Value, BlankValue => "(en blanco)", ErrorValue e => "ERROR " + string.Join("; ", e.Errors.Select(x => x.Message)), _ => v.ToObject()?.ToString() ?? "(null)" };

var tAdj = R(("DisplayName", S), ("AbsoluteUri", S), ("Id", S));
RecordValue Adj(string n) => Rec(tAdj, ("DisplayName", Txt(n)), ("AbsoluteUri", Txt("https://sp/att/" + n)), ("Id", Txt(n)));
TableValue Adjs(params string[] n) => FormulaValue.NewTable(tAdj, n.Select(Adj).ToArray());

// ---------------------------------------------------------------- scrInicio: miniatura de la tarjeta
{
    Console.WriteLine("== Miniatura de la tarjeta (Inicio)");
    foreach (var (caso, adj, esperado) in new[] {
        ("plano + informe imagen", new[] { "Informe edición 20261119-140533 - foto.png", "plano.png" }, "https://sp/att/plano.png"),
        ("solo informes", new[] { "Informe corrección 20261119-140533 - a.jpg", "Informe revisión 20261119-140533 - b.png" }, "PDF_ICONO"),
        ("pdf + consolidado", new[] { "SP500_Consolidado.pdf", "x.pdf" }, "PDF_ICONO"),
        ("sin cambios: imagen normal", new[] { "Informe_final.png" }, "https://sp/att/Informe_final.png") })
    {
        var e = Motor();
        e.UpdateVariable("item", Rec(R(("Attachments", tAdj.ToTable())), ("Attachments", Adjs(adj))));
        e.UpdateVariable("pdf", FormulaValue.New("PDF_ICONO"));
        var r = Str(e.Eval(Prep(F["miniatura"], ("ThisItem.", "item.")), null, parser));
        Ver(caso, r == esperado, r);
    }
}

// ---------------------------------------------------------------- scrInicio: cuadro de confirmación
{
    Console.WriteLine("== Cuadro de confirmación de eliminar (Inicio)");
    var tProy = R(("ID", N), ("No", S), ("Descripcion", S));
    var e = Motor();
    e.UpdateVariable("item", Rec(tProy, ("ID", FormulaValue.New(161.0)), ("No", Txt("SP500_Diseño final ACP_19_11_2026_13_10")), ("Descripcion", Txt("SP500 muelle"))));
    var tVar = R(("ID", N), ("No", S), ("Descripcion", S));
    e.UpdateVariable("varEliminarProy", FormulaValue.NewBlank(tVar));
    e.UpdateVariable("verCtnEliminar", FormulaValue.New(false));
    e.UpdateVariable("varEliminando", FormulaValue.New(false));
    var r1 = e.Eval(Prep(F["btnEliminarInicio.OnSelect"], ("ThisItem.", "item.")), null, parser);
    Ver("clic en Eliminar proyecto abre el cuadro", r1 is not ErrorValue && ((BooleanValue)e.Eval("verCtnEliminar")).Value, Str(r1));
    var msg = Str(e.Eval(Prep(F["lblMsgEliminar.Text"]), null, parser));
    Ver("mensaje con número y descripción", msg.StartsWith("¿Seguro que desea eliminar el proyecto SP500 (SP500 muelle)?\n\nEl proyecto y su carpeta"), msg.Replace("\n", "⏎"));
    Ver("texto del botón", Str(e.Eval(Prep(F["btnConfirmarEliminar.Text"]), null, parser)) == "Eliminar", "Eliminar");
    var r2 = e.Eval(Prep(F["btnCancelarEliminar.OnSelect"]), null, parser);
    Ver("Cancelar cierra sin eliminar", r2 is not ErrorValue && !((BooleanValue)e.Eval("verCtnEliminar")).Value && e.Eval("IsBlank(varEliminarProy)") is BooleanValue { Value: true }, Str(r2));
    // Confirmar: la llamada al flujo se simula; Notify/Refresh/Reset se registran en una lista.
    e.Eval(Prep(F["btnEliminarInicio.OnSelect"], ("ThisItem.", "item.")), null, parser);
    e.UpdateVariable("llamadas", FormulaValue.New(""));
    var conf = Prep(F["btnConfirmarEliminar.OnSelect"],
        ("OPPSeliminarProyecto.Run(Text(varEliminarProy.ID))", "{resultado: \"eliminado\", mensaje: \"Proyecto \" & Text(varEliminarProy.ID) & \" eliminado\"}"));
    var nConf = conf.Length;
    conf = Regex.Replace(conf, @"Notify\(\s*resp\.mensaje,\s*If\(\s*resp\.resultado = ""eliminado"",\s*NotificationType\.Success,\s*NotificationType\.Error\s*\)\s*\)",
        "Set(llamadas, llamadas & \"Notify:\" & resp.mensaje & \"|\" & If(resp.resultado = \"eliminado\", \"exito\", \"error\") & \"|\")");
    if (conf.Length == nConf) Ver("simulación de Notify", false, "no se encontró el Notify esperado");
    conf = Regex.Replace(conf, @"Refresh\((\w+)\)", "Set(llamadas, llamadas & \"Refresh:$1|\")");
    conf = Regex.Replace(conf, @"Reset\((\w+)\)", "Set(llamadas, llamadas & \"Reset:$1|\")");
    var r3 = e.Eval(conf, null, parser);
    var llam = Str(e.Eval("llamadas"));
    Ver("Eliminar llama al flujo con el ID y cierra el cuadro",
        r3 is not ErrorValue && llam == "Notify:Proyecto 161 eliminado|exito|Refresh:OPPSproyectos|Refresh:OPPSrepositorio|Reset:Gallery2|"
        && !((BooleanValue)e.Eval("verCtnEliminar")).Value && !((BooleanValue)e.Eval("varEliminando")).Value,
        Str(r3) + " / " + llam);
    e.UpdateVariable("varEliminarProy", Rec(tVar, ("ID", FormulaValue.New(5.0)), ("No", Txt("P5_Diseño conceptual_1")), ("Descripcion", FormulaValue.NewBlank(S))));
    msg = Str(e.Eval(Prep(F["lblMsgEliminar.Text"]), null, parser));
    Ver("mensaje sin descripción", msg.StartsWith("¿Seguro que desea eliminar el proyecto P5?"), msg.Replace("\n", "⏎"));
    e.UpdateVariable("varEliminando", FormulaValue.New(true));
    Ver("texto mientras elimina", Str(e.Eval(Prep(F["btnConfirmarEliminar.Text"]), null, parser)) == "Eliminando…", "Eliminando…");
}

// ---------------------------------------------------------------- scrTrazabilidad
{
    Console.WriteLine("== Trazabilidad: apartado de informes y galería de adjuntos");
    var tSel = R(("AdjuntosJSON", S), ("Attachments", tAdj.ToTable()));
    string J(params (string adj, string nom, string tipo)[] x) => JsonSerializer.Serialize(x.Select(y => new { Nombre = y.nom, Adjunto = y.adj, Tipo = y.tipo, Comentario = "c", AprobadoRechazado = "", ComentarioRechazado = "" }));
    void Caso(string caso, string json, string[] adjuntos, Func<string, bool> okHtml, string[] galeriaEsperada)
    {
        var e = Motor();
        e.UpdateVariable("sel", Rec(tSel, ("AdjuntosJSON", Txt(json)), ("Attachments", Adjs(adjuntos))));
        // El motor abierto 1.8.1 no trae ParseJSON: Table(ParseJSON(AdjuntosJSON)) se sustituye por la misma tabla ya tipada
        // (cada fila con Value = objeto del JSON). El resto de la fórmula se ejecuta tal cual.
        var tFila = R(("Nombre", S), ("Adjunto", S), ("Tipo", S), ("Comentario", S), ("AprobadoRechazado", S), ("ComentarioRechazado", S));
        var tVal = R(("Value", tFila));
        var filas = json == null ? new RecordValue[0] : JsonDocument.Parse(json).RootElement.EnumerateArray().Select(o => Rec(tVal, ("Value", Rec(tFila,
            tFila.FieldNames.Select(n => (n, Txt(o.TryGetProperty(n, out var p) ? p.GetString() : null))).ToArray())))).ToArray();
        e.UpdateVariable("jsonTabla", FormulaValue.NewTable(tVal, filas));
        const string PJ = "Table(ParseJSON(Coalesce(galRegistrosTraza.Selected.AdjuntosJSON, \"[]\")))";
        string Fx(string k) { if (!F[k].Contains(PJ)) throw new Exception("no se encontró " + PJ + " en " + k); return Prep(F[k].Replace(PJ, "jsonTabla"), ("galRegistrosTraza.Selected", "sel")); }
        var html = Str(e.Eval(Fx("htmlInfTraza.HtmlText"), null, parser));
        Ver(caso + " / apartado", okHtml(html), html);
        // AddColumns con nombres de columna como identificadores (sintaxis aceptada por Studio): el motor abierto en
        // modo clásico los pide entre comillas.
        var fg = Regex.Replace(Fx("galAdjTraza.Items"), @"(\n\s*)(NombreOriginal|Comentario|AprobadoRechazado|ComentarioRechazado),", "$1\"$2\",");
        var g = e.Eval(fg, null, parser);
        var nombres = g is TableValue t ? t.Rows.Select(x => Str(x.Value.GetField("NombreOriginal"))).ToArray() : new[] { Str(g) };
        Ver(caso + " / galería", nombres.SequenceEqual(galeriaEsperada), string.Join(", ", nombres));
    }
    Caso("corrección con 2 informes",
        J(("1779_x_img.svg", "x_img.svg", "SVG"), ("103_Informe corrección - A&B <1>.pdf", "Informe corrección - A&B <1>.pdf", "Informe corrección"), ("104_Informe corrección - b.pdf", "Informe corrección - b.pdf", "Informe corrección")),
        new[] { "1779_x_img.svg", "103_Informe corrección - A&B <1>.pdf", "104_Informe corrección - b.pdf" },
        h => h.Contains(">Informe corrección - A&amp;B &lt;1>.pdf</a>") && h.Contains("href=\"https://sp/att/104_Informe corrección - b.pdf\"") && Regex.Matches(h, "<a ").Count == 2,
        new[] { "x_img.svg" });
    Caso("revisión: PDF de rechazo + informe",
        J(("1779_x_img.svg", "x_img.svg", "SVG"), ("SP500_Rechazo.pdf", "SP500_Rechazo.pdf", "Rechazo"), ("Informe revisión 20261119-140533 - r.pdf", "Informe revisión 20261119-140533 - r.pdf", "Informe revisión")),
        new[] { "1779_x_img.svg", "SP500_Rechazo.pdf", "Informe revisión 20261119-140533 - r.pdf" },
        h => h.Contains("(Informe revisión)") && Regex.Matches(h, "<a ").Count == 1,
        new[] { "x_img.svg", "SP500_Rechazo.pdf" });
    Caso("registro anterior sin informes",
        J(("1769_a.pdf", "a.pdf", "PDF"), ("1770_b.pdf", "b.pdf", "PDF")),
        new[] { "1769_a.pdf", "1770_b.pdf" },
        h => h.Contains("Sin informe en este paso."),
        new[] { "a.pdf", "b.pdf" });
    Caso("informe en el JSON pero sin adjunto",
        J(("1779_x_img.svg", "x_img.svg", "SVG"), ("103_Informe edición - z.pdf", "Informe edición - z.pdf", "Informe edición")),
        new[] { "1779_x_img.svg" },
        h => h.Contains("Sin informe en este paso."),
        new[] { "x_img.svg" });
    Caso("AdjuntosJSON vacío",
        null, new[] { "SP500_Consolidado.pdf" },
        h => h.Contains("Sin informe en este paso."),
        new[] { "SP500_Consolidado.pdf" });
}
Console.WriteLine(fallas == 0 ? "TODO OK" : $"{fallas} FALLAS");

