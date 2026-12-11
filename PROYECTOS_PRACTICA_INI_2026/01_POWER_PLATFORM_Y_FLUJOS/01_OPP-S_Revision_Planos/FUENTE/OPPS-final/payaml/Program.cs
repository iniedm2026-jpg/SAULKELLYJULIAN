// Deserializa .pa.yaml con el serializador PaYaml oficial (Microsoft.PowerPlatform.PowerApps.Persistence, el de pac),
// para reproducir los errores que da Power Apps Studio al pegar.
using System.Reflection;
var dir = args[0];
var ctx = new Ctx(dir);
var asm = ctx.LoadFromAssemblyPath(Path.Combine(dir, "Microsoft.PowerPlatform.PowerApps.Persistence.dll"));
Type[] ts; try { ts = asm.GetTypes(); } catch (ReflectionTypeLoadException ex) { ts = ex.Types.Where(t => t != null).ToArray()!; }
if (args.Length == 1) { foreach (var t in ts.Where(t => t.FullName!.Contains("PaYaml.Models") && (t.Name.Contains("Module") || t.Name.Contains("Screen") || t.Name.Contains("Root")))) Console.WriteLine(t.FullName); return; }
var ser = ts.First(t => t.Name == "PaYamlSerializer");
var optT = ts.First(t => t.Name == "PaYamlSerializerOptions");
var modelo = ts.First(t => t.FullName == args[1]);
var de = ser.GetMethods().First(m => m.Name == "Deserialize" && m.GetParameters()[0].ParameterType == typeof(string)).MakeGenericMethod(modelo);
var opt = Activator.CreateInstance(optT);
Console.WriteLine("MaximumRecursion por omisión: " + optT.GetProperty("MaximumRecursion")!.GetValue(opt));
foreach (var ruta in args.Skip(2))
{
    try { de.Invoke(null, new[] { File.ReadAllText(ruta), opt }); Console.WriteLine($"OK    {ruta}"); }
    catch (TargetInvocationException tie)
    {
        var ex = tie.InnerException!;
        Console.WriteLine($"FALLA {ruta}");
        for (var e = ex; e != null; e = e.InnerException) Console.WriteLine($"   {e.GetType().Name}: {e.Message}");
    }
}

// Contexto aislado: usa las DLL de pac (incluida su System.Collections.Immutable, más nueva que la del runtime).
class Ctx : System.Runtime.Loader.AssemblyLoadContext
{
    readonly string d;
    public Ctx(string d) : base("pac", false) { this.d = d; }
    protected override Assembly? Load(AssemblyName n)
    {
        var p = Path.Combine(d, n.Name + ".dll");
        if (!File.Exists(p)) return null;
        if (n.Name!.StartsWith("System.") && n.Name != "System.Collections.Immutable" && !n.Name.StartsWith("System.IO.Abstractions")) return null;
        return LoadFromAssemblyPath(p);
    }
}
