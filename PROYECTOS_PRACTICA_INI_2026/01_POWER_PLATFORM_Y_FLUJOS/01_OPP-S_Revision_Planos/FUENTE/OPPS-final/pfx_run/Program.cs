// Ejecuta las fórmulas REALES del editor (Timer3.OnTimerEnd y lblSvg_3.Text, sacadas del .pa.yaml generado) con
// el intérprete abierto de Power Fx, en el modo de la app (clásico), sobre archivos SVG guardados por el editor:
// abre el archivo como lo hace la app (recupera los objetos) y vuelve a armar el SVG que se guardaría.
// Uso: PfxRun <formulas.json> <pares.txt>   (pares: "entrada.svg|salida.svg|salida.json" por línea)
using System.Globalization;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.PowerFx;
using Microsoft.PowerFx.Types;

Console.OutputEncoding = Encoding.UTF8;
var fj = JsonDocument.Parse(File.ReadAllText(args[0])).RootElement;
var f = fj.EnumerateObject().Where(p => p.Value.ValueKind == JsonValueKind.String).ToDictionary(p => p.Name, p => p.Value.GetString()!);
var pasos = fj.TryGetProperty("pasos", out var ps) ? ps.EnumerateArray().Select(x => x.GetString()!).ToList() : new List<string>();
string timer = Prep(f["timer"]), svgF = Prep(f["svg"]);
var parser = new ParserOptions { AllowsSideEffects = true, Culture = CultureInfo.GetCultureInfo("en-US"), NumberIsFloat = true, MaxExpressionLength = 2_000_000 };

FormulaType N = FormulaType.Number, S = FormulaType.String, B = FormulaType.Boolean;
RecordType R(params (string, FormulaType)[] c) { var r = RecordType.Empty(); foreach (var (n, t) in c) r = r.Add(n, t); return r; }
var tForma = R(("Id", N), ("Tipo", S), ("X", N), ("Y", N), ("W", N), ("H", N), ("Color", S), ("Grosor", N), ("Opacidad", N), ("Texto", S), ("Num", N), ("Tam", N), ("Ang", N));
var tTrazo = R(("Id", N), ("Uri", S), ("RX", N), ("RY", N), ("RW", N), ("RH", N));
var tDesh = R(("Orden", N), ("Accion", S), ("Origen", S), ("IdForma", N), ("Trazos", N), ("Antes", tForma), ("RecX", N), ("RecY", N), ("RecW", N), ("RecH", N));
var tRecup = R(("Clase", N), ("Nivel", N), ("Orden", N), ("Tipo", S), ("X", N), ("Y", N), ("W", N), ("H", N), ("Color", S), ("Grosor", N), ("Opacidad", N), ("Texto", S), ("Num", N), ("Tam", N), ("Ang", N), ("Filas", N));

foreach (var linea in File.ReadAllLines(args[1]).Where(l => l.Trim() != ""))
{
    var p = linea.Split('|');
    var info = new Dictionary<string, object?>();
    try
    {
        var engine = Motor();
        var svg = File.ReadAllText(p[0]);
        // Como OnTimerStart: el texto recortado; gblFondoEsSvg si empieza con <svg.
        svg = svg.Trim();
        engine.UpdateVariable("gblBase64", FormulaValue.New(svg));
        engine.UpdateVariable("gblFondoEsSvg", FormulaValue.New(svg.StartsWith("<svg")));
        foreach (var n in "gblLienzoW=1600 gblLienzoH=1200 gblAncho=1600 gblAlto=1200 gblRecX=0 gblRecY=0 gblRecW=1600 gblRecH=1200 gblVisX=0 gblVisY=0 gblVisW=1600 gblVisH=1200 gblZoom=1 gblTam=56 gblGrosor=8 gblSel=0 gblContador=0 gblNumero=0 gblMovPrevX=-1 gblMovPrevY=-1 gblLeyTam=100".Split(' '))
        { var kv = n.Split('='); engine.UpdateVariable(kv[0], FormulaValue.New(double.Parse(kv[1], CultureInfo.InvariantCulture))); }
        foreach (var n in "gblVerLeyenda=true gblRecupera=false gblRecOk2=false gblMovArrastre=false gblMovArmado=false gblRegTam=false gblCorteSerie=true gblHayP1=false gblPulso=false".Split(' '))
        { var kv = n.Split('='); engine.UpdateVariable(kv[0], FormulaValue.New(kv[1] == "true")); }
        foreach (var n in "gblLeyEsquina=ID gblFondoLienzo=#FFFFFF gblEstado= gblDiagImg= gblBiblioNombre=archivo gblTintaVacia=".Split(' '))
        { var kv = n.Split('='); engine.UpdateVariable(kv[0], FormulaValue.New(kv[1])); }
        engine.UpdateVariable("colFormas", FormulaValue.NewTable(tForma));
        engine.UpdateVariable("colTrazos", FormulaValue.NewTable(tTrazo));
        engine.UpdateVariable("colDeshacer", FormulaValue.NewTable(tDesh));
        engine.UpdateVariable("colRecup", FormulaValue.NewTable(tRecup));
        engine.UpdateVariable("imgFantasma_3", FormulaValue.NewRecordFromFields(new NamedValue("Visible", FormulaValue.New(false))));
        foreach (var n in "gblPulsoMov=false gblVerRejilla=false".Split(' ')) { var kv = n.Split('='); engine.UpdateVariable(kv[0], FormulaValue.New(kv[1] == "true")); }
        engine.UpdateVariable("gblHerramienta", FormulaValue.New("rect"));
        // PP-12: plantillas de los símbolos estándar (colSimEst), si el JSON de fórmulas las trae ("simest").
        if (fj.TryGetProperty("simest", out var se))
        {
            var tEst = R(("CodE", S), ("Cat", S), ("Nom", S), ("Dib", S));
            engine.UpdateVariable("colSimEst", FormulaValue.NewTable(tEst, se.EnumerateArray().Select(x => FormulaValue.NewRecordFromFields(
                new NamedValue("CodE", FormulaValue.New(x.GetProperty("CodE").GetString()!)), new NamedValue("Cat", FormulaValue.New(x.GetProperty("Cat").GetString()!)),
                new NamedValue("Nom", FormulaValue.New(x.GetProperty("Nom").GetString()!)), new NamedValue("Dib", FormulaValue.New(x.GetProperty("Dib").GetString()!)))).ToArray()));
        }
        engine.UpdateVariable("penTrazos_3", FormulaValue.NewRecordFromFields(new NamedValue("Image", FormulaValue.New(""))));
        var t0 = DateTime.Now;
        var r1 = engine.Eval(timer, null, parser);
        info["ms_abrir"] = (DateTime.Now - t0).TotalMilliseconds;
        if (r1 is ErrorValue e1) info["error_abrir"] = string.Join("; ", e1.Errors.Select(x => x.Message));
        if (f.TryGetValue("despues", out var desp) && desp != "") { var r3 = engine.Eval(Prep(desp), null, parser); if (r3 is ErrorValue e3) info["error_despues"] = string.Join("; ", e3.Errors.Select(x => x.Message)); }
        var traza = new List<string>();
        foreach (var paso in pasos)
        {
            var rp = engine.Eval(ReemplazarJson(engine, Prep(paso)), null, parser);
            var lista = string.Join(" ", ((TableValue)engine.GetValue("colFormas")).Rows.Select(r => Num(r.Value, "Id") + ":" + Txt(r.Value, "Tipo")));
            var hist = string.Join(" ", ((TableValue)engine.GetValue("colDeshacer")).Rows.Select(r => Txt(r.Value, "Accion") + "#" + Num(r.Value, "IdForma")));
            traza.Add((rp is ErrorValue ep ? "ERROR " + string.Join("; ", ep.Errors.Select(x => x.Message)) + " | " : "") + "formas: " + lista + " | historial: " + hist + " | estado: " + ((StringValue)engine.GetValue("gblEstado")).Value);
        }
        info["pasos"] = traza;
        var formas = (TableValue)engine.GetValue("colFormas");
        info["formas"] = formas.Rows.Select(r => r.Value).Select(r => new Dictionary<string, object?> {
            ["Id"] = Num(r, "Id"), ["Tipo"] = Txt(r, "Tipo"), ["X"] = Num(r, "X"), ["Y"] = Num(r, "Y"), ["W"] = Num(r, "W"), ["H"] = Num(r, "H"),
            ["Color"] = Txt(r, "Color"), ["Grosor"] = Num(r, "Grosor"), ["Opacidad"] = Num(r, "Opacidad"),
            ["Texto"] = Corto(Txt(r, "Texto")), ["Num"] = Num(r, "Num"), ["Tam"] = Num(r, "Tam"), ["Ang"] = Num(r, "Ang") }).ToList();
        foreach (var n in new[] { "gblRecupera", "gblRecOk2", "gblVerLeyenda" }) info[n] = ((BooleanValue)engine.GetValue(n)).Value;
        foreach (var n in new[] { "gblLienzoW", "gblLienzoH", "gblContador", "gblNumero" }) info[n] = ((NumberValue)engine.GetValue(n)).Value;
        info["gblEstado"] = ((StringValue)engine.GetValue("gblEstado")).Value;
        info["fondo_len"] = ((StringValue)engine.GetValue("gblBase64")).Value.Length;
        // lblSvg_3.Text: el JSON(...) de la copia se arma aquí (el intérprete abierto no lo tiene).
        var conJson = ReemplazarJson(engine, svgF);
        var r2 = engine.Eval(conJson, null, parser);
        if (r2 is StringValue sv) File.WriteAllText(p[1], sv.Value);
        else info["error_svg"] = r2 is ErrorValue e2 ? string.Join("; ", e2.Errors.Select(x => x.Message)) : r2.GetType().Name;
    }
    catch (Exception ex) { info["excepcion"] = ex.Message.Split('\n')[0]; }
    File.WriteAllText(p[2], JsonSerializer.Serialize(info, new JsonSerializerOptions { WriteIndented = true, Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping }));
    Console.WriteLine($"{Path.GetFileName(p[0])}: {(info.ContainsKey("excepcion") ? "EXCEPCIÓN " + info["excepcion"] : info.ContainsKey("error_abrir") ? "ERROR " + info["error_abrir"] : "ok")}");
}

RecalcEngine Motor()
{
    var featNone = (Features)typeof(Features).GetField("None", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static)!.GetValue(null)!;
    var ctor = typeof(Features).GetConstructor(System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance, null, new[] { typeof(Features) }, null)!;
    var feature = (Features)ctor.Invoke(new object[] { featNone });
    typeof(Features).GetProperty("ConsistentOneColumnTableResult", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.Instance)!.SetValue(feature, true);
    var config = new PowerFxConfig(feature);
    config.EnableSetFunction();
    config.MaxCallDepth = 1000;
    config.EnableRegExFunctions();
    config.SymbolTable.EnableMutationFunctions();
    config.AddFunction(new ResetFn());
    config.AddFunction(new ParseJsonFn());
    return new RecalcEngine(config);
}

static string Prep(string f)
{
    f = f.StartsWith("=") ? f.Substring(1) : f;
    var parts = Regex.Split(f, "(\"(?:[^\"]|\"\")*\")");
    for (int i = 0; i < parts.Length; i += 2) parts[i] = Regex.Replace(parts[i], @"\bParseJSON\(", "ParseJSONx(");
    f = string.Concat(parts);
    // RemoveIf(col, cond) (el intérprete abierto no lo trae) = ClearCollect(col, Filter(col, Not(cond))).
    for (int k; (k = BuscarFuera(f, "RemoveIf(")) >= 0;)
    {
        int j = k + 9, depth = 1, coma = -1;
        for (; j < f.Length && depth > 0; j++)
        {
            if (f[j] == '"') { j++; while (j < f.Length && !(f[j] == '"' && (j + 1 >= f.Length || f[j + 1] != '"'))) { if (f[j] == '"') j++; j++; } continue; }
            if (f[j] == '(' || f[j] == '{' || f[j] == '[') depth++;
            else if (f[j] == ')' || f[j] == '}' || f[j] == ']') depth--;
            else if (f[j] == ',' && depth == 1 && coma < 0) coma = j;
        }
        var col = f.Substring(k + 9, coma - k - 9).Trim();
        var cond = f.Substring(coma + 1, j - 1 - coma - 1);
        f = f.Substring(0, k) + "ClearCollect(" + col + ", Filter(" + col + ", Not(" + cond + ")))" + f.Substring(j);
    }
    return f;
}

// Cambia la llamada JSON(arg, JSONFormat.Compact) por el texto que daría: arg se evalúa y se serializa.
static string ReemplazarJson(RecalcEngine engine, string f)
{
    int i = BuscarFuera(f, "JSON(");
    if (i < 0) return f;
    int j = i + 5, depth = 1, coma = -1;
    for (; j < f.Length && depth > 0; j++)
    {
        if (f[j] == '"') { j++; while (j < f.Length && !(f[j] == '"' && (j + 1 >= f.Length || f[j + 1] != '"'))) { if (f[j] == '"') j++; j++; } continue; }
        if (f[j] == '/' && j + 1 < f.Length && f[j + 1] == '/') { while (j < f.Length && f[j] != '\n') j++; continue; }
        if (f[j] == '(' || f[j] == '{' || f[j] == '[') depth++;
        else if (f[j] == ')' || f[j] == '}' || f[j] == ']') depth--;
        else if (f[j] == ',' && depth == 1 && coma < 0) coma = j;
    }
    var arg = f.Substring(i + 5, (coma > 0 ? coma : j - 1) - i - 5);
    var v = engine.Eval(arg, null, new ParserOptions { AllowsSideEffects = true, NumberIsFloat = true, MaxExpressionLength = 2_000_000 });
    var sb = new StringBuilder(); Serializar(v, sb);
    var lit = "\"" + sb.ToString().Replace("\"", "\"\"") + "\"";
    return f.Substring(0, i) + lit + f.Substring(j);
}

static int BuscarFuera(string f, string que)
{
    for (int k = 0; k < f.Length; k++)
    {
        if (f[k] == '"') { k++; while (k < f.Length && !(f[k] == '"' && (k + 1 >= f.Length || f[k + 1] != '"'))) { if (f[k] == '"') k++; k++; } continue; }
        if (f[k] == '/' && k + 1 < f.Length && f[k + 1] == '/') { while (k < f.Length && f[k] != '\n') k++; continue; }
        if (string.CompareOrdinal(f, k, que, 0, que.Length) == 0 && (k == 0 || !char.IsLetterOrDigit(f[k - 1]))) return k;
    }
    return -1;
}

static void Serializar(FormulaValue v, StringBuilder sb)
{
    switch (v)
    {
        case RecordValue r:
            sb.Append('{'); bool p1 = true;
            foreach (var fl in r.Fields) { if (!p1) sb.Append(','); p1 = false; sb.Append(JsonSerializer.Serialize(fl.Name)).Append(':'); Serializar(fl.Value, sb); }
            sb.Append('}'); break;
        case TableValue t:
            sb.Append('['); bool p2 = true;
            foreach (var row in t.Rows) { if (!p2) sb.Append(','); p2 = false; Serializar(row.Value, sb); }
            sb.Append(']'); break;
        case StringValue s: sb.Append(JsonSerializer.Serialize(s.Value, new JsonSerializerOptions { Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping })); break;
        case NumberValue n: sb.Append(n.Value.ToString("R", CultureInfo.InvariantCulture)); break;
        case BooleanValue b: sb.Append(b.Value ? "true" : "false"); break;
        case BlankValue: sb.Append("null"); break;
        default: throw new Exception("JSON: tipo " + v.GetType().Name);
    }
}

static object? Num(RecordValue r, string n) => r.GetField(n) is NumberValue v ? v.Value : null;
static string? Txt(RecordValue r, string n) => r.GetField(n) is StringValue v ? v.Value : null;
static string? Corto(string? s) => s == null ? null : s.Length > 60 ? s.Substring(0, 40) + $"...({s.Length})" : s;

public class ResetFn : ReflectionFunction
{
    public ResetFn() : base("Reset", FormulaType.Boolean, RecordType.Empty()) { }
    public BooleanValue Execute(RecordValue r) => FormulaValue.New(true);
}
public class ParseJsonFn : ReflectionFunction
{
    public ParseJsonFn() : base("ParseJSONx", FormulaType.UntypedObject, FormulaType.String) { }
    public FormulaValue Execute(StringValue s)
    {
        try { return FormulaValue.New(new JsonUo(JsonDocument.Parse(s.Value).RootElement.Clone())); }
        catch (Exception ex) { return FormulaValue.NewError(new ExpressionError { Message = "ParseJSON: " + ex.Message }); }
    }
}

// Objeto sin tipo sobre un JsonElement (como el de ParseJSON en Power Apps).
public class JsonUo : IUntypedObject
{
    readonly JsonElement e;
    public JsonUo(JsonElement e) { this.e = e; }
    public FormulaType Type => e.ValueKind switch
    {
        JsonValueKind.Object => ExternalType.ObjectType,
        JsonValueKind.Array => ExternalType.ArrayType,
        JsonValueKind.String => FormulaType.String,
        JsonValueKind.Number => FormulaType.Number,
        JsonValueKind.True or JsonValueKind.False => FormulaType.Boolean,
        _ => FormulaType.Blank,
    };
    public IUntypedObject this[int index] => new JsonUo(e[index]);
    public int GetArrayLength() => e.GetArrayLength();
    public bool GetBoolean() => e.GetBoolean();
    public decimal GetDecimal() => e.GetDecimal();
    public double GetDouble() => e.GetDouble();
    public string GetString() => e.GetString()!;
    public string GetUntypedNumber() => e.GetRawText();
    public bool TryGetProperty(string value, out IUntypedObject result)
    {
        if (e.ValueKind == JsonValueKind.Object && e.TryGetProperty(value, out var r)) { result = new JsonUo(r); return true; }
        result = null!; return false;
    }
    public bool TryGetPropertyNames(out IEnumerable<string> propertyNames)
    {
        propertyNames = e.ValueKind == JsonValueKind.Object ? e.EnumerateObject().Select(p => p.Name).ToList() : null!;
        return e.ValueKind == JsonValueKind.Object;
    }
}
