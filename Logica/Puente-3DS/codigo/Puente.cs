using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading;
using System.Windows.Forms;
using System.Web.Script.Serialization;
using System.Collections.Generic;

internal static class Puente {
    internal static string Python;
    internal static string Root;
    // Busca Python sin depender de una ruta fija: variable PUENTE_PYTHON, la ruta histórica,
    // cualquier Python3xx instalado por el usuario o por el sistema, y por último el PATH.
    static string FindPython() {
        var candidates = new List<string>();
        string env = Environment.GetEnvironmentVariable("PUENTE_PYTHON");
        if (!string.IsNullOrEmpty(env)) candidates.Add(env);
        string local = Environment.GetEnvironmentVariable("LOCALAPPDATA") ?? "";
        candidates.Add(Path.Combine(local, "Programs", "Python", "Python312", "python.exe"));
        foreach (string dir in new [] { Path.Combine(local, "Programs", "Python"),
                                        Path.Combine(Environment.GetEnvironmentVariable("ProgramFiles") ?? "", "Python") }) {
            if (!Directory.Exists(dir)) continue;
            foreach (string sub in Directory.GetDirectories(dir, "Python3*").OrderByDescending(d => d))
                candidates.Add(Path.Combine(sub, "python.exe"));
        }
        foreach (string dir in (Environment.GetEnvironmentVariable("PATH") ?? "").Split(';')) {
            if (string.IsNullOrWhiteSpace(dir) || dir.IndexOf("WindowsApps", StringComparison.OrdinalIgnoreCase) >= 0) continue;
            try { candidates.Add(Path.Combine(dir.Trim(), "python.exe")); } catch (ArgumentException) { }
        }
        return candidates.FirstOrDefault(File.Exists);
    }
    // Quita registros de arranque antiguos: conserva los 30 más recientes.
    static void PruneLogs(string folder, string pattern, int keep) {
        try {
            foreach (FileInfo old in new DirectoryInfo(folder).GetFiles(pattern).OrderByDescending(f => f.LastWriteTimeUtc).Skip(keep))
                try { old.Delete(); } catch (IOException) { }
        } catch (IOException) { } catch (UnauthorizedAccessException) { }
    }
    [STAThread]
    static int Main(string[] args) {
        string baseDir = AppDomain.CurrentDomain.BaseDirectory;
        Root = new [] { Path.Combine(baseDir, "Logica", "Puente-3DS"), baseDir, Path.GetFullPath(Path.Combine(baseDir, "..")) }
            .FirstOrDefault(p => File.Exists(Path.Combine(p, "codigo", "puente.py")));
        if (Root == null) {
            MessageBox.Show("Faltan los archivos de Puente 3DS. Restaura Logica\\Puente-3DS.", "Puente 3DS", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
        Python = FindPython();
        if (Python == null) {
            MessageBox.Show("No se encontró Python 3. Instálalo o define la variable de entorno PUENTE_PYTHON con la ruta de python.exe.", "Puente 3DS", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
        if (args.Length == 1 && args[0] == "--aviso-bbs") {
            MessageBox.Show("BBS contiene tu icono y su banner animado. Todavía no tiene un juego asignado.", "BBS", MessageBoxButtons.OK, MessageBoxIcon.Information);
            return 0;
        }
        if (args.Length == 2 && args[0] == "--jugar") {
            if (!File.Exists(args[1]) || !new [] {".3ds",".cia",".cxi",".app"}.Contains(Path.GetExtension(args[1]).ToLowerInvariant())) return 1;
            Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
            LibraryForm game = new LibraryForm(args[1], true);Application.Run(game);return game.ExitCode;
        }
        bool library = args.Length == 1 && args[0] == "--biblioteca";
        if (library) args = new string[0];
        else if (args.Length == 0) args = new [] {"--home"};
        if (args.Length > 0) {
            using (Process process = CreateProcess(args, null)) {
                string startupLog = Path.Combine(Root, "HOME", "registros", "lanzador-home-" + DateTime.Now.ToString("yyyyMMdd-HHmmss-ffff") + ".log");
                bool home = args.Length == 1 && args[0] == "--home";
                object logLock = new object();
                if (home) { Directory.CreateDirectory(Path.GetDirectoryName(startupLog)); PruneLogs(Path.GetDirectoryName(startupLog), "lanzador-home-*.log", 30); }
                Action<string> saveLine = line => { if (home && line != null) lock(logLock) File.AppendAllText(startupLog, line + Environment.NewLine, Encoding.UTF8); };
                process.OutputDataReceived += (s,e) => { if (e.Data != null) { Console.WriteLine(e.Data); saveLine(e.Data); } };
                process.ErrorDataReceived += (s,e) => { if (e.Data != null) { Console.Error.WriteLine(e.Data); saveLine(e.Data); } };
                process.Start(); process.BeginOutputReadLine(); process.BeginErrorReadLine(); process.WaitForExit();
                if (process.ExitCode != 0 && args.Length == 1 && args[0] == "--home")
                    MessageBox.Show("No se pudo abrir el HOME. Consulta Logica\\Puente-3DS\\HOME\\registros para ver el error.", "Puente 3DS", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return process.ExitCode;
            }
        }
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        Application.Run(new LibraryForm());
        return 0;
    }
    // Windows CommandLineToArgvW quoting, including trailing backslashes.
    internal static string Quote(string arg) {
        StringBuilder text = new StringBuilder("\"");
        int slash = 0;
        foreach (char c in arg) {
            if (c == '\\') { slash++; continue; }
            if (c == '"') { text.Append('\\', slash * 2 + 1); text.Append(c); slash = 0; continue; }
            text.Append('\\', slash); slash = 0; text.Append(c);
        }
        text.Append('\\', slash * 2); text.Append('"');
        return text.ToString();
    }
    internal static Process CreateProcess(string[] args, string cancel) {
        string script = Path.Combine(Root, "codigo", "puente.py");
        string command = "-B " + Quote(script) + " " + string.Join(" ", args.Select(Quote).ToArray());
        if (cancel != null) command += " --cancel-file " + Quote(cancel);
        ProcessStartInfo info = new ProcessStartInfo(Python, command);
        info.WorkingDirectory = Root;
        info.UseShellExecute = false; info.CreateNoWindow = true;
        info.RedirectStandardOutput = true; info.RedirectStandardError = true;
        info.StandardOutputEncoding = Encoding.UTF8; info.StandardErrorEncoding = Encoding.UTF8;
        info.EnvironmentVariables["PYTHONUTF8"] = "1";
        info.EnvironmentVariables["PYTHONDONTWRITEBYTECODE"] = "1";
        info.EnvironmentVariables["TEMP"] = Path.Combine(Root, "temporal");
        info.EnvironmentVariables["TMP"] = Path.Combine(Root, "temporal");
        return new Process { StartInfo = info };
    }
}

internal sealed class LibraryForm : Form {
    readonly ListBox games = new ListBox();
    readonly TextBox log = new TextBox();
    readonly Label status = new Label();
    readonly Button play = new Button(), prepare = new Button(), test = new Button(), browse = new Button(), folder = new Button(), stop = new Button();
    readonly ToolTip tips = new ToolTip();
    string cancelFile;
    bool busy, closing;
    string currentFolder = DefaultFolder();
    // Carpeta de juegos: la última elegida (se recuerda), o "Juegos 3ds" junto al disco del proyecto.
    static string SettingFile() { return Path.Combine(Puente.Root, "configuracion", "carpeta-juegos.txt"); }
    static string DefaultFolder() {
        try {
            if (File.Exists(SettingFile())) {
                string saved = File.ReadAllText(SettingFile(), Encoding.UTF8).Trim();
                if (Directory.Exists(saved)) return saved;
            }
        } catch (IOException) { }
        string drive = Path.GetPathRoot(Puente.Root) ?? "";
        foreach (string guess in new [] { Path.Combine(drive, "Seagate", "Juegos 3ds"), Path.Combine(drive, "Juegos 3ds"), @"F:\Seagate\Juegos 3ds" })
            if (Directory.Exists(guess)) return guess;
        return Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments);
    }
    readonly bool autoGame;
    internal int ExitCode = 1;
    internal LibraryForm(string gamePath = null, bool autoStart = false) {
        autoGame = autoStart;
        Text = "Puente 3DS — Recompilación para PC";
        Size = new Size(940, 700); MinimumSize = new Size(780, 540); StartPosition = FormStartPosition.CenterScreen;
        Font = new Font("Segoe UI", 10); BackColor = Color.FromArgb(245,246,248);
        TableLayoutPanel layout = new TableLayoutPanel { Dock = DockStyle.Fill, Padding = new Padding(18), ColumnCount = 1, RowCount = 6 };
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 34)); layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 54));
        layout.RowStyles.Add(new RowStyle(SizeType.Percent, 45)); layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 48));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 30)); layout.RowStyles.Add(new RowStyle(SizeType.Percent, 55));
        Label heading = new Label { Text = "Tus juegos de 3DS, recompilados para Windows", Dock = DockStyle.Fill, Font = new Font(Font.FontFamily, 15, FontStyle.Bold) };
        Label detail = new Label { Text = "Convierte el código ARM a código de PC y dibuja con Vulkan. Experimental: conserva servicios de compatibilidad e interpretación de instrucciones pendientes.", Dock = DockStyle.Fill };
        games.Dock = DockStyle.Fill; games.HorizontalScrollbar = true; games.IntegralHeight = false;
        games.DoubleClick += (s,e) => BeginWork("play");
        FlowLayoutPanel buttons = new FlowLayoutPanel { Dock = DockStyle.Fill, WrapContents = false, Padding = new Padding(0,6,0,0) };
        Setup(play, "Jugar", () => BeginWork("play"), 88);
        Setup(prepare, "Preparar", () => BeginWork("prepare"), 90);
        Setup(test, "Probar AOT", () => BeginWork("test"), 105);
        Setup(browse, "Añadir archivo…", AddFile, 135);
        Setup(folder, "Carpeta…", PickFolder, 105);
        Setup(stop, "Detener", Cancel, 90); stop.Enabled = false;
        buttons.Controls.AddRange(new Control[] {play,prepare,test,browse,folder,stop});
        tips.SetToolTip(test,"Prueba sin ventana durante 300 fotogramas y comprueba los contadores AOT. No confirma que todo el juego sea compatible.");
        tips.SetToolTip(prepare,"La primera compilación puede tardar varios minutos. Las siguientes aperturas reutilizan la DLL.");
        status.Dock = DockStyle.Fill; status.Text = "Selecciona un juego. Tus partidas de Citra permanecen separadas.";
        log.Dock = DockStyle.Fill; log.Multiline = true; log.ReadOnly = true; log.ScrollBars = ScrollBars.Both; log.WordWrap = false;
        log.Font = new Font("Consolas",9); log.BackColor = Color.White;
        layout.Controls.Add(heading,0,0); layout.Controls.Add(detail,0,1); layout.Controls.Add(games,0,2);
        layout.Controls.Add(buttons,0,3); layout.Controls.Add(status,0,4); layout.Controls.Add(log,0,5); Controls.Add(layout);
        AllowDrop = true;
        DragEnter += (s,e) => { if (!busy && e.Data.GetDataPresent(DataFormats.FileDrop)) e.Effect = DragDropEffects.Copy; };
        DragDrop += (s,e) => { foreach(string path in (string[])e.Data.GetData(DataFormats.FileDrop)) AddPath(path); };
        FormClosing += (s,e) => { if (busy) { closing = true; Cancel(); e.Cancel = true; } };
        Scan();
        if (autoStart) Shown += (s,e) => {AddPath(gamePath);BeginWork("play");};
    }
    void Setup(Button button, string text, Action action, int width) {
        button.Text = text; button.Width = width; button.Height = 32; button.Click += (s,e) => action();
    }
    static bool IsRom(string path) {
        return new [] {".3ds",".cia",".cxi",".app"}.Contains(Path.GetExtension(path).ToLowerInvariant());
    }
    void AddPath(string path) {
        if (!File.Exists(path) || !IsRom(path)) return;
        string full = Path.GetFullPath(path);
        foreach(Game game in games.Items) if (string.Equals(game.Path, full, StringComparison.OrdinalIgnoreCase)) { games.SelectedItem=game; return; }
        Game item = new Game(full); games.Items.Add(item); games.SelectedItem=item;
    }
    void Scan() {
        games.Items.Clear();
        if (Directory.Exists(currentFolder)) foreach(string path in Directory.GetFiles(currentFolder).Where(IsRom).OrderBy(p=>p)) AddPath(path);
        if (games.Items.Count>0) { games.SelectedIndex=0; foreach(Game item in games.Items) if(item.Prepared) {games.SelectedItem=item;break;} }
    }
    void AddFile() {
        using(OpenFileDialog dialog = new OpenFileDialog {Filter="Juegos 3DS|*.3ds;*.cia;*.cxi;*.app",Multiselect=true,InitialDirectory=currentFolder})
            if(dialog.ShowDialog(this)==DialogResult.OK) foreach(string path in dialog.FileNames) AddPath(path);
    }
    void PickFolder() {
        using(FolderBrowserDialog dialog=new FolderBrowserDialog {SelectedPath=currentFolder,Description="Selecciona tu carpeta de juegos de 3DS"})
            if(dialog.ShowDialog(this)==DialogResult.OK) {
                currentFolder=dialog.SelectedPath;Scan();
                try { Directory.CreateDirectory(Path.GetDirectoryName(SettingFile())); File.WriteAllText(SettingFile(),currentFolder,Encoding.UTF8); } catch (IOException) { }
            }
    }
    void Append(string line) {
        if(IsDisposed) return;
        if(InvokeRequired) {BeginInvoke(new Action<string>(Append),line);return;}
        log.AppendText(line+Environment.NewLine);
    }
    void Cancel() {
        if(!busy || cancelFile==null) return;
        File.WriteAllText(cancelFile,"cancelar",Encoding.UTF8); stop.Enabled=false; status.Text="Deteniendo esta sesión del puente…";
    }
    void SetBusy(bool value) {
        busy=value; play.Enabled=prepare.Enabled=test.Enabled=browse.Enabled=folder.Enabled=games.Enabled=!value;stop.Enabled=value;
    }
    void BeginWork(string mode) {
        if(busy) return;
        Game selected=games.SelectedItem as Game;
        if(selected==null) {status.Text="Selecciona o añade un archivo de juego.";return;}
        Directory.CreateDirectory(Path.Combine(Puente.Root,"temporal"));
        cancelFile=Path.Combine(Puente.Root,"temporal","cancelar-"+Guid.NewGuid().ToString("N")+".flag");
        string cancel=cancelFile;
        string[] args = mode=="prepare" ? new []{selected.Path,"--prepare"} : mode=="test" ? new []{selected.Path,"--test","300"} : new []{selected.Path};
        log.Clear(); status.Text=mode=="test" ? "Comprobando el arranque y los contadores AOT…" : "Preparando el juego; la primera vez puede tardar…";SetBusy(true);
        Thread worker = new Thread(()=> {
            int code=1;
            try {
                using(Process process=Puente.CreateProcess(args,cancel)) {
                    process.OutputDataReceived+=(s,e)=>{if(e.Data!=null) Append(e.Data);};
                    process.ErrorDataReceived+=(s,e)=>{if(e.Data!=null) Append(e.Data);};
                    process.Start();process.BeginOutputReadLine();process.BeginErrorReadLine();process.WaitForExit();code=process.ExitCode;
                }
            } catch(Exception error) {Append("ERROR: "+error.Message);}
            bool cancelled=File.Exists(cancel); if(cancelled) File.Delete(cancel);
            if(!IsDisposed) BeginInvoke(new Action(()=>{SetBusy(false);ExitCode=code;status.Text=cancelled?"Operación detenida.":code==0?"Terminado. Consulta el registro de esta sesión.":"La operación falló; revisa el registro de abajo.";if(closing || (autoGame && code==0)) Close();}));
        });
        worker.IsBackground=true;worker.Start();
    }
    sealed class Game {
        internal readonly string Path;
        internal readonly bool Prepared;
        internal Game(string path) {
            Path=path;
            try {
                string index=System.IO.Path.Combine(Puente.Root,"biblioteca.json");
                if(File.Exists(index)) {
                    var entries=new JavaScriptSerializer().Deserialize<Dictionary<string,object>>(File.ReadAllText(index,Encoding.UTF8));
                    foreach(var value in entries.Values) {
                        var entry=value as Dictionary<string,object>;
                        if(entry==null) continue;
                        var origin=entry["origen"] as Dictionary<string,object>;
                        if(origin!=null && string.Equals((string)origin["ruta"],path,StringComparison.OrdinalIgnoreCase) && File.Exists((string)entry["biblioteca"])) {Prepared=true;break;}
                    }
                }
            } catch { /* The backend validates cache contents again before loading code. */ }
        }
        public override string ToString() {return (Prepared?"[Compilado] ":"")+System.IO.Path.GetFileNameWithoutExtension(Path)+"   ["+System.IO.Path.GetExtension(Path).TrimStart('.').ToUpperInvariant()+"]";}
    }
}
