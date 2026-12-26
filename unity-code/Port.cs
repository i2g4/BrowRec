using System; using System.Linq; using UnityEngine; using UnityEditor; using UnityEditor.SceneManagement;
public static class Port {
  static readonly string[] Scenes = { "Assets/Core/Scenes/main_root.unity", "Assets/Core/Scenes/splash_screen.unity", "Assets/Core/Scenes/empty.unity", "Assets/Activities/ProfileSelection/Scene/ProfileSelection.unity", "Assets/Activities/Dormroom/Scenes/dormroom2.unity", "Assets/Activities/LockerRoom/Scenes/reccenter.unity", "Assets/Activities/Quest/Campaigns/Goblin_1/Scenes/Quest_additive.unity", "Assets/Activities/Quest/Campaigns/Goblin_1/Scenes/RoomScenes/Quest_Foyer.unity", "Assets/Activities/Quest/Campaigns/Goblin_1/Scenes/RoomScenes/Quest_Armory.unity", "Assets/Activities/Quest/Campaigns/Goblin_1/Scenes/RoomScenes/Quest_Hallway1.unity", "Assets/Activities/Quest/Campaigns/Goblin_1/Scenes/RoomScenes/Quest_Hallway2.unity", "Assets/Activities/Quest/Campaigns/Goblin_1/Scenes/RoomScenes/Quest_Hallway3.unity", "Assets/Activities/Quest/Campaigns/Goblin_1/Scenes/RoomScenes/Quest_DeadIsland.unity", "Assets/Activities/Quest/Campaigns/Goblin_1/Scenes/RoomScenes/Quest_Hallway4.unity", "Assets/Activities/Quest/Campaigns/Goblin_1/Scenes/RoomScenes/Quest_Library.unity", "Assets/Activities/Quest/Campaigns/Goblin_1/Scenes/RoomScenes/Quest_Hallway5.unity", "Assets/Activities/Quest/Campaigns/Goblin_1/Scenes/RoomScenes/Quest_Battlefield.unity", "Assets/Activities/Quest/Campaigns/Goblin_1/Scenes/RoomScenes/Quest_Cafeteria.unity", "Assets/Activities/DiscGolf/Maps/Discgolf/discgolf.unity" };
  public static void Import() { // report shader problems and scripts that did not link up
    int bad = 0, all = 0; foreach (var g in AssetDatabase.FindAssets("t:Shader")) { var p = AssetDatabase.GUIDToAssetPath(g); if (!p.StartsWith("Assets/")) continue; var s = AssetDatabase.LoadAssetAtPath<Shader>(p); all++; if (s == null || !s.isSupported) { bad++; Debug.Log("PORT bad shader " + p); } }
    Debug.Log("PORT shaders " + all + " bad " + bad);
    foreach (var s in Scenes) { var sc = EditorSceneManager.OpenScene(s); int obj = 0, miss = 0, comp = 0; foreach (var r in sc.GetRootGameObjects()) foreach (var t in r.GetComponentsInChildren<Transform>(true)) { obj++; foreach (var c in t.GetComponents<Component>()) { comp++; if (c == null) { miss++; if (miss < 6) Debug.Log("PORT missing script on " + t.name); } } } Debug.Log("PORT scene " + sc.name + " objects " + obj + " components " + comp + " missing scripts " + miss); }
  }
  static void Order() { // the original start-up order: network views before players, and so on
    var want = System.IO.File.ReadAllLines("C:/RebornRec/port2018/tools/order.txt").Select(l => l.Split('|')).ToDictionary(a => a[1], a => int.Parse(a[2])); int set = 0;
    foreach (var s in MonoImporter.GetAllRuntimeMonoScripts()) { var c = s.GetClass(); int v; if (c == null || !want.TryGetValue(c.FullName, out v)) continue; if (MonoImporter.GetExecutionOrder(s) != v) MonoImporter.SetExecutionOrder(s, v); set++; }
    Debug.Log("PORT start-up order set for " + set + " of " + want.Count); }
  public static void Build() {
    Order();
    PlayerSettings.companyName = "Port"; PlayerSettings.productName = "Rec Room 2018 Web"; PlayerSettings.WebGL.template = "APPLICATION:Default"; PlayerSettings.stripEngineCode = false; PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.WebGL, false); PlayerSettings.SetGraphicsAPIs(BuildTarget.WebGL, new[] { UnityEngine.Rendering.GraphicsDeviceType.OpenGLES3 }); PlayerSettings.WebGL.linkerTarget = WebGLLinkerTarget.Wasm; PlayerSettings.WebGL.memorySize = 1024; PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Disabled;
    PlayerSettings.WebGL.exceptionSupport = WebGLExceptionSupport.ExplicitlyThrownExceptionsOnly; PlayerSettings.WebGL.dataCaching = false; PlayerSettings.SetAdditionalIl2CppArgs("--emit-null-checks");
    var r = BuildPipeline.BuildPlayer(Scenes, "out", BuildTarget.WebGL, BuildOptions.None);
    Debug.Log("PORT build " + r.summary.result + " errors " + r.summary.totalErrors + " size " + r.summary.totalSize + " time " + r.summary.totalTime);
    if (!System.IO.File.Exists("out/Build/out.json")) EditorApplication.Exit(3);
  }
}
