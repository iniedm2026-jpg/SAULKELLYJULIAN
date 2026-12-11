// Compila el juego para Windows desde la línea de comandos.
//   Unity.exe -batchmode -projectPath <proyecto> -buildTarget Win64 -executeMethod CompilarParaPC.Compilar
//             -modo escritorio|vr -salida "<carpeta>\<Nombre>.exe" -logFile <log>
// escritorio: sin XR + símbolo MODO_ESCRITORIO (mouse y teclado).  vr: OpenXR (Quest Link).
using System;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.XR.Management;
using UnityEngine;

public static class CompilarParaPC
{
    public static void Compilar()
    {
        string modo = Argumento("-modo") ?? "escritorio";
        string salida = Argumento("-salida");
        bool escritorio = modo == "escritorio";

        var xr = XRGeneralSettingsPerBuildTarget.XRGeneralSettingsForBuildTarget(BuildTargetGroup.Standalone);
        bool initAntes = xr != null && xr.InitManagerOnStart;
        if (xr != null) { xr.InitManagerOnStart = !escritorio; EditorUtility.SetDirty(xr); AssetDatabase.SaveAssets(); }

        var opciones = new BuildPlayerOptions
        {
            scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(),
            locationPathName = salida,
            target = BuildTarget.StandaloneWindows64,
            targetGroup = BuildTargetGroup.Standalone,
            extraScriptingDefines = escritorio ? new[] { "MODO_ESCRITORIO" } : Array.Empty<string>(),
            options = BuildOptions.None,
        };
        BuildReport rep = BuildPipeline.BuildPlayer(opciones);

        if (xr != null) { xr.InitManagerOnStart = initAntes; EditorUtility.SetDirty(xr); AssetDatabase.SaveAssets(); }
        Debug.Log($"[CompilarParaPC] modo={modo} resultado={rep.summary.result} errores={rep.summary.totalErrors} " +
                  $"tamaño={rep.summary.totalSize / 1048576} MB tiempo={rep.summary.totalTime}");
        EditorApplication.Exit(rep.summary.result == BuildResult.Succeeded ? 0 : 1);
    }

    static string Argumento(string nombre)
    {
        var a = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(a, nombre);
        return i >= 0 && i + 1 < a.Length ? a[i + 1] : null;
    }
}
