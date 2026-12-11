using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using System.Threading;
using System.Windows;
using System.Windows.Automation;
using System.Windows.Controls;
using System.Windows.Media;
public class DesktopApp : Application
{
    static Mutex single;
    [STAThread] public static void Main()
    {
#if DESKTOP_D6
        try { DesktopSupport.LibraryRoot(); }
        catch (ArgumentException) { MessageBox.Show("Thiết lập thư viện kiểm thử không hợp lệ. Ứng dụng chưa mở."); return; }
#endif
        bool first;
#if DESKTOP_D11_RC2
        single = new Mutex(true, "Local\\ContainerLabDesktopD11RC2", out first);
#elif DESKTOP_D11
        single = new Mutex(true, "Local\\ContainerLabDesktopD11", out first);
#elif DESKTOP_D10
        single = new Mutex(true, "Local\\ContainerLabDesktopD10", out first);
#elif DESKTOP_D9
        single = new Mutex(true, "Local\\ContainerLabDesktopD9", out first);
#elif DESKTOP_D8
        single = new Mutex(true, "Local\\ContainerLabDesktopD8", out first);
#elif DESKTOP_D7
        single = new Mutex(true, "Local\\ContainerLabDesktopD7", out first);
#else
        single = new Mutex(true, "Local\\ContainerLabDesktopD2", out first);
#endif
        if (!first)
        {
            MessageBox.Show("Container Lab đang mở.");
            return;
        }
        try
        {
#if DESKTOP_D11
            // Keep the WPF client visible when the hardware compositor produces a blank surface.
            RenderOptions.ProcessRenderMode = System.Windows.Interop.RenderMode.SoftwareOnly;
#endif
            new DesktopApp().Run(new MainWindow());
        }
        finally
        {
            single.ReleaseMutex();
            single.Dispose();
        }
    }
}
public partial class MainWindow : Window
{
    readonly TextBox newName = new TextBox(), search = new TextBox(), draftName = new TextBox(), payload = new TextBox(), importPath = new TextBox();
    readonly ListBox lots = new ListBox(), runs = new ListBox(), runDetails = new ListBox();
    readonly TextBlock title = new TextBlock(), result = new TextBlock(), status = new TextBlock(), report = new TextBlock(), draftState = new TextBlock();
    readonly Button create = new Button(), save = new Button(), clone = new Button(), solve = new Button(), importD1 = new Button(), importLegacy = new Button();
    readonly CancellationTokenSource cancellation = new CancellationTokenSource();
    Dictionary<string,object> current;
    bool loading, busy;
    int searchGeneration;
    static readonly Brush ink = Brush("#173442"), teal = Brush("#087F80"), muted = Brush("#596F79");
    static Brush Brush(string v)
    {
        return (Brush)new BrushConverter().ConvertFromString(v);
    }
    static void Id(DependencyObject v, string id)
    {
        AutomationProperties.SetAutomationId(v,id);
    }
    static string S(Dictionary<string,object> d,string key)
    {
        object v;
        return d!=null && d.TryGetValue(key,out v) && v!=null ? Convert.ToString(v,CultureInfo.InvariantCulture) : "";
    }
    static object V(Dictionary<string,object> d,string key)
    {
        object v;
        return d!=null && d.TryGetValue(key,out v) ? v : null;
    }
    static Dictionary<string,object> D(object v)
    {
        return v as Dictionary<string,object>;
    }
    static System.Collections.IEnumerable Items(object v)
    {
        return v as System.Collections.IEnumerable ?? new object[0];
    }
    static Dictionary<string,object> Args(params object[] v)
    {
        var d=new Dictionary<string,object>();
        for(int i=0;i<v.Length;i+=2)d[(string)v[i]]=v[i+1];
        return d;
    }
    static TextBlock T(string text,double size,Brush color)
    {
        return new TextBlock
        {
            Text=text,FontSize=size,Foreground=color,TextWrapping=TextWrapping.Wrap
        }
        ;
    }
    static void Setup(Button b,string text,string id,bool primary)
    {
        b.Content=text;
        Id(b,id);
        b.Padding=new Thickness(12,7,12,7);
        b.Margin=new Thickness(0,6,6,0);
        b.Background=primary?teal:Brushes.White;
        b.Foreground=primary?Brushes.White:ink;
        b.BorderBrush=Brush("#B6CFD0");
    }
    static void Input(TextBox b,string id)
    {
        Id(b,id);
        b.Height=32;
        b.Padding=new Thickness(6,4,6,3);
        b.Margin=new Thickness(0,3,0,5);
    }
    static Border Card(UIElement child)
    {
        return new Border
        {
            Child=child,Background=Brushes.White,CornerRadius=new CornerRadius(7),Padding=new Thickness(15),Margin=new Thickness(0,0,0,10),BorderBrush=Brush("#DCE8E8"),BorderThickness=new Thickness(1)
        }
        ;
    }
    static void Label(Panel p,string s)
    {
        var x=T(s,12,muted);
        x.Margin=new Thickness(0,6,0,0);
        p.Children.Add(x);
    }
    #if !DESKTOP_D3
    public MainWindow()
    {
        Title="Container Lab Desktop D2";
        Width=1180;
        Height=800;
        MinWidth=850;
        MinHeight=650;
        Background=Brush("#F1F6F6");
        FontFamily=new FontFamily("Segoe UI");
        WindowStartupLocation=WindowStartupLocation.CenterScreen;
        var root=new Grid
        {
            Margin=new Thickness(20)
        }
        ;
        root.ColumnDefinitions.Add(new ColumnDefinition {Width=new GridLength(300)});
        root.ColumnDefinitions.Add(new ColumnDefinition {Width=new GridLength(16)});
        root.ColumnDefinitions.Add(new ColumnDefinition());
        Content=root;
        var left=new StackPanel();
        root.Children.Add(left);
        left.Children.Add(T("CONTAINER LAB · D2",19,teal));
        var createBox=new StackPanel();
        createBox.Children.Add(T("Tạo lô mới",17,ink));
        Label(createBox,"Tên lô");
        Input(newName,"LotName");
        createBox.Children.Add(newName);
        Setup(create,"+ Tạo và lưu lô","CreateLot",true);
        create.Click+=Create;
        createBox.Children.Add(create);
        left.Children.Add(Card(createBox));
        var listBox=new StackPanel();
        listBox.Children.Add(T("Lô hàng trên máy",17,ink));
        Label(listBox,"Tìm theo tên");
        Input(search,"SearchLots");
        search.TextChanged+=async delegate
        {
            if(!loading) await Refresh(current == null ? null : S(current,"id"));
        }
        ;
        listBox.Children.Add(search);
        lots.Height=290;
        Id(lots,"LotList");
        lots.DisplayMemberPath="Label";
        lots.SelectionChanged+=Select;
        listBox.Children.Add(lots);
        left.Children.Add(Card(listBox));
        var rightScroll=new ScrollViewer
        {
            VerticalScrollBarVisibility=ScrollBarVisibility.Auto
        }
        ;
        Grid.SetColumn(rightScroll,2);
        root.Children.Add(rightScroll);
        var right=new StackPanel();
        rightScroll.Content=right;
        var work=new StackPanel();
        title.Text="Chưa chọn lô";
        title.FontSize=23;
        title.Foreground=ink;
        title.FontWeight=FontWeights.SemiBold;
        Id(title,"CurrentLot");
        work.Children.Add(title);
        Label(work,"Tên bản nháp");
        Input(draftName,"DraftName");
        work.Children.Add(draftName);
        Label(work,"Tải cho phép (kg, dùng dấu chấm cho phần lẻ)");
        Input(payload,"DraftPayloadKg");
        work.Children.Add(payload);
        draftState.Foreground=muted;
        draftState.TextWrapping=TextWrapping.Wrap;
        Id(draftState,"DraftState");
        work.Children.Add(draftState);
        var actions=new WrapPanel();
        Setup(save,"Lưu bản nháp","SaveDraft",false);
        Setup(clone,"Nhân bản","CloneLot",false);
        Setup(solve,"Tính phương án","SolveSample",true);
        save.Click+=Save;
        clone.Click+=Clone;
        solve.Click+=Solve;
        actions.Children.Add(save);
        actions.Children.Add(clone);
        actions.Children.Add(solve);
        work.Children.Add(actions);
        right.Children.Add(Card(work));
        var history=new StackPanel();
        history.Children.Add(T("Lịch sử tính",17,ink));
        Label(history,"Chọn một lần để xem lại đầu vào và kết quả");
        runs.Height=100;
        runs.DisplayMemberPath="Label";
        Id(runs,"RunList");
        runs.SelectionChanged+=SelectRun;
        history.Children.Add(runs);
        result.Text="Chưa có kết quả.";
        result.Foreground=ink;
        result.TextWrapping=TextWrapping.Wrap;
        result.Margin=new Thickness(0,8,0,0);
        Id(result,"ResultText");
        history.Children.Add(result);
        var details = new Expander { Header = "Chi tiết kiện của lần tính", Margin = new Thickness(0, 8, 0, 0) };
        runDetails.MaxHeight = 180;
        runDetails.MinHeight = 50;
        runDetails.HorizontalContentAlignment = HorizontalAlignment.Stretch;
        Id(runDetails, "RunDetails");
        details.Content = runDetails;
        history.Children.Add(details);
        right.Children.Add(Card(history));
        var import=new StackPanel();
        import.Children.Add(T("Nhập hồ sơ cũ",17,ink));
        Label(import,"Đường dẫn thư mục nguồn (có thể dán đường dẫn)");
        Input(importPath,"ImportPath");
        import.Children.Add(importPath);
        var buttons=new WrapPanel();
        var browse=new Button();
        Setup(browse,"Chọn thư mục","BrowseImport",false);
        browse.Click+=Browse;
        Setup(importD1,"Nhập D1","ImportD1",false);
        Setup(importLegacy,"Nhập hồ sơ ZIP cũ","ImportLegacy",false);
        importD1.Click+=ImportD1;
        importLegacy.Click+=ImportLegacy;
        buttons.Children.Add(browse);
        buttons.Children.Add(importD1);
        buttons.Children.Add(importLegacy);
        import.Children.Add(buttons);
        report.Foreground=muted;
        report.TextWrapping=TextWrapping.Wrap;
        Id(report,"ImportReport");
        import.Children.Add(report);
        right.Children.Add(Card(import));
        status.Foreground=muted;
        status.TextWrapping=TextWrapping.Wrap;
        Id(status,"StatusText");
        right.Children.Add(status);
        Closed+=delegate
        {
            cancellation.Cancel();
        }
        ;
        SetEnabled();
        Loaded+=async delegate
        {
            await Refresh(null);
        }
        ;
    }
    #endif
    sealed class Row
    {
        public string Id
        {
            get;
            set;
        }
        public string Label
        {
            get;
            set;
        }
    }
    void SetEnabled()
    {
        create.IsEnabled=!busy;
        lots.IsEnabled=!busy;
        runs.IsEnabled=!busy;
        search.IsEnabled=!busy;
        save.IsEnabled=clone.IsEnabled=solve.IsEnabled=current!=null&&!busy;
        importD1.IsEnabled=importLegacy.IsEnabled=!busy;
        #if DESKTOP_D5
        SetTransferEnabled();
        #endif
        #if DESKTOP_D3
        cargo.IsEnabled = current != null && !busy && !cargoLoading;
        chooseCargo.IsEnabled = importCargo.IsEnabled = cargoPath.IsEnabled = current != null && !busy && !cargoLoading;
        payload.IsEnabled = draftName.IsEnabled = current != null && !busy && !cargoLoading;
        clone.IsEnabled = current != null && !busy && !cargoLoading;
        create.IsEnabled = !busy && !cargoLoading;
        preset.IsEnabled = goal.IsEnabled = current != null && !busy && !cargoLoading;
        save.IsEnabled = solve.IsEnabled = current != null && !busy && !cargoLoading;
        #if DESKTOP_D8
        lots.IsEnabled = openLibraryLot.IsEnabled = !busy && !cargoLoading;
        #endif
        #endif
    }
    async System.Threading.Tasks.Task<Dictionary<string,object>> Call(string action,Dictionary<string,object> args)
    {
        var r=await D2Bridge.CallAsync(action,args,cancellation.Token);
        if(r==null) throw new Exception("Không nhận được phản hồi.");
        if(!String.Equals(S(r,"ok"),"True",StringComparison.OrdinalIgnoreCase)) throw new Exception(S(r,"error"));
        return r;
    }
    void ShowError(Exception e)
    {
#if DESKTOP_D6
        if (!(e is OperationCanceledException)) DesktopSupport.Record("operation", "OPERATION_FAILED");
#endif
        if(!(e is OperationCanceledException)) status.Text="Không thể hoàn tất: "+e.Message;
    }
    static string DateText(string value)
    {
        DateTimeOffset date;
        return DateTimeOffset.TryParse(value, CultureInfo.InvariantCulture, DateTimeStyles.AssumeUniversal, out date) ? date.ToLocalTime().ToString("dd/MM/yyyy HH:mm", CultureInfo.GetCultureInfo("vi-VN")) : value;
    }
    static string NumberText(string value)
    {
        decimal number;
        return Decimal.TryParse(value, NumberStyles.Float, CultureInfo.InvariantCulture, out number) ? number.ToString("0.###", CultureInfo.GetCultureInfo("vi-VN")) : value;
    }
    static string EditableNumber(string value)
    {
        decimal number;
        return Decimal.TryParse(value, NumberStyles.Float, CultureInfo.InvariantCulture, out number)
            ? number.ToString("0.###", CultureInfo.InvariantCulture) : value;
    }
    static bool SamePayload(string left, string right)
    {
        decimal a, b;
        return Decimal.TryParse(left, NumberStyles.AllowDecimalPoint, CultureInfo.InvariantCulture, out a) &&
            Decimal.TryParse(right, NumberStyles.AllowDecimalPoint, CultureInfo.InvariantCulture, out b) && a == b;
    }
    async System.Threading.Tasks.Task Refresh(string selected)
    {
        int generation = ++searchGeneration;
        string query = search.Text.Trim();
        try
        {
            var response = await Call("list", Args("query", query));
            if (generation != searchGeneration) return;
            loading = true;
            lots.Items.Clear();
            Row selection = null;
            foreach (object o in Items(V(response, "lots")))
            {
                var d = D(o);
                if (d == null) continue;
                string id = S(d, "id");
                var latest = D(V(d, "latest_run"));
                string summary = latest == null ? "Chưa tính" : (String.Equals(S(latest, "ok"), "True", StringComparison.OrdinalIgnoreCase) ? S(latest, "units") + "/" + S(latest, "target_units") + " kiện · " + NumberText(S(latest, "mass_kg")) + " kg" : "Lần tính gần nhất chưa thành công");
                var row = new Row
                {
                    Id = id, Label = S(d, "name") + "  ·  " + (id.Length > 8 ? id.Substring(0, 8) : id) + "\n" + DateText(S(d, "updated_utc")) + " · " + summary
                }
                ;
                lots.Items.Add(row);
                if (id == selected) selection = row;
            }
            if (selection != null) lots.SelectedItem = selection;
#if DESKTOP_D8
            loading = false;
            await UpdateLibraryEmptyState(query, lots.Items.Count, generation);
#endif
        }
        catch (Exception e)
        {
            if (generation == searchGeneration) ShowError(e);
        }
        finally
        {
            if (generation == searchGeneration) loading = false;
        }
    }
    void DisplayLot(Dictionary<string,object> lot)
    {
        current=lot;
        #if DESKTOP_D3
        LoadCargo(lot);
        #endif
        loading=true;
        try
        {
            string lotId = S(lot, "id");
            title.Text = lot == null ? "Chưa chọn lô" : S(lot,"name") + "  ·  " + (lotId.Length > 8 ? lotId.Substring(0,8) : lotId);
            draftName.Text=S(lot,"name");
            payload.Text=EditableNumber(S(lot,"payload"));
            runs.Items.Clear();
            runDetails.Items.Clear();
            foreach(object o in Items(V(lot,"runs")))
            {
                var r=D(o);
                if(r==null)continue;
                var id=S(r,"id");
#if DESKTOP_D10
                runs.Items.Add(new Row {Id=id,Label=DateText(S(r,"created_utc"))+"  ·  Phiên bản "+S(r,"revision")+"  ·  "+(id.Length>8?id.Substring(0,8):id)});
#else
                runs.Items.Add(new Row {Id=id,Label=DateText(S(r,"created_utc"))+"  ·  "+(String.Equals(S(r,"ok"),"True",StringComparison.OrdinalIgnoreCase)?"Thành công":"Chưa thành công")+"  ·  "+(id.Length>8?id.Substring(0,8):id)});
#endif
            }
            draftState.Text=lot==null?"":"Bản nháp: "+S(lot,"preset")+" · phiên bản "+S(lot,"draft_revision");
            result.Text="Chọn một lần tính để xem lại.";
        }
        finally
        {
            loading=false;
            SetEnabled();
        }
    }
    async void Create(object sender,RoutedEventArgs e)
    {
        if(busy)return;
#if DESKTOP_D8
        if(!await ConfirmDraftNavigation()) return;
#endif
        busy=true;
        SetEnabled();
        try
        {
            var r=await Call("create",Args("name",newName.Text.Trim(),"payload","1000"));
            DisplayLot(D(V(r,"lot")));
            await Refresh(S(current,"id"));
            status.Text="Đã tạo lô và lưu trên máy.";
#if DESKTOP_D8
            ShowEditor();
#endif
        }
        catch(Exception ex)
        {
            ShowError(ex);
        }
        finally
        {
            busy=false;
            SetEnabled();
        }
    }
#if DESKTOP_D8
    void Select(object sender,SelectionChangedEventArgs e) { }
#else
    async void Select(object sender,SelectionChangedEventArgs e)
    {
        if(loading||busy)return;
        var row=lots.SelectedItem as Row;
        if(row==null)return;
        busy=true;
        SetEnabled();
        try
        {
            var r=await Call("open",Args("id",row.Id));
            DisplayLot(D(V(r,"lot")));
            status.Text="Đã mở lô.";
        }
        catch(Exception ex)
        {
            ShowError(ex);
        }
        finally
        {
            busy=false;
            SetEnabled();
        }
    }
#endif
    async void Save(object sender,RoutedEventArgs e)
    {
        if(current==null||busy)return;
        busy=true;
        SetEnabled();
        try
        {
            var r=await Call("save",Args("id",S(current,"id"),"expected_revision",V(current,"revision"),"name",draftName.Text.Trim(),"payload",payload.Text.Trim()));
            DisplayLot(D(V(r,"lot")));
            await Refresh(S(current,"id"));
            status.Text="Đã lưu bản nháp.";
        }
        catch(Exception ex)
        {
            ShowError(ex);
        }
        finally
        {
            busy=false;
            SetEnabled();
        }
    }
    async void Clone(object sender,RoutedEventArgs e)
    {
        if(current==null||busy)return;
#if DESKTOP_D8
        if(!await ConfirmDraftNavigation()) return;
#endif
        busy=true;
        SetEnabled();
        try
        {
            var r=await Call("clone",Args("id",S(current,"id"),"expected_revision",V(current,"revision"),"name",draftName.Text.Trim()));
            DisplayLot(D(V(r,"lot")));
            await Refresh(S(current,"id"));
            status.Text="Đã nhân bản. Lô mới có lịch sử riêng.";
        }
        catch(Exception ex)
        {
            ShowError(ex);
        }
        finally
        {
            busy=false;
            SetEnabled();
        }
    }
    async void Solve(object sender,RoutedEventArgs e)
    {
        if(current==null||busy)return;
        busy=true;
        SetEnabled();
#if DESKTOP_D4
        string requestId=null; bool reconcileCancellation=false;
#endif
        try
        {
            if(draftName.Text.Trim()!=S(current,"name")||!SamePayload(payload.Text.Trim(),S(current,"payload")))
            {
                status.Text="Hãy lưu bản nháp trước khi tính.";
                return;
            }
            result.Text="Đang tính phương án…";
#if DESKTOP_D4
            requestId=Guid.NewGuid().ToString("N");
            solveCancellation=CancellationTokenSource.CreateLinkedTokenSource(cancellation.Token); cancelSolve.IsEnabled=true;
            var r=await D2Bridge.CallAsync("solve",Args("id",S(current,"id"),"expected_revision",V(current,"revision"),"request_id",requestId),solveCancellation.Token);
            if(r==null || !String.Equals(S(r,"ok"),"True",StringComparison.OrdinalIgnoreCase)) throw new Exception(r==null?"Không nhận được phản hồi.":S(r,"error"));
#else
            var r=await Call("solve",Args("id",S(current,"id"),"expected_revision",V(current,"revision"),"request_id",Guid.NewGuid().ToString("N")));
#endif
            var run=D(V(r,"run"));
            DisplayLot(D(V(r,"lot")));
            await Refresh(S(current,"id"));
            if(run!=null)
            {
                var detail = await Call("run", Args("id", S(current,"id"), "run_id", S(run,"id")));
                run = D(V(detail,"run"));
                loading=true;
                foreach (Row row in runs.Items) if (row.Id == S(run,"id"))
                {
                    runs.SelectedItem=row;
                    break;
                }
                loading=false;
                ShowRun(run);
#if DESKTOP_D4
                OpenResults(S(current,"id"), S(run,"id"));
#endif
            }
            status.Text=run!=null&&String.Equals(S(run,"ok"),"True",StringComparison.OrdinalIgnoreCase)?"Đã lưu lần tính.":"Lần tính chưa thành công. Kết quả trước vẫn được giữ.";
        }
#if DESKTOP_D4
        catch(OperationCanceledException)
        {
            if(!cancellation.IsCancellationRequested && requestId!=null) reconcileCancellation=true;
        }
#endif
        catch(Exception ex)
        {
            ShowError(ex);
        }
        finally
        {
#if DESKTOP_D4
            cancelSolve.IsEnabled=false;
            if(solveCancellation!=null) { solveCancellation.Dispose(); solveCancellation=null; }
#endif
#if DESKTOP_D4
            if(!reconcileCancellation) { busy=false; SetEnabled(); }
#else
            busy=false; SetEnabled();
#endif
        }
#if DESKTOP_D4
        if(reconcileCancellation) { try { await CheckCanceledSolve(S(current,"id"),requestId); } finally { busy=false; SetEnabled(); } }
#endif
    }
    async void SelectRun(object sender,SelectionChangedEventArgs e)
    {
        if(loading||busy||current==null)return;
        var row=runs.SelectedItem as Row;
        if(row==null)return;
        busy=true;
        SetEnabled();
        try
        {
            var r=await Call("run",Args("id",S(current,"id"),"run_id",row.Id));
            ShowRun(D(V(r,"run")));
        }
        catch(Exception ex)
        {
            ShowError(ex);
        }
        finally
        {
            busy=false;
            SetEnabled();
        }
    }
    void ShowRun(Dictionary<string,object> run)
    {
        if(run==null)
        {
            result.Text="Không tìm thấy lần tính.";
            return;
        }
        bool ok=String.Equals(S(run,"ok"),"True",StringComparison.OrdinalIgnoreCase);
        draftState.Text="Bản nháp "+(S(run,"revision")==S(current,"draft_revision")?"khớp":"đã thay đổi so với")+" lần tính đang xem.";
        result.Text = (ok ? S(run,"units") + "/" + S(run,"target_units") + " kiện đã xếp  ·  " + NumberText(S(run,"mass_kg")) + " kg"
            : "Chưa có phương án hợp lệ: " + S(run,"reason")) + "\nĐầu vào: " + S(run,"preset") +
            " · tải " + NumberText(S(run,"payload")) + " kg\nMã lần tính: " + S(run,"id");
        ShowDetails(run);

    }
    static string Coordinates(object value)
    {
        var parts = new List<string>();
        foreach (object item in Items(value)) parts.Add(Convert.ToString(item, CultureInfo.InvariantCulture));
        return parts.Count == 0 ? "—" : String.Join(" × ", parts.ToArray());
    }
    void ShowDetails(Dictionary<string,object> run)
    {
        runDetails.Items.Clear();
        var job = D(V(run, "job"));
        var output = D(V(run, "result"));
        var bundle = D(V(output, "bundle"));
        var plan = D(V(bundle, "plan"));
        var types = new Dictionary<string,Dictionary<string,object>>();
        var placements = new Dictionary<string,Dictionary<string,object>>();
        foreach (object item in Items(V(job, "cargo_types")))
        {
            var type = D(item);
            if (type != null) types[S(type, "cargo_type_id")] = type;
        }
        foreach (object item in Items(V(plan, "placements")))
        {
            var placement = D(item);
            if (placement != null) placements[S(placement, "uid")] = placement;
        }
        foreach (object item in Items(V(job, "cargo_units")))
        {
            var unit = D(item);
            if (unit == null) continue;
            Dictionary<string,object> type, placement;
            types.TryGetValue(S(unit, "cargo_type_id"), out type);
            placements.TryGetValue(S(unit, "uid"), out placement);
            object dimensions = V(placement, "body_size_mm") ?? V(type, "measured_outer_mm") ?? V(type, "nominal_mm");
            var text = new TextBlock { TextWrapping = TextWrapping.Wrap, Margin = new Thickness(3),
                Text = "SKU: " + S(type, "sku") + "   ·   Mã kiện: " + S(unit, "uid") +
                    "\nKích thước (mm): " + Coordinates(dimensions) + "   ·   Tọa độ X/Y/Z (mm): " +
                    (placement == null ? "Chưa xếp" : Coordinates(V(placement, "body_origin_mm"))) };
            runDetails.Items.Add(text);
        }
        if (runDetails.Items.Count == 0) runDetails.Items.Add("Không có chi tiết kiện trong lần tính này.");
    }
    void Browse(object sender,RoutedEventArgs e)
    {
        using(var d=new System.Windows.Forms.FolderBrowserDialog())
        {
            d.Description="Chọn thư mục hồ sơ để đọc";
            if(d.ShowDialog()==System.Windows.Forms.DialogResult.OK)importPath.Text=d.SelectedPath;
        }
    }
    async void ImportD1(object sender,RoutedEventArgs e)
    {
        await Import("import_d1");
    }
    async void ImportLegacy(object sender,RoutedEventArgs e)
    {
        await Import("import_legacy");
    }
    async System.Threading.Tasks.Task Import(string action)
    {
        if(busy)return;
        busy=true;
        SetEnabled();
        try
        {
            var args=Args();
            if(importPath.Text.Trim().Length>0)args["path"]=importPath.Text.Trim();
            if(action=="import_legacy" && !args.ContainsKey("path"))
            {
                report.Text="Vui lòng chọn thư mục hồ sơ cũ.";
                return;
            }
            var r=await Call(action,args);
            var rep=D(V(r,"report"));
            var b=new StringBuilder();
            b.Append("Đã nhập: ").Append(S(rep,"imported")).Append(" · Bỏ qua: ").Append(S(rep,"skipped")).Append(" · Xung đột: ").Append(S(rep,"conflicts"));
            foreach(object o in Items(V(rep,"files")))
            {
                var f=D(o);
                if(f!=null)b.Append("\n").Append(S(f,"file")).Append(": ").Append(S(f,"status")).Append(" ").Append(S(f,"message"));
            }
            report.Text=b.ToString();
            await Refresh(current==null?null:S(current,"id"));
            status.Text="Đã kiểm tra hồ sơ; nguồn được giữ nguyên.";
        }
        catch(Exception ex)
        {
            ShowError(ex);
        }
        finally
        {
            busy=false;
            SetEnabled();
        }
    }
}
