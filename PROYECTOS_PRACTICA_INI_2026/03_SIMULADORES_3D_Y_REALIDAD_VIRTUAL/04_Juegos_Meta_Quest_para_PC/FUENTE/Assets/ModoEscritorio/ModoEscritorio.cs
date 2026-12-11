// Modo escritorio: permite jugar en la PC con mouse y teclado (sin visor) una app de Meta Quest
// hecha con XR Interaction Toolkit. Un "rayo de mando" invisible sigue al puntero del mouse, así que
// botones, flechas y zonas de teletransporte responden igual que con los mandos del Quest.
// Solo se compila en la versión de escritorio (símbolo MODO_ESCRITORIO, lo agrega CompilarParaPC).
#if MODO_ESCRITORIO
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using Unity.XR.CoreUtils;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using UnityEngine.XR.Interaction.Toolkit.Inputs;
using UnityEngine.XR.Interaction.Toolkit.Inputs.Readers;
using UnityEngine.XR.Interaction.Toolkit.Interactables;
using UnityEngine.XR.Interaction.Toolkit.Interactors;
using UnityEngine.XR.Interaction.Toolkit.Interactors.Visuals;
using UnityEngine.XR.Interaction.Toolkit.Locomotion.Movement;
using UnityEngine.XR.Interaction.Toolkit.Locomotion.Teleportation;
using UnityEngine.XR.Interaction.Toolkit.UI;

[DefaultExecutionOrder(-30000)]
public class ModoEscritorio : MonoBehaviour
{
    const float AlturaOjos = 1.6f;
    const float GradosPorPixel = 0.2f;
    const float GradosPorSegundo = 90f;
    const float UmbralArrastre = 6f;
    const float FovMin = 25f, FovMax = 80f;
    const float SegundosAyuda = 20f;

    XROrigin origen;
    Camera cam;
    XRRayInteractor rayo;
    readonly List<ContinuousMoveProvider> movimientos = new List<ContinuousMoveProvider>();
    float yaw, pitch, fovInicial = 60f;
    bool izqAbajo, arrastrando;
    Vector2 posPresion;
    int frameClic = -1;               // frames transcurridos desde que empezó un clic (-1 = sin clic)
    bool ayudaFija;
    float ayudaHasta;
    Vector2? punteroVirtual;          // usados por la prueba automática
    Vector2 movimientoVirtual;
    GUIStyle estiloTexto, estiloCaja;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Crear()
    {
        if (UnityEngine.XR.XRSettings.isDeviceActive) return;   // con visor activo no hace nada
        var go = new GameObject("[Modo escritorio]");
        DontDestroyOnLoad(go);
        go.AddComponent<ModoEscritorio>();
    }

    void Awake()
    {
        SceneManager.sceneLoaded += AlCargarEscena;
        ayudaHasta = Time.unscaledTime + SegundosAyuda;
        StartCoroutine(Configurar());
        string dir = Argumento("-autoprueba");
        if (dir != null) StartCoroutine(AutoPrueba(dir, Argumento("-pasos") ?? ""));
    }

    void OnDestroy() => SceneManager.sceneLoaded -= AlCargarEscena;

    void AlCargarEscena(Scene s, LoadSceneMode modo)
    {
        if (modo == LoadSceneMode.Single) { rayo = null; cam = null; StartCoroutine(Configurar()); }
    }

    IEnumerator Configurar()
    {
        yield return null;   // dejar que los objetos de la escena ejecuten Awake/Start
        origen = FindFirstObjectByType<XROrigin>();
        cam = origen != null && origen.Camera != null ? origen.Camera : Camera.main;
        if (cam == null) { Log("Escena sin cámara: " + SceneManager.GetActiveScene().name); yield break; }

        // 1) La cámara ya no la mueve el visor: la mueve el mouse.
        foreach (var tpd in cam.GetComponents<UnityEngine.InputSystem.XR.TrackedPoseDriver>()) tpd.enabled = false;
        yaw = 0f; pitch = 0f;
        fovInicial = cam.fieldOfView;

        // 2) Sin visor no hay mandos ni manos: se apagan sus interactores y modelos.
        foreach (var mm in FindObjectsByType<XRInputModalityManager>(FindObjectsInactive.Include, FindObjectsSortMode.None))
        {
            mm.enabled = false;
            foreach (var g in new[] { mm.leftController, mm.rightController, mm.leftHand, mm.rightHand })
                if (g != null && g.GetComponentInChildren<Canvas>(true) == null) g.SetActive(false);
        }
        if (origen != null)
        {
            foreach (var it in origen.GetComponentsInChildren<XRBaseInteractor>(true)) it.enabled = false;
            foreach (var lv in origen.GetComponentsInChildren<XRInteractorLineVisual>(true))
            {
                lv.enabled = false;
                var lr = lv.GetComponent<LineRenderer>(); if (lr != null) lr.enabled = false;
            }
        }

        // 3) La UI recibe los clics solo a través del rayo (evita clics dobles con el mouse).
        foreach (var m in FindObjectsByType<XRUIInputModule>(FindObjectsSortMode.None)) m.enableMouseInput = false;

        // 4) Rayo invisible que sigue al puntero del mouse.
        var go = new GameObject("[Rayo del mouse]");
        go.SetActive(false);
        rayo = go.AddComponent<XRRayInteractor>();
        rayo.lineType = XRRayInteractor.LineType.StraightLine;
        rayo.maxRaycastDistance = 500f;
        rayo.enableUIInteraction = true;
        rayo.useForceGrab = false;
        rayo.hoverToSelect = false;
        rayo.selectInput.inputSourceMode = XRInputButtonReader.InputSourceMode.ManualValue;
        rayo.activateInput.inputSourceMode = XRInputButtonReader.InputSourceMode.ManualValue;
        rayo.uiPressInput.inputSourceMode = XRInputButtonReader.InputSourceMode.ManualValue;
        rayo.uiScrollInput.inputSourceMode = XRInputValueReader.InputSourceMode.ManualValue;
        ColocarRayo(Puntero());
        go.SetActive(true);

        // 5) Caminar con el teclado donde el juego tenga locomoción continua.
        movimientos.Clear();
        movimientos.AddRange(FindObjectsByType<ContinuousMoveProvider>(FindObjectsInactive.Include, FindObjectsSortMode.None));
        foreach (var mp in movimientos)
        {
            mp.leftHandMoveInput.inputSourceMode = XRInputValueReader.InputSourceMode.ManualValue;
            mp.rightHandMoveInput.inputSourceMode = XRInputValueReader.InputSourceMode.Unused;
            mp.forwardSource = cam.transform;
        }

        Log($"Escena '{SceneManager.GetActiveScene().name}': cámara={cam.name}, origen={(origen ? origen.name : "ninguno")}, " +
            $"proveedoresMovimiento={movimientos.Count}, interactuables={FindObjectsByType<XRBaseInteractable>(FindObjectsSortMode.None).Length}, " +
            $"botones={FindObjectsByType<Button>(FindObjectsSortMode.None).Length}");
    }

    // Imágenes de UI invisibles (fundidos, etc.) que no son botones: en el visor los rayos salen de las
    // manos y no las cruzan, pero el rayo del mouse sale de los ojos y quedaría bloqueado por ellas.
    float proximaLimpieza;
    readonly HashSet<int> yaAvisados = new HashSet<int>();
    void LimpiarBloqueadoresInvisibles()
    {
        foreach (var g in FindObjectsByType<Graphic>(FindObjectsSortMode.None))
        {
            if (!g.raycastTarget || !g.isActiveAndEnabled || g.color.a > 0.02f) continue;
            if (g.GetComponentInParent<Selectable>(true) != null || g.GetComponentInParent<ScrollRect>(true) != null) continue;
            g.raycastTarget = false;
            if (yaAvisados.Add(g.GetInstanceID())) Log("  UI invisible deja de bloquear el rayo: " + g.name);
        }
    }

    void Update()
    {
        if (cam == null || rayo == null) return;
        if (Time.unscaledTime >= proximaLimpieza) { proximaLimpieza = Time.unscaledTime + 0.5f; LimpiarBloqueadoresInvisibles(); }
        var mouse = Mouse.current;
        var kb = Keyboard.current;
        Vector2 puntero = Puntero();
        Vector2 mov = Vector2.zero;

        if (punteroVirtual == null && mouse != null)
        {
            Vector2 delta = mouse.delta.ReadValue();
            if (mouse.leftButton.wasPressedThisFrame) { izqAbajo = true; arrastrando = false; posPresion = puntero; }
            if (izqAbajo && !arrastrando && (puntero - posPresion).magnitude > UmbralArrastre) arrastrando = true;
            if ((izqAbajo && arrastrando) || mouse.rightButton.isPressed)
            {
                // "agarrar" el panorama, como en los visores 360
                yaw -= delta.x * GradosPorPixel * (cam.fieldOfView / 60f);
                pitch += delta.y * GradosPorPixel * (cam.fieldOfView / 60f);
            }
            if (mouse.leftButton.wasReleasedThisFrame)
            {
                if (izqAbajo && !arrastrando) frameClic = 0;   // clic sin arrastre = usar lo que hay bajo el puntero
                izqAbajo = false; arrastrando = false;
            }

            float rueda = mouse.scroll.ReadValue().y;
            if (Mathf.Abs(rueda) > 10f) rueda /= 120f;           // Windows reporta 120 por muesca
            bool sobreUI = rayo.TryGetCurrentUIRaycastResult(out _);
            rayo.uiScrollInput.manualValue = sobreUI ? new Vector2(0f, rueda) : Vector2.zero;
            if (!sobreUI && rueda != 0f) cam.fieldOfView = Mathf.Clamp(cam.fieldOfView - rueda * 5f, FovMin, FovMax);
        }

        if (kb != null)
        {
            float giro = 0f;
            if (kb.qKey.isPressed || kb.leftArrowKey.isPressed) giro -= 1f;
            if (kb.eKey.isPressed || kb.rightArrowKey.isPressed) giro += 1f;
            yaw += giro * GradosPorSegundo * Time.unscaledDeltaTime;
            if (kb.wKey.isPressed || kb.upArrowKey.isPressed) mov.y += 1f;
            if (kb.sKey.isPressed || kb.downArrowKey.isPressed) mov.y -= 1f;
            if (kb.dKey.isPressed) mov.x += 1f;
            if (kb.aKey.isPressed) mov.x -= 1f;
            if (kb.f1Key.wasPressedThisFrame) { ayudaFija = !MostrandoAyuda(); ayudaHasta = 0f; }
            if (kb.rKey.wasPressedThisFrame) { pitch = 0f; cam.fieldOfView = fovInicial; }
        }
        if (movimientoVirtual != Vector2.zero) mov = movimientoVirtual;
        foreach (var mp in movimientos)
            if (mp != null) mp.leftHandMoveInput.manualValue = Vector2.ClampMagnitude(mov, 1f);

        // Cámara: orientación por mouse/teclado y altura de los ojos fija sobre el piso del jugador.
        pitch = Mathf.Clamp(pitch, -85f, 85f);
        yaw = Mathf.Repeat(yaw + 180f, 360f) - 180f;
        cam.transform.localRotation = Quaternion.Euler(pitch, yaw, 0f);
        if (origen != null && cam.transform.parent != null)
            cam.transform.localPosition = cam.transform.parent.InverseTransformPoint(origen.transform.position + origen.transform.up * AlturaOjos);

        ColocarRayo(puntero);

        // Clic: selección (flechas, piso, objetos) y pulsación de UI durante unos frames; activación en medio.
        bool seleccion = frameClic >= 0 && frameClic < 6;
        bool activacion = frameClic >= 2 && frameClic < 4;
        Fijar(rayo.selectInput, seleccion);
        Fijar(rayo.uiPressInput, seleccion);
        Fijar(rayo.activateInput, activacion);
        if (frameClic >= 0 && ++frameClic > 8) frameClic = -1;
    }

    // Aplica el estado del botón en este mismo frame (QueueManualState lo dejaría para el siguiente).
    static void Fijar(XRInputButtonReader r, bool presionado)
    {
        if (r.manualPerformed == presionado) return;
        r.manualPerformed = presionado;
        r.manualValue = presionado ? 1f : 0f;
        if (presionado) r.manualFramePerformed = Time.frameCount;
        else r.manualFrameCompleted = Time.frameCount;
    }

    Vector2 Puntero()
    {
        if (punteroVirtual.HasValue) return punteroVirtual.Value;
        var mouse = Mouse.current;
        return mouse != null ? mouse.position.ReadValue() : new Vector2(Screen.width * 0.5f, Screen.height * 0.5f);
    }

    void ColocarRayo(Vector2 puntero)
    {
        if (cam == null || rayo == null) return;
        Ray r = cam.ScreenPointToRay(puntero);
        rayo.transform.SetPositionAndRotation(r.origin, Quaternion.LookRotation(r.direction, cam.transform.up));
    }

    bool MostrandoAyuda() => ayudaFija || Time.unscaledTime < ayudaHasta;

    void OnGUI()
    {
        if (estiloTexto == null)
        {
            estiloTexto = new GUIStyle(GUI.skin.label) { fontSize = 18, richText = true, wordWrap = false };
            estiloTexto.normal.textColor = Color.white;
            var fondo = new Texture2D(1, 1); fondo.SetPixel(0, 0, new Color(0f, 0f, 0f, 0.62f)); fondo.Apply();
            estiloCaja = new GUIStyle(GUI.skin.box); estiloCaja.normal.background = fondo;
        }
        float s = Mathf.Max(0.75f, Screen.height / 1080f);
        GUI.matrix = Matrix4x4.Scale(new Vector3(s, s, 1f));
        if (!MostrandoAyuda())
        {
            GUI.Box(new Rect(12, 12, 210, 34), GUIContent.none, estiloCaja);
            GUI.Label(new Rect(22, 17, 200, 26), "F1: ver controles", estiloTexto);
            return;
        }
        const string texto =
            "<b>MODO PC (sin visor)</b>\n" +
            "- Arrastrar con el mouse: mirar alrededor\n" +
            "- Clic: usar botones, flechas y puntos del piso\n" +
            "- Rueda del mouse: acercar / alejar\n" +
            "- W A S D: caminar (donde el juego lo permite)\n" +
            "- Q / E: girar      R: centrar la vista\n" +
            "- F1: mostrar u ocultar esta ayuda\n" +
            "- Alt+Enter: ventana / pantalla completa      Alt+F4: salir";
        GUI.Box(new Rect(12, 12, 560, 214), GUIContent.none, estiloCaja);
        GUI.Label(new Rect(26, 20, 540, 200), texto, estiloTexto);
    }

    // ---------------- Prueba automática (solo con -autoprueba <carpeta> -pasos "a;b;c") ----------------

    IEnumerator AutoPrueba(string dir, string pasos)
    {
        Directory.CreateDirectory(dir);
        yield return new WaitForSeconds(5f);
        int n = 0;
        foreach (var paso in pasos.Split(';').Select(p => p.Trim()).Where(p => p.Length > 0))
        {
            int sep = paso.IndexOf(':');
            string cmd = sep < 0 ? paso : paso.Substring(0, sep);
            string arg = sep < 0 ? "" : paso.Substring(sep + 1);
            Log("PASO " + paso);
            if (cmd == "esperar") yield return new WaitForSecondsRealtime(Num(arg));
            else if (cmd == "captura")
            {
                ScreenCapture.CaptureScreenshot(Path.Combine(dir, $"{++n:00}_{arg}.png"));
                yield return null; yield return null;
            }
            else if (cmd == "boton") yield return ClicBoton(arg);
            else if (cmd == "desplegable") yield return ElegirEnDesplegable((int)Num(arg));
            else if (cmd == "saltar") Saltar(arg);
            else if (cmd == "flecha") yield return ClicInteractuable(false, (int)Num(arg));
            else if (cmd == "piso") yield return ClicInteractuable(true, 0);
            else if (cmd == "caminar")
            {
                Vector3 a = origen ? origen.transform.position : Vector3.zero;
                movimientoVirtual = Vector2.up; yield return new WaitForSecondsRealtime(Num(arg)); movimientoVirtual = Vector2.zero;
                Log($"  caminar: origen {a} -> {(origen ? origen.transform.position : Vector3.zero)}");
            }
            else if (cmd == "girar") { yaw += Num(arg); yield return null; }
            else if (cmd == "mirar") { pitch = Num(arg); yield return null; }
            else if (cmd == "salir") { Log("FIN DE LA PRUEBA"); Application.Quit(); }
        }
    }

    static float Num(string s) =>
        float.TryParse(s, NumberStyles.Float, CultureInfo.InvariantCulture, out var v) ? v : 0f;

    IEnumerator ClicBoton(string metodo)
    {
        Button boton = null;
        foreach (var b in FindObjectsByType<Button>(FindObjectsSortMode.None))
        {
            if (!b.isActiveAndEnabled || !b.interactable) continue;
            for (int i = 0; i < b.onClick.GetPersistentEventCount(); i++)
                if (b.onClick.GetPersistentMethodName(i) == metodo) { boton = b; break; }
            if (boton != null) break;
        }
        if (boton == null) { Log($"  NO ENCONTRADO: botón visible con {metodo}"); yield break; }
        var rt = (RectTransform)boton.transform;
        yield return Apuntar(() => rt.TransformPoint(rt.rect.center), boton.name);
    }

    // Abre el primer desplegable visible con un clic del rayo y elige la opción N (también con el rayo).
    IEnumerator ElegirEnDesplegable(int opcion)
    {
        var desp = FindObjectsByType<Selectable>(FindObjectsSortMode.None)
            .FirstOrDefault(s => s.isActiveAndEnabled && s.GetType().Name.Contains("Dropdown"));
        if (desp == null) { Log("  NO ENCONTRADO: desplegable"); yield break; }
        var rt = (RectTransform)desp.transform;
        yield return Apuntar(() => rt.TransformPoint(rt.rect.center), desp.name);
        yield return new WaitForSecondsRealtime(0.5f);
        var lista = desp.transform.Find("Dropdown List");
        var items = lista ? lista.GetComponentsInChildren<Toggle>().Where(t => t.isActiveAndEnabled).ToList() : new List<Toggle>();
        Log($"  desplegable abierto: {(lista ? "sí" : "no")}, opciones={items.Count}");
        if (opcion < 0 || opcion >= items.Count) yield break;
        var it = (RectTransform)items[opcion].transform;
        yield return Apuntar(() => it.TransformPoint(it.rect.center), items[opcion].name);
    }

    // Salto directo a un nodo del tour (solo para la prueba): busca el ChangeSkybox que lleva a ese grupo.
    void Saltar(string nodo)
    {
        foreach (var mb in FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Include, FindObjectsSortMode.None))
        {
            if (mb.GetType().Name != "ChangeSkybox") continue;
            var f = mb.GetType().GetField("grupoDestino");
            var destino = f != null ? f.GetValue(mb) as GameObject : null;
            if (destino == null || destino.name != nodo) continue;
            mb.GetType().GetMethod("CambiarImagen")?.Invoke(mb, null);
            Log($"  salto directo a {nodo}");
            return;
        }
        Log($"  NO ENCONTRADO: salto a {nodo}");
    }

    IEnumerator ClicInteractuable(bool piso, int indice)
    {
        var candidatos = FindObjectsByType<XRBaseInteractable>(FindObjectsSortMode.None)
            .Where(i => i.isActiveAndEnabled && (i is TeleportationArea) == piso && !(i is XRGrabInteractable))
            .Where(i => i.colliders.Any(c => c != null && c.enabled && c.gameObject.activeInHierarchy))
            .OrderBy(i => Vector3.Distance(cam.transform.position, i.colliders.First(c => c != null).bounds.center))
            .ToList();
        if (candidatos.Count == 0) { Log($"  NO ENCONTRADO: interactuable ({(piso ? "piso" : "flecha")})"); yield break; }
        var obj = candidatos[Mathf.Clamp(indice, 0, candidatos.Count - 1)];
        var col = obj.colliders.First(c => c != null && c.enabled);
        Func<Vector3> punto = () => col.bounds.center;
        if (piso)
        {
            Vector3 frente = cam.transform.position + Vector3.ProjectOnPlane(cam.transform.forward, Vector3.up).normalized * 3f;
            Vector3 p = col.ClosestPoint(frente);
            punto = () => p;
        }
        string antes = RenderSettings.skybox ? RenderSettings.skybox.name : "-";
        Vector3 pos = origen ? origen.transform.position : Vector3.zero;
        yield return Apuntar(punto, $"{obj.name} ({obj.GetType().Name})");
        yield return new WaitForSecondsRealtime(1.5f);
        Log($"  skybox: {antes} -> {(RenderSettings.skybox ? RenderSettings.skybox.name : "-")} | origen: {pos} -> {(origen ? origen.transform.position : Vector3.zero)}");
    }

    IEnumerator Apuntar(Func<Vector3> objetivo, string nombre)
    {
        Vector3 sp = cam.WorldToScreenPoint(objetivo());
        bool visible = sp.z > 0.05f && sp.x > 0 && sp.y > 0 && sp.x < Screen.width && sp.y < Screen.height;
        if (!visible)
        {
            // girar la cabeza hacia el objetivo
            Vector3 dir = objetivo() - cam.transform.position;
            if (cam.transform.parent != null) dir = cam.transform.parent.InverseTransformDirection(dir);
            var rot = Quaternion.LookRotation(dir).eulerAngles;
            yaw = rot.y; pitch = rot.x > 180f ? rot.x - 360f : rot.x;
            yield return null; yield return null;
        }
        for (int i = 0; i < 6; i++) { punteroVirtual = (Vector2)cam.WorldToScreenPoint(objetivo()); yield return null; }
        string apuntado = rayo.TryGetCurrentUIRaycastResult(out var ui) ? "UI:" + ui.gameObject.name
            : rayo.interactablesHovered.Count > 0 ? "3D:" + ((Component)rayo.interactablesHovered[0]).name : "nada";
        Log($"  clic en {nombre}: el rayo apunta a {apuntado}");
        frameClic = 0;
        for (int i = 0; i < 10; i++) { punteroVirtual = (Vector2)cam.WorldToScreenPoint(objetivo()); yield return null; }
        yield return new WaitForSecondsRealtime(1f);
        punteroVirtual = null;
    }

    static string Argumento(string nombre)
    {
        var a = Environment.GetCommandLineArgs();
        int i = Array.IndexOf(a, nombre);
        return i >= 0 && i + 1 < a.Length ? a[i + 1] : null;
    }

    static void Log(string m) => Debug.Log("[ModoEscritorio] " + m);
}
#endif
