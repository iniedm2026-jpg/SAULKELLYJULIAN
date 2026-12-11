// Deserializa .pa.yaml con el serializador PaYaml oficial (Microsoft.PowerPlatform.PowerApps.Persistence de pac),
// para reproducir los errores que da Power Apps Studio al pegar. Se ejecuta desde una copia de la carpeta tools de pac.
using System;
using System.IO;
using System.Linq;
using System.Reflection;
class P {
  static void Main(string[] args) {
    var asm = Assembly.LoadFrom(Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "Microsoft.PowerPlatform.PowerApps.Persistence.dll"));
    Type[] ts; try { ts = asm.GetTypes(); } catch (ReflectionTypeLoadException ex) { ts = ex.Types.Where(t => t != null).ToArray(); }
    var ser = ts.First(t => t.Name == "PaYamlSerializer");
    var optT = ts.First(t => t.Name == "PaYamlSerializerOptions");
    var modelo = ts.First(t => t.FullName == "Microsoft.PowerPlatform.PowerApps.Persistence.PaYaml.Models.SchemaV3.PaModule");
    var de = ser.GetMethods().First(m => m.Name == "Deserialize" && m.GetParameters()[0].ParameterType == typeof(string)).MakeGenericMethod(modelo);
    var opt = Activator.CreateInstance(optT);
    Console.WriteLine("MaximumRecursion por omision: " + optT.GetProperty("MaximumRecursion").GetValue(opt));
    foreach (var ruta in args) {
      try { de.Invoke(null, new[] { File.ReadAllText(ruta), opt }); Console.WriteLine("OK    " + ruta); }
      catch (TargetInvocationException tie) {
        Console.WriteLine("FALLA " + ruta);
        for (var e = tie.InnerException; e != null; e = e.InnerException) Console.WriteLine("   " + e.GetType().Name + ": " + e.Message);
      }
    }
  }
}
