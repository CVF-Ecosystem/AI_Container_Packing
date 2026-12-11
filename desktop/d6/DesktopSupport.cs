using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Text;
using System.Text.RegularExpressions;
using System.Windows;
using System.Windows.Automation;
using System.Windows.Controls;
using Microsoft.Win32;

internal static class DesktopSupport
{
    static readonly object sync = new object();
    static readonly Encoding utf8 = new UTF8Encoding(false);
    internal static string LibraryRoot()
    {
#if DESKTOP_D11_RC2
        const string folder = "ContainerLabDesktop-D11-RC2";
#elif DESKTOP_D11
        const string folder = "ContainerLabDesktop-D11";
#elif DESKTOP_D10
        const string folder = "ContainerLabDesktop-D10";
#elif DESKTOP_D9
        const string folder = "ContainerLabDesktop-D9";
#elif DESKTOP_D8
        const string folder = "ContainerLabDesktop-D8";
#elif DESKTOP_D7
        const string folder = "ContainerLabDesktop-D7";
#else
        const string folder = "ContainerLabDesktop-D2";
#endif
        string root = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), folder);
        string id = Environment.GetEnvironmentVariable("CONTAINER_LAB_TEST_LIBRARY_ID");
        if (String.IsNullOrEmpty(id)) return root;
        Guid parsed;
        if (!Guid.TryParseExact(id, "N", out parsed)) throw new ArgumentException("Invalid test library id");
        return Path.Combine(root, "test-libraries", parsed.ToString("N"));
    }
    static string LogPath { get { return Path.Combine(LibraryRoot(), "diagnostics", "events.jsonl"); } }
    static string Version
    {
        get {
            var value = (AssemblyInformationalVersionAttribute)Attribute.GetCustomAttribute(Assembly.GetExecutingAssembly(), typeof(AssemblyInformationalVersionAttribute));
            string version = value == null ? "unknown" : value.InformationalVersion;
            return Regex.IsMatch(version, @"\A[0-9A-Za-z.+-]{1,40}\z") ? version : "unknown";
        }
    }
    internal static void Record(string category, string code)
    {
        if (!((category == "operation" && code == "OPERATION_FAILED") || (category == "transfer" && code == "TRANSFER_FAILED") || (category == "guide" && code == "GUIDE_OPENED"))) return;
        try {
            lock (sync) {
                string path = LogPath;
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                if (File.Exists(path) && new FileInfo(path).Length > 60000) File.WriteAllText(path, "", utf8);
                string line = "{\"utc\":\"" + DateTime.UtcNow.ToString("yyyy-MM-dd'T'HH:mm:ss'Z'", CultureInfo.InvariantCulture) +
                    "\",\"category\":\"" + category + "\",\"code\":\"" + code + "\",\"outcome\":\"" + (code == "GUIDE_OPENED" ? "success" : "failure") + "\",\"version\":\"" + Version + "\"}";
                File.AppendAllText(path, line + "\n", utf8);
            }
        } catch (IOException) { } catch (UnauthorizedAccessException) { }
    }
    internal static void Show(Window owner)
    {
        var window = new Window { Title = "Trợ giúp và phiên bản", Width = 480, Height = 310,
            MinWidth = 400, MinHeight = 280, Owner = owner, WindowStartupLocation = WindowStartupLocation.CenterOwner };
        var panel = new StackPanel { Margin = new Thickness(20) };
        window.Content = panel;
        var version = new TextBlock { Text = "Container Lab Desktop · phiên bản " + Version, FontSize = 17, TextWrapping = TextWrapping.Wrap };
        AutomationProperties.SetAutomationId(version, "SupportVersion");
        panel.Children.Add(version);
        panel.Children.Add(new TextBlock { Text = "Nhật ký chỉ lưu thời gian, loại thao tác, mã, kết quả và phiên bản trên máy này. Bạn tự chọn nơi lưu bản sao.", TextWrapping = TextWrapping.Wrap, Margin = new Thickness(0, 12, 0, 5) });
        var status = new TextBlock { TextWrapping = TextWrapping.Wrap, Margin = new Thickness(0, 12, 0, 0) };
        AutomationProperties.SetAutomationId(status, "SupportStatus");
        var guide = new Button { Content = "Mở hướng dẫn", Padding = new Thickness(10, 6, 10, 6), Margin = new Thickness(0, 6, 0, 0) };
        AutomationProperties.SetAutomationId(guide, "OpenGuide");
        guide.Click += delegate {
            try {
                string path = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "huong-dan.html");
                if (!File.Exists(path)) throw new FileNotFoundException();
                Process.Start(new ProcessStartInfo(path) { UseShellExecute = true });
                Record("guide", "GUIDE_OPENED");
                status.Text = "Đã yêu cầu mở hướng dẫn trên máy.";
            } catch (Exception) { status.Text = "Không mở được hướng dẫn. Hãy kiểm tra ứng dụng mặc định cho tệp HTML."; }
        };
        var export = new Button { Content = "Lưu bản chẩn đoán", Padding = new Thickness(10, 6, 10, 6), Margin = new Thickness(0, 6, 0, 0) };
        AutomationProperties.SetAutomationId(export, "ExportDiagnostics");
        export.Click += delegate {
            try {
                string source = LogPath;
                if (!File.Exists(source)) { status.Text = "Chưa có lỗi để lưu. Hãy thử lại sau khi xảy ra lỗi."; return; }
                var dialog = new SaveFileDialog { Title = "Lưu bản chẩn đoán", Filter = "Nhật ký chẩn đoán (*.jsonl)|*.jsonl", FileName = "container-lab-chan-doan.jsonl", AddExtension = true, OverwritePrompt = true };
                if (dialog.ShowDialog(window) != true) { status.Text = "Đã hủy lưu bản chẩn đoán."; return; }
                if (String.Equals(Path.GetFullPath(source), Path.GetFullPath(dialog.FileName), StringComparison.OrdinalIgnoreCase)) throw new IOException();
                lock (sync) {
                    if (new FileInfo(source).Length > 62000) throw new IOException();
                    string[] lines = File.ReadAllLines(source, utf8);
                    string pattern = "\\A\\{\\\"utc\\\":\\\"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\\\",\\\"category\\\":\\\"(operation|transfer|guide)\\\",\\\"code\\\":\\\"(OPERATION_FAILED|TRANSFER_FAILED|GUIDE_OPENED)\\\",\\\"outcome\\\":\\\"(success|failure)\\\",\\\"version\\\":\\\"[0-9A-Za-z.+-]{1,40}\\\"\\}\\z";
                    foreach (string line in lines) {
                        if (line.Length > 250 || !Regex.IsMatch(line, pattern) ||
                            !(line.Contains("\"category\":\"operation\",\"code\":\"OPERATION_FAILED\",\"outcome\":\"failure\"") ||
                              line.Contains("\"category\":\"transfer\",\"code\":\"TRANSFER_FAILED\",\"outcome\":\"failure\"") ||
                              line.Contains("\"category\":\"guide\",\"code\":\"GUIDE_OPENED\",\"outcome\":\"success\""))) throw new IOException();
                    }
                    File.WriteAllLines(dialog.FileName, lines, utf8);
                }
                status.Text = "Đã lưu bản chẩn đoán. Bạn có thể tự gửi tệp khi cần hỗ trợ.";
            } catch (Exception) { status.Text = "Không lưu được bản chẩn đoán. Hãy chọn vị trí khác và thử lại."; }
        };
        panel.Children.Add(guide); panel.Children.Add(export); panel.Children.Add(status);
        window.ShowDialog();
    }
}
