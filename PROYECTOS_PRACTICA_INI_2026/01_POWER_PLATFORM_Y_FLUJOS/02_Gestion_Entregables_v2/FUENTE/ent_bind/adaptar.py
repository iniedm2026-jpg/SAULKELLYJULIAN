"""Crea ent_bind/Program.cs a partir del comprobador de OPP-S, con el modelo de datos de Entregables v2."""
src = open('D:/ClaudeTemp/OPPS-final/pfx_bind/Program.cs', encoding='utf-8').read()

# 1) Símbolos: se reemplaza el bloque del editor de OPP-S por el modelo de Entregables.
a = src.index('var tForma = R(')
b = src.index('var parser = new ParserOptions')
modelo = r'''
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
'''
src = src[:a] + modelo + "\n" + src[b:]

# 2) Prep: lo que el motor abierto no trae.
a = src.index('        p = Regex.Replace(p, @"JSON\\(\\s*penTrazos_')
b = src.index('        parts[i] = p;')
prep = r'''        p = Regex.Replace(p, @"\bRemoveIf\(\s*colComNuevosEnt\s*,", "Filter(colComNuevosEnt,");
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
'''
src = src[:a] + prep + src[b:]
# JSON(colección, JSONFormat.Compact) -> texto (lo hace SinLlamadas al final de Prep).
src = src.replace('var skipRx = new Regex(@"\\b(OPPSproyectos|Gallery5|Gallery2)\\b");', 'var skipRx = new Regex(@"\\b(DataSourceInfo)\\b");')

# 3) Funciones simuladas (se quitan las de OPP-S).
a = src.index('// ParseJSON(texto): objeto sin tipo')
src = src[:a] + r'''public class SearchUserFn : ReflectionFunction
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
'''
open('D:/ClaudeTemp/Entregables/ent_bind/Program.cs', 'w', encoding='utf-8').write(src)
print("ok", len(src))
