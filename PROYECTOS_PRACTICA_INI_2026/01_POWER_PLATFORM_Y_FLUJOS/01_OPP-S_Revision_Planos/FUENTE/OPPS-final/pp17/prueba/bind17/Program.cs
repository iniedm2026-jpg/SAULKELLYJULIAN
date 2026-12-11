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
var tForma = R(("Id", N), ("Tipo", S), ("X", N), ("Y", N), ("W", N), ("H", N), ("Color", S), ("Grosor", N), ("Opacidad", N), ("Texto", S), ("Num", N), ("Tam", N), ("Ang", N));
var tTrazo = R(("Id", N), ("Uri", S), ("RX", N), ("RY", N), ("RW", N), ("RH", N));
var tDesh = R(("Orden", N), ("Accion", S), ("Origen", S), ("IdForma", N), ("Trazos", N), ("Antes", tForma),
              ("RecX", N), ("RecY", N), ("RecW", N), ("RecH", N));
var tEdit = R(("Nombre", S), ("Uri", S), ("Svg", S), ("Formas", S), ("Cuando", DT));
baseSyms.AddVariable("colFormas", tForma.ToTable(), setProps, null);
baseSyms.AddVariable("colTrazos", tTrazo.ToTable(), setProps, null);
baseSyms.AddVariable("colDeshacer", tDesh.ToTable(), setProps, null);
baseSyms.AddVariable("colEditadas", tEdit.ToTable(), setProps, null);
var tRecup = R(("Clase", N), ("Nivel", N), ("Orden", N), ("Tipo", S), ("X", N), ("Y", N), ("W", N), ("H", N), ("Color", S), ("Grosor", N), ("Opacidad", N), ("Texto", S), ("Num", N), ("Tam", N), ("Ang", N), ("Filas", N));
baseSyms.AddVariable("colRecup", tRecup.ToTable(), setProps, null);

// varProyIDeditado es número: llega por Navigate desde scrInicio con ThisItem.ID de OPPSproyectos.
var nums = "gblSel gblVisW gblVisH gblVisX gblVisY gblRecW gblRecH gblRecX gblRecY gblAncho gblAlto gblZoom gblContador gblCelda gblMovPrevX gblMovPrevY gblMovId gblGrosor gblTam gblOpacidad gblNumero gblLienzoW gblLienzoH gblP1X gblP1Y gblP1Col gblP1Fil gblLeyTam gblCW gblCH varProyIDeditado".Split(' ');
var bools = "gblMovArrastre gblMovArmado gblRegTam gblCorteSerie gblPulsoMov gblPulso gblHayP1 gblConfirmar gblVerRejilla varAviso gblFondoEsSvg gblVerLeyenda inicioTimer InicioTimerEdicionGuardado varEditarRechazado varEdición verContainerAttchments varTimerRecargarIMG InicioTimerGetPDF inicioTimerMov varTimerRecargarIMGMov InicioTimerPDF gblGuardando gblRecupera gblRecOk2".Split(' ');
var strs = "gblHerramienta gblTintaVacia gblEstado gblBase64 gblNombre gblBiblioRaw imgFullPath imgFullPath2 gblLeyEsquina gblColor gblRutaDestino gblBiblioNombre gblBiblioId gblSimNombre gblSimColor gblFondoLienzo gblBiblioUrl gblBiblioMime gblDiagImg gblDiag gblCarpetaActual PDForIMG PDFIdentifier rutaPdfPrev rutapreviapdf varDisplayName varUserUnidad varIdentifier gblFormasPrevias varRutaReemplazo".Split(' ');
foreach (var n in nums) baseSyms.AddVariable(n, N, setProps, null);
foreach (var n in bools) baseSyms.AddVariable(n, B, setProps, null);
foreach (var n in strs) baseSyms.AddVariable(n, S, setProps, null);
baseSyms.AddVariable("gblBiblioResp", R(("imgsvg", S)), setProps, null);
baseSyms.AddVariable("logoblue", S, setProps, null);
// OPPSrepositorio (biblioteca de SharePoint): solo las columnas que usan las fórmulas del editor. ProyID es un
// lookup a OPPSproyectos (campo ID): Id número, Value texto.
var tRepo = R(("ID", N), ("File name with extension", S), ("Full Path", S), ("ProyID", R(("Id", N), ("Value", S))),
              ("ImgPDF", S), ("editcreate", S), ("NameFilter", S));
baseSyms.AddVariable("OPPSrepositorio", tRepo.ToTable(), new SymbolProperties(), null);
baseSyms.AddVariable("colAdjOPPSExist", tRepo.ToTable(), setProps, null);
// PP-11: lista OPPSsimbolos (catálogo de símbolos) y colecciones del editor y de scrSimbolos.
// PP-17: columnas Clase, Grupo, Dibujo y Gira (grupos y símbolos oficiales creados en la pantalla Símbolos).
var tSimSP = R(("ID", N), ("Title", S), ("Codigo", S), ("Forma", S), ("Color", S), ("Letra", S), ("ColorLetra", S), ("Orden", N), ("Estado", S), ("Clase", S), ("Grupo", S), ("Dibujo", S), ("Gira", S));
baseSyms.AddVariable("OPPSsimbolos", tSimSP.ToTable(), setProps, null);
baseSyms.AddVariable("colSimLista", tSimSP.ToTable(), setProps, null);
// PP-14: colSimOtros (filas de «Otros símbolos»: los activos de la lista y los 8 de siempre).
baseSyms.AddVariable("colSimOtros", tSimSP.ToTable(), setProps, null);
baseSyms.AddVariable("gblSimGuardado", tSimSP, setProps, null);
var tSimCat = R(("Cod", S), ("Nom", S), ("Col", S), ("Icono", S));
baseSyms.AddVariable("colSimBase", tSimCat.ToTable(), setProps, null);
// PP-12: símbolos estándar (colSimEst) y lista por carpetas (colSimFilas, colSimbolos con EsCat, Cat y Ord).
var tSimMenu = R(("EsCat", B), ("Cat", S), ("Ord", N), ("Cod", S), ("Nom", S), ("Col", S), ("Icono", S));
baseSyms.AddVariable("colSimbolos", tSimMenu.ToTable(), setProps, null);
baseSyms.AddVariable("colSimFilas", tSimMenu.ToTable(), setProps, null);
baseSyms.AddVariable("colSimEst", R(("CodE", S), ("Cat", S), ("Nom", S), ("Dib", S), ("Gira", B), ("Ver", B)).ToTable(), setProps, null);
baseSyms.AddVariable("colSimGrupos", R(("c", S), ("n", N), ("k", S)).ToTable(), setProps, null);
baseSyms.AddVariable("gblSimAbiertas", S, setProps, null);
foreach (var n in "gblSimEdId gblSimOrdenEd".Split(' ')) baseSyms.AddVariable(n, N, setProps, null);
foreach (var n in "gblSimActivoEd gblSimMsgError gblSimGuardando varEsOPPS varEsAdmin".Split(' ')) baseSyms.AddVariable(n, B, setProps, null);
foreach (var n in "gblSimForma gblSimColEd gblSimLetraCol gblSimMsg gblSimNomEd gblSimLetraEd".Split(' ')) baseSyms.AddVariable(n, S, setProps, null);
config.AddFunction(new OPPSpdfRunFn());
config.AddFunction(new OPPSgetImgRunFn());
config.AddFunction(new OPPSinformeRunFn());
config.AddFunction(new ParseJsonFn());
config.AddFunction(new OPPSdxfASvgRunFn());
config.AddFunction(new OPPSpreRunFn());
// PP-16: listas y variables de «Agregar adjunto» (scrInicio).
FormulaType D = FormulaType.Date;
var tProy = R(("ID", N), ("No", S), ("Descripcion", S), ("Seguimiento", S), ("Estado", R(("Value", S))), ("ConceptualFinal", R(("Value", S))),
              ("Supervisor_OPPS", R(("Id", N), ("Value", S))), ("Encargado_OPPS", R(("Id", N), ("Value", S))), ("Encargado_INI", R(("Id", N), ("Value", S))),
              ("Recibido_OPPS", D), ("Devuelto_OPPS", D), ("Fecha_vencimiento", D), ("Dias_Faltantes", S), ("ComentariosAprobadosRechazados", R(("Value", S))));
baseSyms.AddVariable("OPPSproyectos", tProy.ToTable(), setProps, null);
var tTraza = R(("ID", N), ("Title", S), ("ProyectoID", N), ("Descripcion", S), ("Estado", S), ("ConceptualFinal", S), ("Seguimiento", S),
               ("SupervisorOPPS", S), ("EncargadoOPPS", S), ("EncargadoINI", S), ("RecibidoOPPS", D), ("DevueltoOPPS", D), ("FechaVencimiento", D),
               ("DiasFaltantes", S), ("ComentariosAprobadosRechazados", S), ("FechaCambio", DT), ("FechaCambioTexto", S), ("FechaHoraCambioTexto", S),
               ("ModificadoPor", S), ("TipoAdjuntos", S), ("CantidadAdjuntos", N), ("AdjuntosJSON", S), ("Comentarios", S),
               ("ComentariosRechazados", S), ("CantidadComentarios", N), ("CantidadRechazados", N));
baseSyms.AddVariable("OPP-S trazabilidad", tTraza.ToTable(), setProps, null);
TrazaTipo.T = tTraza;
baseSyms.AddVariable("varIDproySeleccionado", N, setProps, null);
baseSyms.AddVariable("varAdjOPPSProy", tProy, setProps, null);
foreach (var n in "verAgregarAdjOPPS varSubiendoAdjOPPS varTmrAdjOPPS".Split(' ')) baseSyms.AddVariable(n, B, setProps, null);
baseSyms.AddVariable("varAdjOPPSVueltas", N, setProps, null);
baseSyms.AddVariable("varAdjOPPSRuta", S, setProps, null);
// PP-17: pantalla Símbolos (grupos, símbolos oficiales, convertidor y lector de .svg).
foreach (var n in "gblSimModo gblSimTab gblSimArbolAbiertas gblGrpClave gblGrpNomEd gblGrpMsg gblOfiNomEd gblOfiGrupo gblOfiDib gblOfiDibAnt gblOfiSvgTexto gblOfiSvgConvertido gblOfiRes gblOfiMsg gblOfiS1 gblOfiB64".Split(' ')) baseSyms.AddVariable(n, S, setProps, null);
baseSyms.AddVariable("gblOfiDxfNota", FormulaType.String, setProps, null);
baseSyms.AddVariable("gblOfiDxfRes", RecordType.Empty().Add("ok", FormulaType.String).Add("svg", FormulaType.String).Add("mensaje", FormulaType.String).Add("omitidas", FormulaType.String), setProps, null);
foreach (var n in "gblOfiGuardando gblGrpGuardando gblOfiLeerArch gblOfiDxfConv gblGrpEstandar gblGrpActivoEd gblGrpMsgError gblOfiGira gblOfiActivoEd gblOfiMsgError".Split(' ')) baseSyms.AddVariable(n, B, setProps, null);
foreach (var n in "gblGrpEdId gblGrpOrdenEd gblOfiEdId gblOfiOrdenEd".Split(' ')) baseSyms.AddVariable(n, N, setProps, null);
baseSyms.AddVariable("colSimEstS", R(("CodE", S), ("Cat", S), ("Nom", S), ("Dib", S)).ToTable(), setProps, null);
baseSyms.AddVariable("colSimGruposS", R(("Clave", S), ("Nom", S), ("Std", B), ("Id", N), ("Ord", N), ("OrdenL", N), ("Activo", B)).ToTable(), setProps, null);
baseSyms.AddVariable("colSimArbol", R(("T", S), ("Clave", S), ("Nom", S), ("Std", B), ("Id", N), ("Activo", B), ("OrdenL", N), ("Ord", N), ("Dib", S)).ToTable(), setProps, null);
var tTk = R(("I", N), ("T", S), ("Tag", B), ("Cierra", B), ("Sola", B), ("Nom", S), ("D", N));
baseSyms.AddVariable("colOfiTk", tTk.ToTable(), setProps, null);
var tTk2 = tTk.Add("DA", N).Add("Fill", S).Add("Stroke", S).Add("Oculto", B);
foreach (var n in "AX AY AW AH ARX ARY ACX ACY AR AX1 AY1 AX2 AY2 ADX ADY APts AD ATr AVb AFs ALs ATa AFf AFw AFst ADb".Split(' ')) tTk2 = tTk2.Add(n, S);
baseSyms.AddVariable("colOfiTk2", tTk2.ToTable(), setProps, null);
baseSyms.AddVariable("gblOfiCaja", R(("Hay", B), ("W", N), ("H", N), ("F", N), ("TX", N), ("TY", N), ("FS", N)), setProps, null);
baseSyms.AddVariable("colOfiTk3", R(("I", N), ("Out", S)).ToTable(), setProps, null);
baseSyms.AddVariable("colOfiBy", R(("I", N), ("B", N)).ToTable(), setProps, null);
baseSyms.AddVariable("colAdjOPPS", R(("Original", S), ("Contenido", S), ("Ext", S), ("Nuevo", S)).ToTable(), setProps, null);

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
    else if (t.StartsWith("Form")) r = r.Add("LastSubmit", TrazaTipo.T).Add("Error", S);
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
        p = Regex.Replace(p, @"JSON\(\s*penTrazos_(\w+)\.Image\s*,\s*JSONFormat\.IncludeBinaryData\s*\)", "(\"\" & penTrazos_$1.Image)");
        p = Regex.Replace(p, @"JSON\(\s*colFormas\s*,\s*JSONFormat\.Compact\s*\)", "(\"\" & CountRows(colFormas))");
        p = Regex.Replace(p, @"\bRemoveIf\(", "Filter(");
        p = Regex.Replace(p, @"\bDefaults\((\w+)\)", "First($1)");
        p = Regex.Replace(p, @"NotificationType\.\w+", "\"n\"");
        // El flujo OPPSpdf, el usuario, Refresh de SharePoint y la variable que guarda un control.
        p = Regex.Replace(p, @"\bOPPSpdf\.Run\(", "OPPSpdfRun(");
        p = Regex.Replace(p, @"\bOPPSgetImg\.Run\(", "OPPSgetImgRun(");
        p = Regex.Replace(p, @"\bOPPSinformeAdjunto\.Run\(", "OPPSinformeRun(");
        p = Regex.Replace(p, @"\bOPPSdxfASvg\.Run\(", "OPPSdxfASvgRun(");
        p = Regex.Replace(p, @"\bOPPSpreCreateMultiples\.Run\(", "OPPSpreRun(");
        p = Regex.Replace(p, @"\b(SubmitForm|ResetForm)\(", "Reset(");
        p = Regex.Replace(p, @"\bRefresh\(\s*\w+\s*\)", "true");
        // ParseJSON (el motor abierto no la trae): mismo tipo, objeto sin tipo.
        p = Regex.Replace(p, @"\bParseJSON\(", "ParseJSONx(");
        p = Regex.Replace(p, @"\bUser\(\)\.Email\b", "\"u\"");
        p = Regex.Replace(p, @"\bRefresh\(\s*OPPSrepositorio\s*\)", "true");
        p = Regex.Replace(p, @"\bSet\(\s*varNombreEnviada\s*,\s*\w+\s*\)", "true");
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
var skipRx = new Regex(@"\b(Gallery5|Gallery2)\b");

int nErr = 0, nChecked = 0;
RecordType? ItemOf(string? gal) => gal != null && galleryItem.TryGetValue(gal, out var r) ? r : null;
foreach (var c in data.Controls.Where(c => !(c.Type ?? "").StartsWith("Gallery"))) baseSyms.AddVariable(c.Name, CtrlType(c), new SymbolProperties(), null);
// primero las galerías en orden de árbol para conocer el tipo de ThisItem
foreach (var c in data.Controls.Where(c => (c.Type ?? "").StartsWith("Gallery")))
{
    var fi = data.Formulas.FirstOrDefault(f => f.Control == c.Name && f.Prop == "Items");
    var fs = fi?.FText; if (fs == null) continue;
    var rule = R(("SelfX", Common()), ("ParentX", Common()));
    var outer = ItemOf(c.Gallery);
    if (outer != null) rule = rule.Add("ThisItem", outer);
    var res = engine.Check(Prep(fs), parser, ReadOnlySymbolTable.Compose(ReadOnlySymbolTable.NewFromRecord(rule, "rule", false, false), baseSyms));
    if (res.ReturnType is TableType tt) galleryItem[c.Name] = tt.ToRecord();
    else Console.WriteLine($"!! {c.Name}.Items no es tabla: {string.Join(" | ", res.Errors.Select(e => e.Message))}");
}
foreach (var c in data.Controls.Where(c => (c.Type ?? "").StartsWith("Gallery"))) baseSyms.AddVariable(c.Name, CtrlType(c), new SymbolProperties(), null);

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
    RecordType? item = (c.Type ?? "").StartsWith("Gallery") && (f.Prop.StartsWith("On") || f.Prop == "TemplateFill") ? ItemOf(c.Name) : ItemOf(c.Gallery);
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
// ParseJSON(texto): objeto sin tipo, como en Power Apps.
public class ParseJsonFn : ReflectionFunction
{
    public ParseJsonFn() : base("ParseJSONx", FormulaType.UntypedObject, FormulaType.String) { }
    public UntypedObjectValue Execute(StringValue s) => throw new NotSupportedException();
}
// OPPSgetImg.Run(ruta): registro con imgsvg (texto: el marcado del .svg o el base64 de la imagen).
public class OPPSgetImgRunFn : ReflectionFunction
{
    static readonly RecordType Resp = RecordType.Empty().Add("imgsvg", FormulaType.String);
    public OPPSgetImgRunFn() : base("OPPSgetImgRun", Resp, FormulaType.String) { }
    public RecordValue Execute(StringValue ruta) => FormulaValue.NewRecordFromFields(Resp, new NamedValue("imgsvg", FormulaValue.New("")));
}
// OPPSpdf.Run: nombre, img, nombre2, img2, ruta, idproyec, attachid, useremail, Comentario, unidad, PDForIMG (texto).
public class OPPSpdfRunFn : ReflectionFunction
{
    public OPPSpdfRunFn() : base("OPPSpdfRun", FormulaType.Boolean, FormulaType.String, FormulaType.String, FormulaType.String,
        FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String, FormulaType.String,
        FormulaType.String, FormulaType.String) { }
    public BooleanValue Execute(StringValue a, StringValue b, StringValue c, StringValue d, StringValue e, StringValue f,
        StringValue g, StringValue h, StringValue i, StringValue j, StringValue k) => FormulaValue.New(true);
}

// PP-5: OPPSinformeAdjunto.Run(Tipo, Destino, Proyecto, {name, contentBytes}): registro con resultado.
public class OPPSinformeRunFn : ReflectionFunction
{
    static readonly RecordType Resp = RecordType.Empty().Add("resultado", FormulaType.String);
    static readonly RecordType Arch = RecordType.Empty().Add("name", FormulaType.String).Add("contentBytes", FormulaType.String);
    public OPPSinformeRunFn() : base("OPPSinformeRun", Resp, FormulaType.String, FormulaType.String, FormulaType.String, Arch) { }
    public RecordValue Execute(StringValue a, StringValue b, StringValue c, RecordValue d) => FormulaValue.NewRecordFromFields(Resp, new NamedValue("resultado", FormulaValue.New("")));
}

public static class TrazaTipo { public static RecordType T = RecordType.Empty(); }
// OPPSpreCreateMultiples.Run(IDproy, RutaFolder, {name, contentBytes}).
public class OPPSpreRunFn : ReflectionFunction
{
    static readonly RecordType Arch = RecordType.Empty().Add("name", FormulaType.String).Add("contentBytes", FormulaType.String);
    public OPPSpreRunFn() : base("OPPSpreRun", FormulaType.Boolean, FormulaType.String, FormulaType.String, Arch) { }
    public BooleanValue Execute(StringValue a, StringValue b, RecordValue c) => FormulaValue.New(true);
}

// PP-18: OPPSdxfASvg.Run({name, contentBytes}): registro con ok, svg, mensaje y omitidas (texto).
public class OPPSdxfASvgRunFn : ReflectionFunction
{
    static readonly RecordType Resp = RecordType.Empty().Add("ok", FormulaType.String).Add("svg", FormulaType.String).Add("mensaje", FormulaType.String).Add("omitidas", FormulaType.String);
    static readonly RecordType Arch = RecordType.Empty().Add("name", FormulaType.String).Add("contentBytes", FormulaType.String);
    public OPPSdxfASvgRunFn() : base("OPPSdxfASvgRun", Resp, Arch) { }
    public RecordValue Execute(RecordValue a) => FormulaValue.NewRecordFromFields(Resp, new NamedValue("ok", FormulaValue.New("si")), new NamedValue("svg", FormulaValue.New("")),
        new NamedValue("mensaje", FormulaValue.New("")), new NamedValue("omitidas", FormulaValue.New("")));
}
