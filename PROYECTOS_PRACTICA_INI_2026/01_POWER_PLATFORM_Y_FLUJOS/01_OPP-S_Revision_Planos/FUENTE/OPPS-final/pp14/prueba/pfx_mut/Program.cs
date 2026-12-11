// Prueba rápida: evalúa con el intérprete abierto de Power Fx (modo clásico de la app) cada línea del archivo dado.
using System.Globalization;
using Microsoft.PowerFx;
using Microsoft.PowerFx.Types;

Console.OutputEncoding = System.Text.Encoding.UTF8;
var featNone = (Features)typeof(Features).GetField("None", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static)!.GetValue(null)!;
var ctor = typeof(Features).GetConstructor(System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance, null, new[] { typeof(Features) }, null)!;
var feature = args.Length > 1 && args[1] == "v1" ? Features.PowerFxV1 : (Features)ctor.Invoke(new object[] { featNone });
typeof(Features).GetProperty("ConsistentOneColumnTableResult", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.Instance)!.SetValue(feature, true);
var config = new PowerFxConfig(feature);
config.EnableSetFunction();
config.SymbolTable.EnableMutationFunctions();
config.EnableRegExFunctions();
var engine = new RecalcEngine(config);
var parser = new ParserOptions { AllowsSideEffects = true, Culture = CultureInfo.GetCultureInfo("en-US"), NumberIsFloat = true };
foreach (var e in File.ReadAllLines(args[0]).Where(l => l.Trim() != "")) {
    // "@nombre=expr": declara la variable (colección) con el valor de expr.
    if (e.StartsWith("@")) { var k = e.IndexOf('='); engine.UpdateVariable(e.Substring(1, k - 1), engine.Eval(e.Substring(k + 1), null, parser)); continue; }
    try { var r = engine.Eval(e, null, parser); Console.WriteLine($"OK  {e.Substring(0, Math.Min(70, e.Length))} => {Show(r)}"); }
    catch (Exception ex) { Console.WriteLine($"ERR {e.Substring(0, Math.Min(70, e.Length))} => {ex.Message.Split('\n')[0]}"); }
}
static string Show(FormulaValue v) => v switch {
    StringValue s => "\"" + s.Value + "\"", NumberValue n => n.Value.ToString(CultureInfo.InvariantCulture), BooleanValue b => b.Value.ToString(),
    ErrorValue er => "ERROR " + string.Join("; ", er.Errors.Select(x => x.Message)), BlankValue => "Blank", _ => v.GetType().Name };
