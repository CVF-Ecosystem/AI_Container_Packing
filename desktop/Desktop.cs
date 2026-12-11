using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows;
using System.Windows.Automation;
using System.Windows.Controls;
using System.Windows.Media;

public class DesktopApp : Application
{
    static Mutex single;
    [STAThread] public static void Main()
    {
        bool first;
        single = new Mutex(true, "Local\\ContainerLabDesktopD1", out first);
        if (!first) { MessageBox.Show("Container Lab đang mở. Vui lòng sử dụng cửa sổ hiện có.", "Container Lab"); return; }
        try { new DesktopApp().Run(new MainWindow()); }
        finally { single.ReleaseMutex(); single.Dispose(); }
    }
}

public class MainWindow : Window
{
    readonly string dir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "ContainerLabDesktop-D1", "data", "lots");
    readonly JavaScriptSerializer json = new JavaScriptSerializer { MaxJsonLength = Int32.MaxValue, RecursionLimit = 200 };
    readonly ListBox lots = new ListBox();
    readonly TextBox name = new TextBox();
    readonly TextBlock result = new TextBlock();
    readonly TextBlock message = new TextBlock();
    readonly TextBlock currentTitle = new TextBlock();
    readonly Button create = new Button();
    readonly Button solve = new Button();
    readonly CancellationTokenSource cancel = new CancellationTokenSource();
    Dictionary<string, object> current;
    bool loading;
    bool busy;
    bool suppressPrevious;
    static readonly Brush Ink = Brush("#162D3D"), Muted = Brush("#617482"), Teal = Brush("#087E81"), Light = Brush("#F3F7F7");
    static Brush Brush(string value) { return (Brush)new BrushConverter().ConvertFromString(value); }
    static TextBlock Text(string value, double size, Brush color, FontWeight weight)
    { return new TextBlock { Text = value, FontSize = size, Foreground = color, FontWeight = weight, TextWrapping = TextWrapping.Wrap }; }
    static void Id(DependencyObject el, string id) { AutomationProperties.SetAutomationId(el, id); }
    static Button Button(string label, bool primary)
    {
        return new Button { Content = label, Background = primary ? Teal : Brushes.White, Foreground = primary ? Brushes.White : Ink,
            BorderBrush = primary ? Teal : Brush("#CEDBDD"), BorderThickness = new Thickness(1), Padding = new Thickness(17, 10, 17, 10),
            FontSize = 14, FontWeight = FontWeights.SemiBold, Cursor = System.Windows.Input.Cursors.Hand, HorizontalContentAlignment = HorizontalAlignment.Center };
    }
    static Border Card(UIElement child)
    { return new Border { Child = child, Background = Brushes.White, CornerRadius = new CornerRadius(9), BorderBrush = Brush("#DFE9E9"), BorderThickness = new Thickness(1), Padding = new Thickness(22), Margin = new Thickness(0, 0, 0, 16) }; }
    static void CopyButton(Button target, Button source)
    { target.Content=source.Content; target.Background=source.Background; target.Foreground=source.Foreground; target.BorderBrush=source.BorderBrush; target.BorderThickness=source.BorderThickness; target.Padding=source.Padding; target.FontSize=source.FontSize; target.FontWeight=source.FontWeight; target.Cursor=source.Cursor; }
    public MainWindow()
    {
        Title = "Container Lab — Lô hàng"; Width = 1120; Height = 760; MinWidth = 820; MinHeight = 620; Background = Light;
        WindowStartupLocation = WindowStartupLocation.CenterScreen; FontFamily = new FontFamily("Segoe UI");
        Directory.CreateDirectory(dir);
        var root = new Grid(); root.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(245) }); root.ColumnDefinitions.Add(new ColumnDefinition()); Content = root;
        var side = new DockPanel { Background = Brush("#123245"), LastChildFill = true }; root.Children.Add(side);
        var brand = new StackPanel { Margin = new Thickness(24, 28, 20, 30) }; DockPanel.SetDock(brand, Dock.Top); side.Children.Add(brand);
        brand.Children.Add(Text("CONTAINER LAB", 14, Brush("#8FDFD4"), FontWeights.Bold));
        brand.Children.Add(new TextBlock { Text = "Không gian lập hàng", Foreground = Brushes.White, FontSize = 18, FontWeight = FontWeights.SemiBold, Margin = new Thickness(0, 7, 0, 0) });
        var footer = Text("DỮ LIỆU TRÊN MÁY NÀY\nBản nội bộ · Desktop", 11, Brush("#9DB5BF"), FontWeights.Normal); footer.Margin = new Thickness(24, 20, 24, 24); DockPanel.SetDock(footer, Dock.Bottom); side.Children.Add(footer);
        var nav = new StackPanel(); side.Children.Add(nav);
        var navItem = new Border { Background = Brush("#205367"), CornerRadius = new CornerRadius(6), Padding = new Thickness(16, 12, 16, 12), Margin = new Thickness(12, 0, 12, 0), Child = Text("▣   Lô hàng", 14, Brushes.White, FontWeights.SemiBold) }; nav.Children.Add(navItem);
        var page = new Grid { Margin = new Thickness(32, 24, 32, 22) }; Grid.SetColumn(page, 1); root.Children.Add(page);
        page.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto }); page.RowDefinitions.Add(new RowDefinition());
        var header = new StackPanel { Margin = new Thickness(0, 0, 0, 22) }; page.Children.Add(header);
        header.Children.Add(Text("LÔ HÀNG  /  TỔNG QUAN", 11, Teal, FontWeights.Bold));
        header.Children.Add(new TextBlock { Text = "Lô hàng của bạn", Foreground = Ink, FontSize = 29, FontWeight = FontWeights.SemiBold, Margin = new Thickness(0, 6, 0, 0) });
        header.Children.Add(new TextBlock { Text = "Tạo lô, tính ca mẫu và mở lại kết quả đã lưu trên máy này.", Foreground = Muted, FontSize = 14, Margin = new Thickness(0, 6, 0, 0) });
        var content = new Grid(); Grid.SetRow(content, 1); page.Children.Add(content); content.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(300) }); content.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(18) }); content.ColumnDefinitions.Add(new ColumnDefinition());
        var left = new StackPanel(); content.Children.Add(left);
        var form = new StackPanel(); form.Children.Add(Text("Tạo lô hàng", 18, Ink, FontWeights.SemiBold));
        form.Children.Add(new TextBlock { Text = "Tên lô", Foreground = Muted, FontSize = 12, Margin = new Thickness(0, 16, 0, 6) });
        name.Height = 38; name.FontSize = 14; name.Padding = new Thickness(9, 7, 9, 5); name.BorderBrush = Brush("#C9D8DB"); Id(name, "LotName"); form.Children.Add(name);
        CopyButton(create, Button("+  Tạo và lưu lô", true)); create.Margin = new Thickness(0, 12, 0, 0); Id(create, "CreateLot"); create.Click += CreateLot; form.Children.Add(create); left.Children.Add(Card(form));
        var listPanel = new StackPanel(); listPanel.Children.Add(Text("Lô đã lưu", 18, Ink, FontWeights.SemiBold));
        listPanel.Children.Add(new TextBlock { Text = "Chọn một lô để xem lại", Foreground = Muted, FontSize = 12, Margin = new Thickness(0, 5, 0, 10) });
        lots.Height = 250; lots.BorderThickness = new Thickness(0); lots.Background = Brushes.White; lots.FontSize = 14; lots.DisplayMemberPath = "Label"; Id(lots, "LotList"); lots.SelectionChanged += SelectLot; listPanel.Children.Add(lots); left.Children.Add(Card(listPanel));
        var right = new StackPanel(); Grid.SetColumn(right, 2); content.Children.Add(right);
        var work = new StackPanel(); work.Children.Add(Text("LÔ ĐANG CHỌN", 11, Teal, FontWeights.Bold));
        currentTitle.Text = "Chưa chọn lô"; currentTitle.FontSize = 23; currentTitle.FontWeight = FontWeights.SemiBold; currentTitle.Foreground = Ink; currentTitle.Margin = new Thickness(0, 7, 0, 6); work.Children.Add(currentTitle);
        work.Children.Add(new TextBlock { Text = "Ca mẫu gồm 5 kiện, sử dụng bộ tính và kiểm tra cục bộ.", Foreground = Muted, FontSize = 13, TextWrapping = TextWrapping.Wrap });
        CopyButton(solve, Button("Tính phương án mẫu  →", true)); solve.HorizontalAlignment = HorizontalAlignment.Left; solve.Margin = new Thickness(0, 22, 0, 0); solve.IsEnabled = false; Id(solve, "SolveSample"); solve.Click += Solve; work.Children.Add(solve); right.Children.Add(Card(work));
        var outcome = new StackPanel(); outcome.Children.Add(Text("Kết quả phương án", 18, Ink, FontWeights.SemiBold));
        result.Text = "Chưa có kết quả. Tạo hoặc chọn một lô để bắt đầu."; result.Foreground = Ink; result.FontSize = 17; result.TextWrapping = TextWrapping.Wrap; result.Margin = new Thickness(0, 18, 0, 5); Id(result, "ResultText"); outcome.Children.Add(result);
        message.Foreground = Muted; message.FontSize = 12; message.TextWrapping = TextWrapping.Wrap; message.Margin = new Thickness(0, 8, 0, 0); outcome.Children.Add(message); right.Children.Add(Card(outcome));
        Closed += delegate { cancel.Cancel(); };
        LoadLots(null);
    }
    sealed class LotItem { public string Id {get;set;} public string Label {get;set;} }
    string PathFor(string id) { return Path.Combine(dir, id + ".json"); }
    object Value(Dictionary<string,object> d, string key) { object v; return d != null && d.TryGetValue(key, out v) ? v : null; }
    string Str(Dictionary<string,object> d, string key) { return Convert.ToString(Value(d,key), System.Globalization.CultureInfo.InvariantCulture) ?? ""; }
    void Save(Dictionary<string,object> lot)
    {
        string id = Str(lot, "id"), path = PathFor(id), tmp = path + "." + Guid.NewGuid().ToString("N") + ".tmp";
        try { File.WriteAllText(tmp, json.Serialize(lot), new UTF8Encoding(false)); if (File.Exists(path)) File.Replace(tmp, path, null); else File.Move(tmp, path); }
        finally { if (File.Exists(tmp)) File.Delete(tmp); }
    }
    Dictionary<string,object> Read(string id)
    { return json.Deserialize<Dictionary<string,object>>(File.ReadAllText(PathFor(id), Encoding.UTF8)); }
    void LoadLots(string selected)
    {
        loading = true;
        try {
            lots.Items.Clear(); LotItem select = null;
            foreach (string path in Directory.GetFiles(dir, "*.json").OrderByDescending(File.GetLastWriteTimeUtc)) {
                try { var lot = json.Deserialize<Dictionary<string,object>>(File.ReadAllText(path, Encoding.UTF8)); string id = Str(lot,"id");
                    if (id != System.IO.Path.GetFileNameWithoutExtension(path) || !System.Text.RegularExpressions.Regex.IsMatch(id, "^[0-9a-f]{32}$")) continue;
                    var item = new LotItem { Id=id, Label=Str(lot,"name") }; lots.Items.Add(item); if (id == selected) select = item;
                } catch { /* Keep other lots accessible; do not overwrite damaged files. */ }
            }
            if (select != null) lots.SelectedItem = select;
        } finally { loading = false; }
    }
    void CreateLot(object sender, RoutedEventArgs e)
    {
        string n = name.Text.Trim(); if (n.Length == 0 || n.Length > 120) { message.Text = "Vui lòng nhập tên lô từ 1 đến 120 ký tự."; return; }
        try { var lot = new Dictionary<string,object> { {"id",Guid.NewGuid().ToString("N")}, {"name",n}, {"result",null}, {"created_utc",DateTime.UtcNow.ToString("o")} }; Save(lot); current=lot; suppressPrevious=false; LoadLots(Str(lot,"id")); Render(); message.Text="Đã tạo và lưu lô trên máy này."; }
        catch (Exception ex) { message.Text = "Không thể lưu lô: " + ex.Message; }
    }
    void SelectLot(object sender, SelectionChangedEventArgs e)
    {
        if (loading || busy) return; var item = lots.SelectedItem as LotItem; if (item == null) return;
        try { current = Read(item.Id); suppressPrevious=false; Render(); message.Text = "Đã mở lô đã lưu."; }
        catch (Exception ex) { current=null; Render(); message.Text="Không thể mở lô: " + ex.Message; }
    }
    string FormatMass(Dictionary<string,object> r)
    {
        decimal mass;
        if (Decimal.TryParse(Str(r,"mass_kg"), System.Globalization.NumberStyles.Float,
            System.Globalization.CultureInfo.InvariantCulture, out mass))
            return mass.ToString("0.###", System.Globalization.CultureInfo.GetCultureInfo("vi-VN"));
        return Str(r,"mass_kg");
    }
    void Render()
    {
        currentTitle.Text = current == null ? "Chưa chọn lô" : Str(current,"name"); solve.IsEnabled = current != null && !busy;
        var r = current == null ? null : Value(current,"result") as Dictionary<string,object>;
        if (suppressPrevious || r == null || !String.Equals(Str(r,"ok"),"True",StringComparison.OrdinalIgnoreCase)) { result.Text = "Chưa có kết quả được kiểm tra."; return; }
        result.Text = Str(r,"units") + "/" + Str(r,"target_units") + " kiện đã xếp  ·  " + FormatMass(r) + " kg\nPhương án đã được kiểm tra";
    }
    async void Solve(object sender, RoutedEventArgs e)
    {
        if (current == null || busy) return;
        busy = true; create.IsEnabled = false; lots.IsEnabled = false; solve.IsEnabled = false;
        try {
            // Keep the last committed plan intact; hide it while this attempt runs.
            suppressPrevious = true; Render(); result.Text = "Đang tính phương án…"; message.Text = "Vui lòng đợi bộ tính và bước kiểm tra hoàn tất.";
            var r = await SolverBridge.SolveSampleAsync(cancel.Token);
            if (cancel.IsCancellationRequested) return;
            bool ok = r != null && String.Equals(Str(r,"ok"),"True",StringComparison.OrdinalIgnoreCase) && Value(r,"bundle") != null;
            if (!ok) { Render(); message.Text = "Lần tính này chưa có phương án hợp lệ; kết quả trước vẫn được lưu. " + (r == null ? "Không nhận được kết quả." : (Str(r,"reason") + " " + Str(r,"error")).Trim()); return; }
            var updated = new Dictionary<string,object>(current); updated["result"] = r; Save(updated); current = updated; suppressPrevious = false; Render(); message.Text = "Đã lưu kết quả thực tế cùng lô hàng.";
        } catch (OperationCanceledException) { if (!cancel.IsCancellationRequested) message.Text = "Đã dừng tính."; }
        catch (Exception ex) { Render(); message.Text = "Không thể tính hoặc lưu kết quả; dữ liệu đã lưu trước đó được giữ lại: " + ex.Message; }
        finally { busy=false; create.IsEnabled=true; lots.IsEnabled=true; solve.IsEnabled=current!=null; }
    }
}
