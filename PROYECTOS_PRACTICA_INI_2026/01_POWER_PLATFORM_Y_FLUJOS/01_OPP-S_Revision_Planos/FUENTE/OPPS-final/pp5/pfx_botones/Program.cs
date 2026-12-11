// Ejecuta los OnSelect REALES de "Enviar" (btnConfEnviar_2) y "Editar otra pág y enviar" (Button1) con el intérprete
// abierto de Power Fx (modo clásico de la app), en varios casos: qué nombre recibe OPPSpdf, qué avisos salen y cómo
// quedan las variables. OPPSpdf.Run, Notify, Navigate, Refresh y User() se simulan y se anotan.
// Uso: PfxBotones <formulas_botones.json>
using System.Globalization;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.PowerFx;
using Microsoft.PowerFx.Types;

Console.OutputEncoding = System.Text.Encoding.UTF8;
var formulas = JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(args[0]))!;
var parser = new ParserOptions { AllowsSideEffects = true, Culture = CultureInfo.GetCultureInfo("en-US"), NumberIsFloat = true };
FormulaType N = FormulaType.Number, S = FormulaType.String, B = FormulaType.Boolean;
RecordType R(params (string, FormulaType)[] c) { var r = RecordType.Empty(); foreach (var (n, t) in c) r = r.Add(n, t); return r; }
var tEdit = R(("Nombre", S), ("Uri", S), ("Svg", S), ("Formas", S));
var tProy = R(("Id", N), ("Value", S));
var tRepo = R(("ID", N), ("File name with extension", S), ("Full Path", S), ("ProyID", tProy));

const string CARPETA = "OPPSrepositorio/QQQ_Conceptual_28_10_2026_19_15/";
const string CARPETA_PUNTO = "OPPSrepositorio/X_Final_28_10_2026_13_40/DAM-QRH-SM Ver 5.2 - SmartMoor Series II/";
var casos = new List<Caso>
{
    // Inicio > Ver comentarios > Modificar > Editar (Button5_1): varEdición y varEditarRechazado en true, el archivo
    // abierto es el rechazado (varRutaReemplazo). gblNombre sale como lo arma Timer3 (hasta el primer punto).
    new("rechazo", rech: true, edic: true, ruta: CARPETA + "PA Sist_img.svg", reemplazo: CARPETA + "PA Sist_img.svg",
        nombre: "PA Sist_img", repo: new[] { CARPETA + "PA Sist.png", CARPETA + "PA Sist_img.svg" }),
    new("rechazo, carpeta con punto", rech: true, edic: true, ruta: CARPETA_PUNTO + "DAM-QRH-SM Ver 5_img.svg",
        reemplazo: CARPETA_PUNTO + "DAM-QRH-SM Ver 5_img.svg", nombre: "DAM-QRH-SM Ver 5",
        repo: new[] { CARPETA_PUNTO + "DAM-QRH-SM Ver 5_img.svg" }),
    new("rechazo, mayúsculas distintas", rech: true, edic: true, ruta: CARPETA + "PA Sist_img.svg",
        reemplazo: CARPETA.ToLower() + "pa sist_img.svg", nombre: "PA Sist_img", repo: new[] { CARPETA + "PA Sist_img.svg" }),
    new("rechazo, doble clic (ya se está enviando)", rech: true, edic: true, ruta: CARPETA + "PA Sist_img.svg",
        reemplazo: CARPETA + "PA Sist_img.svg", nombre: "PA Sist_img", repo: new[] { CARPETA + "PA Sist_img.svg" }, guardando: true),
    new("normal, nombre nuevo", rech: false, edic: false, ruta: CARPETA + "foto.png", reemplazo: "",
        nombre: "foto", repo: new[] { CARPETA + "foto.png" }),
    new("normal, nombre que ya existe", rech: false, edic: false, ruta: CARPETA + "foto.png", reemplazo: "",
        nombre: "foto", repo: new[] { CARPETA + "foto.png", CARPETA + "foto_img.svg" }),
    new("normal, varEditarRechazado en blanco", rech: null, edic: false, ruta: CARPETA + "foto.png", reemplazo: CARPETA + "PA Sist_img.svg",
        nombre: "foto", repo: new[] { CARPETA + "foto.png", CARPETA + "foto_img.svg" }),
    // "Reemplazar": borra el rechazado y se edita un adjunto, con varEditarRechazado todavía en true.
    new("reemplazar (adjunto), nombre nuevo", rech: true, edic: false, ruta: CARPETA + "foto.png", reemplazo: CARPETA + "foto_img.svg",
        nombre: "foto", repo: new[] { CARPETA + "foto.png" }),
    // Lo mismo con varEdición en true de antes (Inicio la deja así) y foto.svg ya guardado: no debe pisarlo.
    new("reemplazar (adjunto), varEdición vieja y nombre que ya existe", rech: true, edic: true, ruta: CARPETA + "foto.png",
        reemplazo: CARPETA + "foto_img.svg", nombre: "foto", repo: new[] { CARPETA + "foto.png", CARPETA + "foto.svg" }),
    // Nombre del rechazado con la casilla vacía (no debería pasar: está bloqueada y viene llena).
    new("rechazo, casilla vacía", rech: true, edic: true, ruta: CARPETA + "PA Sist_img.svg", reemplazo: CARPETA + "PA Sist_img.svg",
        nombre: "PA Sist_img", repo: new[] { CARPETA + "PA Sist_img.svg" }, casilla: ""),
};

foreach (var clave in formulas.Keys)
foreach (var conInforme in new[] { false, true })
{
    Console.WriteLine($"\n=== {clave} " + (conInforme ? "CON informe" : "SIN informe"));
    foreach (var c in casos)
    {
        var log = new List<string>();
        var engine = Motor(log);
        engine.UpdateVariable("gblGuardando", FormulaValue.New(c.Guardando));
        engine.UpdateVariable("varEditarRechazado", c.Rech is bool rb ? FormulaValue.New(rb) : FormulaValue.NewBlank(B));
        engine.UpdateVariable("varEdición", FormulaValue.New(c.Edic));
        engine.UpdateVariable("verContainerAttchments", FormulaValue.New(true));
        engine.UpdateVariable("gblConfirmar", FormulaValue.New(true));
        foreach (var (n, v) in new[] { ("imgFullPath", c.Ruta), ("imgFullPath2", c.Ruta), ("gblNombre", c.Nombre),
                     ("varRutaReemplazo", c.Reemplazo), ("varIdentifier", "1739"), ("varUserUnidad", "OPPS"),
                     ("gblRutaDestino", ""), ("gblEstado", "") })
            engine.UpdateVariable(n, FormulaValue.New(v));
        engine.UpdateVariable("varProyIDeditado", FormulaValue.New(156.0));
        engine.UpdateVariable("txtNombreDestino_2", Rec((("Text", c.Casilla ?? c.Nombre))));
        engine.UpdateVariable("RichTextEditor1", Rec(("HtmlText", "<p>Archivo editado</p>")));
        engine.UpdateVariable("Label4_4", Rec(("Text", "")));
        engine.UpdateVariable("Label10", Rec(("Text", "pdf")));
        var tAdj = R(("Name", S), ("Value", S));
        var adj = conInforme ? new[] { FormulaValue.NewRecordFromFields(tAdj, new NamedValue("Name", FormulaValue.New("Informe técnico.pdf")), new NamedValue("Value", FormulaValue.New("blob:informe"))) } : new RecordValue[0];
        engine.UpdateVariable("attInformeEdicion_2", FormulaValue.NewRecordFromFields(new NamedValue("Attachments", FormulaValue.NewTable(tAdj, adj))));
        engine.UpdateVariable("colEditadas", FormulaValue.NewTable(tEdit, FormulaValue.NewRecordFromFields(tEdit,
            new NamedValue("Nombre", FormulaValue.New("e1")), new NamedValue("Uri", FormulaValue.New("")),
            new NamedValue("Svg", FormulaValue.New("<svg/>")), new NamedValue("Formas", FormulaValue.New("")))));
        var filas = c.Repo.Select((p, i) => FormulaValue.NewRecordFromFields(tRepo,
            new NamedValue("ID", FormulaValue.New(1700.0 + i)), new NamedValue("File name with extension", FormulaValue.New(p.Split('/').Last())),
            new NamedValue("Full Path", FormulaValue.New(p)),
            new NamedValue("ProyID", FormulaValue.NewRecordFromFields(tProy, new NamedValue("Id", FormulaValue.New(156.0)), new NamedValue("Value", FormulaValue.New("156"))))));
        engine.UpdateVariable("OPPSrepositorio", FormulaValue.NewTable(tRepo, filas));
        var r = engine.Eval(Prep(formulas[clave]), null, parser);
        var err = r is ErrorValue ev ? " ERROR " + string.Join("; ", ev.Errors.Select(x => x.Message)) : "";
        string V(string n) => engine.GetValue(n) switch { BooleanValue b => b.Value.ToString().ToLower(), BlankValue => "blank", StringValue s => s.Value, var x => x.ToString()! };
        Console.WriteLine($"- {c.Titulo}:{err}");
        foreach (var l in log) Console.WriteLine("    " + l);
        Console.WriteLine($"    varEdición={V("varEdición")} varEditarRechazado={V("varEditarRechazado")} gblGuardando={V("gblGuardando")} " +
                          $"colEditadas={((TableValue)engine.GetValue("colEditadas")).Rows.Count()} gblEstado=\"{V("gblEstado")}\"");
    }
}

RecordValue Rec(params (string, string)[] c) => FormulaValue.NewRecordFromFields(c.Select(x => new NamedValue(x.Item1, FormulaValue.New(x.Item2))).ToArray());

RecalcEngine Motor(List<string> log)
{
    var featNone = (Features)typeof(Features).GetField("None", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static)!.GetValue(null)!;
    var ctor = typeof(Features).GetConstructor(System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance, null, new[] { typeof(Features) }, null)!;
    var feature = (Features)ctor.Invoke(new object[] { featNone });
    typeof(Features).GetProperty("ConsistentOneColumnTableResult", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.Instance)!.SetValue(feature, true);
    var config = new PowerFxConfig(feature);
    config.EnableSetFunction();
    config.SymbolTable.EnableMutationFunctions();
    config.AddFunction(new OPPSpdfRunFn(log));
    config.AddFunction(new NotifyFn(log));
    config.AddFunction(new NavegarFn(log));
    config.AddFunction(new InformeRunFn(log));
    config.AddFunction(new ResetInformeFn(log));
    return new RecalcEngine(config);
}

// Sustituye lo que el motor abierto no tiene, sin tocar cadenas ni comentarios.
static string Prep(string f)
{
    f = f.StartsWith("=") ? f.Substring(1) : f;
    f = Navegaciones(f);
    var parts = Regex.Split(f, "(\"(?:[^\"]|\"\")*\"|//[^\n]*)");
    for (int i = 0; i < parts.Length; i += 2)
    {
        var p = parts[i];
        p = Regex.Replace(p, @"NotificationType\.(\w+)", "\"$1\"");
        p = Regex.Replace(p, @"\bOPPSpdf\.Run\(", "OPPSpdfRun(");
        p = Regex.Replace(p, @"\bUser\(\)\.Email\b", "\"Usuario@Pancanal.com\"");
        p = Regex.Replace(p, @"\bRefresh\(\s*OPPSrepositorio\s*\)", "true");
        p = Regex.Replace(p, @"\bSet\(\s*varNombreEnviada\s*,\s*\w+\s*\)", "true");
        p = Regex.Replace(p, @"\bReset\(\s*galEditadas_3\s*\)", "true");
        p = Regex.Replace(p, @"\bOPPSinformeAdjunto\.Run\(", "InformeRunX(");
        p = Regex.Replace(p, @"\bReset\(\s*attInformeEdicion_2\s*\)", "ResetInformeX()");
        parts[i] = p;
    }
    return string.Concat(parts);
}

// Navigate(pantalla, ...) -> NavegarX("pantalla").
static string Navegaciones(string f)
{
    var sb = new System.Text.StringBuilder();
    int k = 0;
    while (k < f.Length)
    {
        if (f[k] == '"') { int e = f.IndexOf('"', k + 1); while (e + 1 < f.Length && f[e + 1] == '"') e = f.IndexOf('"', e + 2); sb.Append(f, k, e - k + 1); k = e + 1; continue; }
        if (f[k] == '/' && k + 1 < f.Length && f[k + 1] == '/') { int e = f.IndexOf('\n', k); if (e < 0) e = f.Length; sb.Append(f, k, e - k); k = e; continue; }
        if (string.CompareOrdinal(f, k, "Navigate(", 0, 9) == 0 && (k == 0 || !char.IsLetterOrDigit(f[k - 1])))
        {
            int depth = 0, j = k + 8, coma = -1;
            for (; j < f.Length; j++)
            {
                if (f[j] == '"') { j = f.IndexOf('"', j + 1); continue; }
                if (f[j] == '(' || f[j] == '{') depth++;
                else if (f[j] == ')' || f[j] == '}') { if (--depth == 0) break; }
                else if (f[j] == ',' && depth == 1 && coma < 0) coma = j;
            }
            var pantalla = f.Substring(k + 9, (coma < 0 ? j : coma) - k - 9).Trim();
            sb.Append($"NavegarX(\"{pantalla}\")");
            k = j + 1;
            continue;
        }
        sb.Append(f[k]);
        k++;
    }
    return sb.ToString();
}

class Caso
{
    public string Titulo, Ruta, Reemplazo, Nombre, Casilla;
    public bool? Rech;
    public bool Edic, Guardando;
    public string[] Repo;
    public Caso(string titulo, bool? rech, bool edic, string ruta, string reemplazo, string nombre, string[] repo,
                bool guardando = false, string casilla = null)
    {
        Titulo = titulo; Rech = rech; Edic = edic; Ruta = ruta; Reemplazo = reemplazo; Nombre = nombre; Repo = repo;
        Guardando = guardando; Casilla = casilla;
    }
}

public class OPPSpdfRunFn : ReflectionFunction
{
    readonly List<string> log;
    public OPPSpdfRunFn(List<string> log) : base("OPPSpdfRun", FormulaType.Boolean, FormulaType.String, FormulaType.String, FormulaType.String,
        FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String,
        FormulaType.String, FormulaType.String) { this.log = log; }
    public BooleanValue Execute(StringValue nombre, StringValue img, StringValue nombre2, StringValue img2, StringValue ruta, StringValue proy,
        StringValue attach, StringValue email, StringValue coment, StringValue unidad, StringValue pdf)
    {
        log.Add($"OPPSpdf.Run(nombre=\"{nombre.Value}\", ruta=\"{ruta.Value}\", nombre2=\"{nombre2.Value}\", proy={proy.Value}, attach={attach.Value}, email={email.Value}, pdf=\"{pdf.Value}\")");
        return FormulaValue.New(true);
    }
}
public class NotifyFn : ReflectionFunction
{
    readonly List<string> log;
    public NotifyFn(List<string> log) : base("Notify", FormulaType.Boolean, FormulaType.String, FormulaType.String) { this.log = log; }
    public BooleanValue Execute(StringValue m, StringValue t) { log.Add($"Notify[{t.Value}] {m.Value}"); return FormulaValue.New(true); }
}
public class NavegarFn : ReflectionFunction
{
    readonly List<string> log;
    public NavegarFn(List<string> log) : base("NavegarX", FormulaType.Boolean, FormulaType.String) { this.log = log; }
    public BooleanValue Execute(StringValue p) { log.Add($"Navigate({p.Value})"); return FormulaValue.New(true); }
}
public class InformeRunFn : ReflectionFunction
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
