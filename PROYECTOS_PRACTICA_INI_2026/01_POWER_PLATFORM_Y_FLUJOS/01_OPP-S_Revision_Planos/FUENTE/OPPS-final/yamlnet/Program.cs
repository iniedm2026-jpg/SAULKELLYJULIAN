// Lee cada .pa.yaml con YamlDotNet (el lector que usa Power Apps): primero como flujo de YAML y después
// deserializado a objetos, para ver si alguno falla donde PyYAML no.
using YamlDotNet.RepresentationModel;
using YamlDotNet.Serialization;

foreach (var ruta in args)
{
    var texto = File.ReadAllText(ruta);
    try
    {
        var ys = new YamlStream();
        ys.Load(new StringReader(texto));
        var d = new DeserializerBuilder().Build();
        var o = d.Deserialize<object>(texto);
        Console.WriteLine($"OK   {Path.GetFileName(ruta)}");
    }
    catch (Exception ex)
    {
        Console.WriteLine($"FALLA {Path.GetFileName(ruta)}: {ex.GetType().Name}: {ex.Message}");
        if (ex.InnerException != null) Console.WriteLine("   " + ex.InnerException.Message);
    }
}
