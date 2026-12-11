// Comprobador aproximado de nombres y tipos para fórmulas de pantallas canvas (.pa.yaml -> JSON).
// No es el motor de Studio: sirve para comparar la pantalla nueva con las que ya compilan.
using System.Globalization;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.PowerFx;
using Microsoft.PowerFx.Core;
using Microsoft.PowerFx.Types;

Console.OutputEncoding = System.Text.Encoding.UTF8;
var opts = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };
var data = JsonSerializer.Deserialize<Data>(File.ReadAllText(args[0]), opts)!;
var featNone = (Features)typeof(Features).GetField("None", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static)!.GetValue(null)!;
Features feature;
if (args.Length > 1 && args[1] == "v1") feature = Features.PowerFxV1;
else
{
    // "clásico": None + nombre de columna Value (la app usa Split(...).Value y Distinct(...).Value)
    var ctor = typeof(Features).GetConstructor(System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance, null, new[] { typeof(Features) }, null)!;
    feature = (Features)ctor.Invoke(new object[] { featNone });
    typeof(Features).GetProperty("ConsistentOneColumnTableResult", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.Instance)!.SetValue(feature, true);
}
HashSet<string>? only = args.Length > 2 ? File.ReadAllLines(args[2]).Where(l => l.Trim() != "").ToHashSet() : null;
bool showTypes = Environment.GetEnvironmentVariable("SHOWTYPES") == "1";

FormulaType N = FormulaType.Number, S = FormulaType.String, B = FormulaType.Boolean, C = FormulaType.Color, DT = FormulaType.DateTime;

// ---- option sets (enums de canvas) a partir de los usos
var enumNames = new[] { "Font", "FontWeight", "Align", "TextFormat", "BorderStyle", "Icon", "ImagePosition", "LayoutAlignItems", "LayoutDirection", "LayoutOverflow", "AlignInContainer", "Layout", "ScreenTransition", "NotificationType", "DisplayMode", "VerticalAlign", "LayoutJustifyContent" };
var members = enumNames.ToDictionary(e => e, e => new HashSet<string>());
members["DisplayMode"].UnionWith(new[] { "Edit", "Disabled", "View" });
foreach (var f in data.Formulas)
    if (f.FText is string s)
        foreach (Match m in Regex.Matches(s, @"\b(" + string.Join("|", enumNames) + @")\.('([^']+)'|(\w+))"))
            members[m.Groups[1].Value].Add(m.Groups[3].Success ? m.Groups[3].Value : m.Groups[4].Value);

var config = new PowerFxConfig(feature);
config.EnableSetFunction();
config.EnableRegExFunctions();
var optionSets = new Dictionary<string, OptionSet>();
foreach (var e in enumNames.Where(e => members[e].Count > 0))
{
    var os = new OptionSet(e, DisplayNameUtility.MakeUnique(members[e].Select(m => new KeyValuePair<string, string>(m, m))));
    config.AddOptionSet(os);
    optionSets[e] = os;
}
FormulaType DM = optionSets["DisplayMode"].FormulaType;
config.AddFunction(new ResetFn());
config.AddFunction(new SelectFn());
config.AddFunction(new NotifyFn());

var baseSyms = new SymbolTable { DebugName = "globals" };
baseSyms.EnableMutationFunctions();
var setProps = new SymbolProperties { CanSet = true, CanMutate = true, CanSetMutate = true };

RecordType R(params (string, FormulaType)[] f) { var r = RecordType.Empty(); foreach (var (n, t) in f) r = r.Add(n, t); return r; }

var Ch = R(("Value", S));
var tAdj = R(("Name", S), ("Value", S), ("DisplayName", S), ("AbsoluteUri", S)).ToTable();
var tEnt = R(("ID", N), ("Title", S), ("Codigo", S), ("Descripcion", S), ("Proyecto", S), ("Categoria", Ch), ("Sigla", S), ("Estado", Ch), ("NivelRevision", Ch),
    ("EncargadoEmail", S), ("EncargadoNombre", S), ("EncargadoSeccion", Ch), ("SupervisorEmail", S), ("SupervisorNombre", S), ("SupervisorSeccion", Ch),
    ("GerenteEmail", S), ("GerenteNombre", S), ("GerenteSeccion", Ch), ("EditoresEmails", S), ("EditoresNombres", S), ("InformadosEmails", S),
    ("ResponsableActualEmails", S), ("ResponsableActualNombres", S), ("EnviadoPorEmail", S), ("EnviadoPorNombre", S), ("FechaEstado", DT),
    ("FechaEnvioRevision", DT), ("FechaAprobacion", DT), ("VersionActual", N), ("ComentarioEstado", S), ("UltimoCambioPor", S), ("ArchivoNombre", S),
    ("ArchivoURL", S), ("ArchivoRuta", S), ("CarpetaRuta", S), ("Modified", DT), ("Created", DT), ("Attachments", tAdj));
var tEnc = R(("ID", N), ("Title", S), ("Email", S), ("Rol", Ch), ("Seccion", Ch), ("EntregableID", N), ("Activo", B), ("NotificarAlta", B), ("AgregadoPor", S), ("Created", DT));
var tCom = R(("ID", N), ("Title", S), ("EntregableID", N), ("Codigo", S), ("Comentario", S), ("AutorEmail", S), ("AutorNombre", S), ("DestinatariosEmails", S),
    ("DestinatariosNombres", S), ("Modo", Ch), ("LeidoPor", S), ("VersionArchivo", N), ("EstadoEntregable", S), ("Created", DT));
var tVer = R(("ID", N), ("Title", S), ("EntregableID", N), ("Version", N), ("ArchivoNombre", S), ("ArchivoURL", S), ("Motivo", S), ("SubidoPorNombre", S),
    ("SubidoPorEmail", S), ("EstadoEntregable", S), ("Vigente", B), ("Created", DT));
var tHis = R(("ID", N), ("EntregableID", N), ("FechaEdicionTexto", S), ("ModificadoPor", S), ("ColumnaCambiada", S), ("ValorAnterior", S), ("ValorNuevo", S));
var ds = new SymbolProperties { CanSet = false, CanMutate = true, CanSetMutate = false };
baseSyms.AddVariable("ENTentregables", tEnt.ToTable(), ds, null);
baseSyms.AddVariable("ENTencargados", tEnc.ToTable(), ds, null);
baseSyms.AddVariable("ENTcomentarios", tCom.ToTable(), ds, null);
baseSyms.AddVariable("ENTversiones", tVer.ToTable(), ds, null);
baseSyms.AddVariable("ENThistorial", tHis.ToTable(), ds, null);
baseSyms.AddVariable("colComNuevosEnt", tCom.ToTable(), setProps, null);
baseSyms.AddVariable("colEditoresNuevoEnt", R(("Email", S), ("Nombre", S), ("Seccion", S)).ToTable(), setProps, null);
baseSyms.AddVariable("colDestDet", R(("Email", S), ("Nombre", S), ("Rol", S), ("Sel", B)).ToTable(), setProps, null);
baseSyms.AddVariable("varEnt", tEnt, setProps, null);
baseSyms.AddVariable("varRolEnt", R(("resp", B), ("editor", B), ("sup", B), ("ger", B), ("turno", B), ("revisor", B), ("edicion", B), ("abierto", B), ("participa", B)), setProps, null);
baseSyms.AddVariable("varRespCrearEnt", R(("id", S), ("codigo", S), ("archivourl", S), ("archivonombre", S)), setProps, null);
foreach (var n in "varYo varYoNombre varVistaEnt varPopDet varTabDet varModoComDet".Split(' ')) baseSyms.AddVariable(n, S, setProps, null);
foreach (var n in "varEsAdmin verComNuevosEnt varComVistosEnt verCargandoCrearEnt verCreadoEnt varTimerCrearEnt varEnviarAlCrearEnt varDestinoGerDet varSubirYEnviarDet verCargandoDet varTimerVerDet".Split(' ')) baseSyms.AddVariable(n, B, setProps, null);
config.AddFunction(new SearchUserFn());
config.AddFunction(new CrearRunFn());
config.AddFunction(new ReemplazarRunFn());
config.AddFunction(new LaunchFn());
config.AddFunction(new DefaultsFn("DefaultsEnc", tEnc));
config.AddFunction(new DefaultsFn("DefaultsCom", tCom));

var parser = new ParserOptions { AllowsSideEffects = true, Culture = CultureInfo.GetCultureInfo("en-US"), NumberIsFloat = true, MaxExpressionLength = 1_000_000 };
var engine = new RecalcEngine(config);

// ---- tipos de control
var ctrl = data.Controls.ToDictionary(c => c.Name);
var galleryItem = new Dictionary<string, RecordType>();
RecordType Common() => R(("X", N), ("Y", N), ("Width", N), ("Height", N), ("Visible", B), ("DisplayMode", DM), ("Tooltip", S), ("Fill", C), ("Color", C), ("BorderColor", C), ("Size", N), ("BorderThickness", N));
RecordType CtrlType(Ctl c)
{
    var t = c.Type ?? "";
    var r = Common();
    if (t.Contains("Slider")) r = r.Add("Value", N).Add("Default", N).Add("Min", N).Add("Max", N);
    else if (t.StartsWith("Label")) r = r.Add("Text", S);
    else if (t.Contains("Button")) r = r.Add("Text", S).Add("Pressed", B);
    else if (t.Contains("TextInput")) r = r.Add("Text", S).Add("Default", S);
    else if (t.StartsWith("Image") || t.StartsWith("PenInput")) r = r.Add("Image", S);
    else if (t.StartsWith("RichTextEditor")) r = r.Add("HtmlText", S).Add("Default", S);
    // PP-5: control de adjuntos fuera de un formulario (Name y Value; Value es el archivo).
    else if (t.StartsWith("Attachments")) r = r.Add("Attachments", R(("Name", S), ("Value", S)).ToTable());
    else if (t.Contains("ComboBox"))
    {
        r = r.Add("SearchText", S);
        if (galleryItem.TryGetValue(c.Name, out var it2)) r = r.Add("Selected", it2).Add("SelectedItems", it2.ToTable());
    }
    else if (t.StartsWith("HtmlViewer")) r = r.Add("HtmlText", S);
    else if (t.StartsWith("Gallery"))
    {
        r = r.Add("TemplateWidth", N).Add("TemplateHeight", N);
        if (galleryItem.TryGetValue(c.Name, out var it)) r = r.Add("Selected", it).Add("AllItems", it.ToTable());
    }
    return r;
}

string Prep(string f)
{
    // quitar el '=' y sustituir lo que el motor abierto no tiene (sin tocar cadenas)
    f = f.StartsWith("=") ? f.Substring(1) : f;
    // Navigate(...) completo (sus argumentos son pantallas y variables de contexto) se cambia por true.
    f = SinLlamadas(f, "Navigate");
    var parts = Regex.Split(f, "(\"(?:[^\"]|\"\")*\")");
    for (int i = 0; i < parts.Length; i += 2)
    {
        var p = parts[i];
        p = Regex.Replace(p, @"\bSelf\b", "SelfX");
        p = Regex.Replace(p, @"\bParent\b", "ParentX");
        p = Regex.Replace(p, @"\bRemoveIf\(\s*colComNuevosEnt\s*,", "Filter(colComNuevosEnt,");
        p = Regex.Replace(p, @"NotificationType\.\w+", "\"n\"");
        p = Regex.Replace(p, @"\bOffice365Users\.SearchUser\(", "SearchUserX(");
        p = Regex.Replace(p, @"\bENTcrearEntregable\.Run\(", "CrearRunX(");
        p = Regex.Replace(p, @"\bENTreemplazarArchivo\.Run\(", "ReemplazarRunX(");
        p = Regex.Replace(p, @"\bLaunch\(", "LaunchX(");
        p = Regex.Replace(p, @"\bRefresh\(\s*\w+\s*\)", "true");
        p = Regex.Replace(p, @"\bDefaults\(\s*ENTencargados\s*\)", "DefaultsEnc()");
        p = Regex.Replace(p, @"\bDefaults\(\s*ENTcomentarios\s*\)", "DefaultsCom()");
        p = Regex.Replace(p, @"\bUser\(\)\.Email\b", "\"u\"");
        p = Regex.Replace(p, @"\bUser\(\)\.FullName\b", "\"u\"");
        p = Regex.Replace(p, @"\bResetForm\(\s*\w+\s*\)", "true");
        p = Regex.Replace(p, @"\bNewForm\(\s*\w+\s*\)", "true");
        p = Regex.Replace(p, @"\bChar\(10\)", "\"x\"");
        parts[i] = p;
    }
    // Otro JSON(...) (el motor abierto no lo admite): se cambia por un texto vacío, que es lo que devuelve.
    return SinLlamadas(string.Concat(parts), "JSON", "\"\"");
}

// Cambia cada llamada fn(...) por "true". Los paréntesis se equilibran sin contar los de cadenas y comentarios.
static string SinLlamadas(string f, string fn, string por = "true")
{
    int FinCadena(int i) { int j = i + 1; while (j < f.Length) { if (f[j] == '"') { if (j + 1 < f.Length && f[j + 1] == '"') { j += 2; continue; } return j; } j++; } return f.Length - 1; }
    int FinComentario(int i) { int j = f.IndexOf('\n', i); return j < 0 ? f.Length - 1 : j - 1; }
    var sb = new System.Text.StringBuilder();
    int k = 0;
    while (k < f.Length)
    {
        if (f[k] == '"') { int e = FinCadena(k); sb.Append(f, k, e - k + 1); k = e + 1; continue; }
        if (f[k] == '/' && k + 1 < f.Length && f[k + 1] == '/') { int e = FinComentario(k); sb.Append(f, k, e - k + 1); k = e + 1; continue; }
        bool inicio = k == 0 || !(char.IsLetterOrDigit(f[k - 1]) || f[k - 1] == '_' || f[k - 1] == '.');
        if (inicio && string.CompareOrdinal(f, k, fn + "(", 0, fn.Length + 1) == 0)
        {
            int depth = 0, j = k + fn.Length;
            for (; j < f.Length; j++)
            {
                if (f[j] == '"') { j = FinCadena(j); continue; }
                if (f[j] == '/' && j + 1 < f.Length && f[j + 1] == '/') { j = FinComentario(j); continue; }
                if (f[j] == '(') depth++;
                else if (f[j] == ')' && --depth == 0) break;
            }
            sb.Append(por);
            k = j + 1;
            continue;
        }
        sb.Append(f[k]);
        k++;
    }
    return sb.ToString();
}

var boolProps = new HashSet<string> { "Visible", "Start", "Repeat", "AutoHeight", "AutoPause", "AutoStart", "ShowValue", "ShowScrollbar", "ShowControls", "Reset" };
var numProps = new HashSet<string> { "X", "Y", "Width", "Height", "Size", "HandleSize", "Min", "Max", "Duration", "TemplateSize", "TemplatePadding", "WrapCount", "LayoutGap", "PaddingLeft", "PaddingRight", "PaddingTop", "PaddingBottom", "RadiusTopLeft", "RadiusTopRight", "RadiusBottomLeft", "RadiusBottomRight", "BorderThickness", "FillPortions", "LayoutMinHeight", "LayoutMinWidth", "FocusedBorderThickness", "Default" };
var strProps = new HashSet<string> { "Text", "Tooltip", "AccessibleLabel", "HintText", "Title", "Image" };
// OPPSrepositorio, OPPSpdf.Run, OPPSgetImg.Run, Navigate, User() y varNombreEnviada ya se modelan (Prep): solo se
// omite lo demás.
var skipRx = new Regex(@"\b(DataSourceInfo)\b");

int nErr = 0, nChecked = 0;
RecordType? ItemOf(string? gal) => gal != null && galleryItem.TryGetValue(gal, out var r) ? r : null;
bool EsLista(Ctl c) => (c.Type ?? "").StartsWith("Gallery") || (c.Type ?? "").Contains("ComboBox");
foreach (var c in data.Controls.Where(c => !EsLista(c))) baseSyms.AddVariable(c.Name, CtrlType(c), new SymbolProperties(), null);
foreach (var c in data.Controls.Where(c => (c.Type ?? "").Contains("ComboBox") && c.Gallery == null))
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
}
// primero las galerías en orden de árbol para conocer el tipo de ThisItem
foreach (var c in data.Controls.Where(c => (c.Type ?? "").StartsWith("Gallery")))
{
    var fi = data.Formulas.FirstOrDefault(f => f.Control == c.Name && f.Prop == "Items");
    var fs = fi?.FText; if (fs == null) continue;
    var rule = R(("SelfX", Common().Add("SearchText", S)), ("ParentX", Common()));
    var outer = ItemOf(c.Gallery);
    if (outer != null) rule = rule.Add("ThisItem", outer);
    var res = engine.Check(Prep(fs), parser, ReadOnlySymbolTable.Compose(ReadOnlySymbolTable.NewFromRecord(rule, "rule", false, false), baseSyms));
    if (res.ReturnType is TableType tt) galleryItem[c.Name] = tt.ToRecord();
    else Console.WriteLine($"!! {c.Name}.Items no es tabla: {string.Join(" | ", res.Errors.Select(e => e.Message))}");
}
foreach (var c in data.Controls.Where(c => (c.Type ?? "").StartsWith("Gallery"))) baseSyms.AddVariable(c.Name, CtrlType(c), new SymbolProperties(), null);
// combos dentro de galerías: su Items puede usar ThisItem de la galería
foreach (var c in data.Controls.Where(c => (c.Type ?? "").Contains("ComboBox") && c.Gallery != null))
{
    var fi = data.Formulas.FirstOrDefault(f => f.Control == c.Name && f.Prop == "Items");
    var fs = fi?.FText;
    if (fs != null)
    {
        var rule0 = R(("SelfX", Common().Add("SearchText", S)), ("ParentX", Common()));
        var outer0 = ItemOf(c.Gallery);
        if (outer0 != null) rule0 = rule0.Add("ThisItem", outer0);
        var res0 = engine.Check(Prep(fs), parser, ReadOnlySymbolTable.Compose(ReadOnlySymbolTable.NewFromRecord(rule0, "rule", false, false), baseSyms));
        if (res0.ReturnType is TableType tt0) galleryItem[c.Name] = tt0.ToRecord();
        else Console.WriteLine($"!! {c.Name}.Items no es tabla: {string.Join(" | ", res0.Errors.Select(e => e.Message))}");
    }
    baseSyms.AddVariable(c.Name, CtrlType(c), new SymbolProperties(), null);
}

foreach (var f in data.Formulas)
{
    var fs = f.FText; if (fs == null) continue;
    var id = f.Control + "." + f.Prop;
    if (only != null && !only.Contains(id)) continue;
    var bare = Regex.Replace(Regex.Replace(Regex.Replace(fs, "\"(?:[^\"]|\"\")*\"", "\"\""), @"//[^
]*", ""), @"/\*.*?\*/", "", RegexOptions.Singleline);
    if (skipRx.IsMatch(bare) || f.Prop == "Logo") { if (Environment.GetEnvironmentVariable("SHOWSKIP") == "1") Console.WriteLine($"SKIP {id}"); continue; }
    var c = ctrl[f.Control];
    var self = CtrlType(c);
    var parent = c.Parent != null && ctrl.ContainsKey(c.Parent) ? CtrlType(ctrl[c.Parent]) : Common();
    var rule = R(("SelfX", self), ("ParentX", parent));
    RecordType? item = (c.Type ?? "").StartsWith("Gallery") && f.Prop.StartsWith("On") ? ItemOf(c.Name) : ItemOf(c.Gallery);
    if (item != null) rule = rule.Add("ThisItem", item);
    var syms = ReadOnlySymbolTable.Compose(ReadOnlySymbolTable.NewFromRecord(rule, "rule", false, false), baseSyms);
    var src = Prep(fs);
    var res = engine.Check(src, parser, syms);
    nChecked++;
    var errs = res.Errors.Where(e => e.Severity >= ErrorSeverity.Severe).ToList();
    foreach (var e in errs)
    {
        nErr++;
        var ini = e.Span?.Min ?? 0;
        var line = src.Substring(0, Math.Min(ini, src.Length)).Count(ch => ch == '\n') + 1;
        var st = Math.Max(0, ini - 30);
        var frag = src.Substring(st, Math.Min(90, src.Length - st)).Replace("\n", " ");
        Console.WriteLine($"ERR {id} (l.{line}): {e.Message} || ...{frag}...");
    }
    foreach (var e in res.Errors.Where(e => e.Severity < ErrorSeverity.Severe))
        Console.WriteLine($"WARN {id}: {e.Message}");
    if (errs.Count == 0 && res.ReturnType != null && !f.Prop.StartsWith("On"))
    {
        var rt = res.ReturnType;
        string? want = boolProps.Contains(f.Prop) ? "Boolean" : numProps.Contains(f.Prop) && !(c.Type ?? "").Contains("TextInput") && !(c.Type ?? "").StartsWith("RichText") ? "Number" : strProps.Contains(f.Prop) ? "String" : null;
        string got = rt is BooleanType ? "Boolean" : rt is NumberType || rt is DecimalType ? "Number" : rt is StringType ? "String" : rt.GetType().Name;
        if (want != null && want != got) Console.WriteLine($"TYPE {id}: se esperaba {want}, da {got}");
        if (showTypes) Console.WriteLine($"T {id}: {got}");
    }
}
Console.WriteLine($"{nChecked} fórmulas revisadas, {nErr} errores ({feature})");

record Data(List<Ctl> Controls, List<Fml> Formulas);
record Ctl(string Name, string? Type, string? Parent, string? Gallery, List<string> Props);
record Fml(string Control, string Prop, JsonElement F)
{
    public string? FText => F.ValueKind == JsonValueKind.String ? F.GetString() : null;
}

public class ResetFn : ReflectionFunction
{
    public ResetFn() : base("Reset", FormulaType.Boolean, RecordType.Empty()) { }
    public BooleanValue Execute(RecordValue r) => FormulaValue.New(true);
}
public class SelectFn : ReflectionFunction
{
    public SelectFn() : base("Select", FormulaType.Boolean, RecordType.Empty()) { }
    public BooleanValue Execute(RecordValue r) => FormulaValue.New(true);
}
public class NotifyFn : ReflectionFunction
{
    public NotifyFn() : base("Notify", FormulaType.Boolean, FormulaType.String, FormulaType.String) { }
    public BooleanValue Execute(StringValue r, StringValue t) => FormulaValue.New(true);
}
public class SearchUserFn : ReflectionFunction
{
    static readonly RecordType Arg = RecordType.Empty().Add("searchTerm", FormulaType.String).Add("top", FormulaType.Number);
    static readonly RecordType U = RecordType.Empty().Add("DisplayName", FormulaType.String).Add("Mail", FormulaType.String);
    public SearchUserFn() : base("SearchUserX", U.ToTable(), Arg) { }
    public TableValue Execute(RecordValue r) => throw new NotSupportedException();
}
public class CrearRunFn : ReflectionFunction
{
    static readonly RecordType Resp = RecordType.Empty().Add("id", FormulaType.String).Add("codigo", FormulaType.String).Add("archivourl", FormulaType.String).Add("archivonombre", FormulaType.String);
    static readonly RecordType Arch = RecordType.Empty().Add("name", FormulaType.String).Add("contentBytes", FormulaType.String);
    public CrearRunFn() : base("CrearRunX", Resp, FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String,
        FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String, Arch) { }
    public RecordValue Execute(StringValue a, StringValue b, StringValue c, StringValue d, StringValue e, StringValue f, StringValue g, StringValue h, StringValue i,
        StringValue j, StringValue k, StringValue l, StringValue m, RecordValue n) => throw new NotSupportedException();
}
public class ReemplazarRunFn : ReflectionFunction
{
    static readonly RecordType Resp = RecordType.Empty().Add("version", FormulaType.String).Add("archivourl", FormulaType.String);
    static readonly RecordType Arch = RecordType.Empty().Add("name", FormulaType.String).Add("contentBytes", FormulaType.String);
    public ReemplazarRunFn() : base("ReemplazarRunX", Resp, FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String, Arch) { }
    public RecordValue Execute(StringValue a, StringValue b, StringValue c, StringValue d, StringValue e, RecordValue f) => throw new NotSupportedException();
}
public class LaunchFn : ReflectionFunction
{
    public LaunchFn() : base("LaunchX", FormulaType.Boolean, FormulaType.String) { }
    public BooleanValue Execute(StringValue s) => FormulaValue.New(true);
}
public class DefaultsFn : ReflectionFunction
{
    public DefaultsFn(string n, RecordType t) : base(n, t) { }
    public RecordValue Execute() => throw new NotSupportedException();
}
