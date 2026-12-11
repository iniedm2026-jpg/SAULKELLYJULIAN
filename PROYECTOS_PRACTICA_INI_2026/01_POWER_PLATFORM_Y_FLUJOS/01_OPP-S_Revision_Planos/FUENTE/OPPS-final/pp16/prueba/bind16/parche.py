p = "Program.cs"
s = open(p, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep(" varIDproySeleccionado gblFormasPrevias", " gblFormasPrevias")
rep('config.AddFunction(new ParseJsonFn());', r'''config.AddFunction(new ParseJsonFn());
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
baseSyms.AddVariable("colAdjOPPS", R(("Original", S), ("Contenido", S), ("Ext", S), ("Nuevo", S)).ToTable(), setProps, null);''')
rep('baseSyms.AddVariable("OPPSrepositorio", tRepo.ToTable(), new SymbolProperties(), null);',
    'baseSyms.AddVariable("OPPSrepositorio", tRepo.ToTable(), new SymbolProperties(), null);\nbaseSyms.AddVariable("colAdjOPPSExist", tRepo.ToTable(), setProps, null);')
rep('    else if (t.StartsWith("Gallery"))', '    else if (t.StartsWith("Form")) r = r.Add("LastSubmit", TrazaTipo.T).Add("Error", S);\n    else if (t.StartsWith("Gallery"))')
rep(r'        p = Regex.Replace(p, @"\bOPPSinformeAdjunto\.Run\(", "OPPSinformeRun(");',
    r'''        p = Regex.Replace(p, @"\bOPPSinformeAdjunto\.Run\(", "OPPSinformeRun(");
        p = Regex.Replace(p, @"\bOPPSpreCreateMultiples\.Run\(", "OPPSpreRun(");
        p = Regex.Replace(p, @"\b(SubmitForm|ResetForm)\(", "Reset(");
        p = Regex.Replace(p, @"\bRefresh\(\s*\w+\s*\)", "true");''')
rep(r'var skipRx = new Regex(@"\b(OPPSproyectos|Gallery5|Gallery2)\b");', r'var skipRx = new Regex(@"\b(Gallery5|Gallery2)\b");')
s += '''
public static class TrazaTipo { public static RecordType T = RecordType.Empty(); }
// OPPSpreCreateMultiples.Run(IDproy, RutaFolder, {name, contentBytes}).
public class OPPSpreRunFn : ReflectionFunction
{
    static readonly RecordType Arch = RecordType.Empty().Add("name", FormulaType.String).Add("contentBytes", FormulaType.String);
    public OPPSpreRunFn() : base("OPPSpreRun", FormulaType.Boolean, FormulaType.String, FormulaType.String, Arch) { }
    public BooleanValue Execute(StringValue a, StringValue b, RecordValue c) => FormulaValue.New(true);
}
'''
open(p, "w", encoding="utf-8").write(s)
print("ok")
