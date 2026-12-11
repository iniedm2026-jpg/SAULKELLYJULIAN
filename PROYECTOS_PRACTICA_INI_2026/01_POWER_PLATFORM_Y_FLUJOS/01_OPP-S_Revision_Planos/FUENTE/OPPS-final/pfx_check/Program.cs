// Verificador de SINTAXIS Power Fx (no de nombres ni tipos) para las fórmulas de una pantalla .pa.yaml.
// Entrada: archivo JSON [{ "id": "control.propiedad", "f": "formula sin el = inicial" }, ...]
// Salida: una línea por error; código de salida 1 si hay errores.
using System.Globalization;
using System.Text.Json;
using Microsoft.PowerFx;

Console.OutputEncoding = System.Text.Encoding.UTF8;
var items = JsonSerializer.Deserialize<List<Item>>(File.ReadAllText(args[0]))!;
var opciones = new ParserOptions
{
    // Fórmulas de comportamiento: permiten el encadenamiento con ';'.
    AllowsSideEffects = true,
    Culture = CultureInfo.GetCultureInfo("en-US"),
    MaxExpressionLength = 1_000_000,
};
int errores = 0;
foreach (var it in items)
{
    var r = Engine.Parse(it.f, null, opciones);
    foreach (var e in r.Errors)
    {
        errores++;
        var ini = e.Span?.Min ?? 0;
        var linea = it.f.Substring(0, Math.Min(ini, it.f.Length)).Count(c => c == '\n') + 1;
        var desde = Math.Max(0, ini - 40);
        var trozo = it.f.Substring(desde, Math.Min(80, it.f.Length - desde)).Replace("\n", " | ");
        Console.WriteLine($"{it.id} (línea {linea} de la fórmula): {e.Message} | ...{trozo}...");
    }
}
Console.WriteLine($"{items.Count} fórmulas analizadas, {errores} errores de sintaxis");
return errores == 0 ? 0 : 1;

record Item(string id, string f);
