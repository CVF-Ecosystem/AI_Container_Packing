using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Threading;
using System.Windows;
using System.Windows.Automation;
using System.Windows.Controls;
using System.Windows.Data;
using System.Windows.Media;
using System.Windows.Shapes;

public partial class MainWindow
{
    CancellationTokenSource solveCancellation;
    Button cancelSolve = new Button();
    void AddD4Controls(Panel p)
    {
        Setup(cancelSolve,"Dừng tính","CancelSolve",false);
        cancelSolve.IsEnabled=false;
        cancelSolve.Click += delegate { if(solveCancellation!=null) { cancelSolve.IsEnabled=false; status.Text="Đang dừng tính…"; solveCancellation.Cancel(); } };
        p.Children.Add(cancelSolve);
        var show=new Button(); Setup(show,"Xem kết quả đã chọn","OpenResults",false);
        show.Click += delegate { var row=runs.SelectedItem as Row; if(current!=null && row!=null) OpenResults(S(current,"id"),row.Id); else status.Text="Chọn một lần tính trong lịch sử."; };
        p.Children.Add(show);
    }
    async System.Threading.Tasks.Task CheckCanceledSolve(string lotId,string requestId)
    {
        try {
            var saved=await Call("run",Args("id",lotId,"run_id","PACK-"+requestId));
            var done=D(V(saved,"run"));
            var opened=await Call("open",Args("id",lotId)); DisplayLot(D(V(opened,"lot"))); await Refresh(lotId);
            foreach(Row row in runs.Items) if(row.Id==S(done,"id")) { loading=true; runs.SelectedItem=row; loading=false; break; }
            ShowRun(done); status.Text="Lần tính đã hoàn tất trước khi dừng."; OpenResults(lotId,S(done,"id"));
        } catch(Exception ex) {
            if(ex.Message.Contains("Không tìm thấy lần tính đã chọn")) { status.Text="Đã dừng lần tính; bản nháp và lịch sử trước được giữ."; result.Text="Đã dừng lần tính. Không có phương án mới."; }
            else status.Text="Đã yêu cầu dừng; chưa xác định được kết quả: "+ex.Message;
        }
    }
    void OpenResults(string lotId,string runId)
    {
        var choices=new List<KeyValuePair<string,string>>();
        foreach(Row row in runs.Items) choices.Add(new KeyValuePair<string,string>(row.Id,row.Label));
#if DESKTOP_D7
        var previous=Content;
#if DESKTOP_D8
        bool draftDirty=DraftIsDirty();
#else
        bool draftDirty=cargoDirty || draftName.Text.Trim()!=S(current,"name") ||
            !SamePayload(payload.Text.Trim(),S(current,"payload"));
#endif
        var workspace=new D7ResultWorkspace(lotId,S(current,"name"),runId,choices,S(current,"draft_revision"),draftDirty);
#if DESKTOP_D10
        ComparisonWorkspace comparison=null;
        EventHandler cleanup=null;
        cleanup=delegate { if(comparison!=null)comparison.Dispose(); workspace.Dispose(); Closed-=cleanup; };
        Closed+=cleanup;
        workspace.Back += delegate { cleanup(this,EventArgs.Empty); Content=previous; };
        workspace.CompareRequested += delegate {
            comparison=new ComparisonWorkspace(lotId, S(current,"name"), runId, choices);
            comparison.Back += delegate { comparison.Dispose(); comparison=null; Content=workspace;
#if DESKTOP_D11
                workspace.RestoreComparisonFocus();
#endif
            };
            Content=comparison;
        };
#else
        workspace.Back += delegate { workspace.Dispose(); Content=previous; };
#endif
        Content=workspace;
#else
        var window=new ResultWindow(lotId,S(current,"name"),runId,choices); window.Owner=this; window.Show();
#endif
    }
}

public class ResultWindow : Window
{
    readonly string lot, first;
    readonly List<KeyValuePair<string,string>> choices;
    readonly StackPanel columns=new StackPanel { Orientation=Orientation.Horizontal };
    ScrollViewer paneScroll;
    readonly ComboBox compare=new ComboBox { Width=350, DisplayMemberPath="Value" };
    readonly TextBlock notice=new TextBlock { TextWrapping=TextWrapping.Wrap, Margin=new Thickness(4) };
    readonly CancellationTokenSource cancel=new CancellationTokenSource();
    Dictionary<string,object> a,b;
    int generation;
    static object V(Dictionary<string,object> d,string k) { object x; return d!=null && d.TryGetValue(k,out x)?x:null; }
    static string S(Dictionary<string,object> d,string k) { var x=V(d,k); return x==null?"":Convert.ToString(x,CultureInfo.InvariantCulture); }
    static Dictionary<string,object> D(object x) { return x as Dictionary<string,object>; }
    static IEnumerable<object> List(object x) { var e=x as System.Collections.IEnumerable; return e==null?Enumerable.Empty<object>():e.Cast<object>(); }
    static bool Yes(Dictionary<string,object> d,string k) { return String.Equals(S(d,k),"true",StringComparison.OrdinalIgnoreCase); }
    static string Val(Dictionary<string,object> d,string k) { if(V(d,k)==null)return "Không có"; decimal number; string raw=S(d,k); return Decimal.TryParse(raw,NumberStyles.Float,CultureInfo.InvariantCulture,out number)?number.ToString("0.###",CultureInfo.GetCultureInfo("vi-VN")):raw; }
    static string Vec(object x) { return x==null?"—":String.Join(" × ",List(x).Select(v=>Convert.ToString(v,CultureInfo.InvariantCulture)).ToArray()); }
    static string State(string state) {
        switch(state.ToUpperInvariant()) {
            case "COMPLETED": return "Hoàn tất"; case "PARTIAL": return "Một phần";
            case "TIMEOUT": return "Hết thời gian"; case "CANCELED": return "Đã dừng";
            case "FAILED": return "Chưa thành công"; case "ERROR": return "Có lỗi";
            default: return state.Length==0?"Chưa rõ":state;
        }
    }
    static double[] VecNum(object x) { return List(x).Select(v=>Convert.ToDouble(v,CultureInfo.InvariantCulture)).ToArray(); }
    static void Id(DependencyObject o,string id) { AutomationProperties.SetAutomationId(o,id); }
    public ResultWindow(string lotId,string lotName,string runId,List<KeyValuePair<string,string>> history)
    {
        lot=lotId; first=runId; choices=history; Title="Kết quả xếp hàng"; Width=620; Height=780; MinWidth=800; MinHeight=530; WindowStartupLocation=WindowStartupLocation.CenterOwner;
        var root=new DockPanel { Margin=new Thickness(10) }; Content=root;
        var head=new StackPanel(); DockPanel.SetDock(head,Dock.Top); root.Children.Add(head);
        head.Children.Add(new TextBlock { Text="Kết quả · "+lotName, ToolTip="Mã lô: "+lot, FontSize=19,FontWeight=FontWeights.SemiBold, Margin=new Thickness(0,0,0,4) });
        var select=new StackPanel { Orientation=Orientation.Horizontal,Margin=new Thickness(0,5,0,5) }; head.Children.Add(select);
        select.Children.Add(new TextBlock { Text="So sánh với lần tính cùng lô: ",VerticalAlignment=VerticalAlignment.Center });
        Id(compare,"CompareRun"); compare.Items.Add(new KeyValuePair<string,string>("","Không so sánh"));
        foreach(var choice in choices) if(choice.Key!=first) compare.Items.Add(choice);
        compare.SelectedIndex=0; compare.SelectionChanged+=async delegate { await LoadComparison(); }; select.Children.Add(compare);
        Id(notice,"ComparisonSummary"); head.Children.Add(new ScrollViewer { MaxHeight=110,VerticalScrollBarVisibility=ScrollBarVisibility.Auto,Content=notice });
        paneScroll=new ScrollViewer { HorizontalScrollBarVisibility=ScrollBarVisibility.Auto, VerticalScrollBarVisibility=ScrollBarVisibility.Auto, Content=columns }; root.Children.Add(paneScroll); paneScroll.SizeChanged+=delegate { ResizeSides(); };
        Closed+=delegate { cancel.Cancel(); cancel.Dispose(); }; Loaded+=async delegate { await LoadFirst(); };
    }
    async System.Threading.Tasks.Task<Dictionary<string,object>> Inspect(string id)
    {
        var response=await D2Bridge.CallAsync("inspect_result",new Dictionary<string,object>{{"id",lot},{"run_id",id}},cancel.Token);
        if(response==null || !Yes(response,"ok")) throw new Exception(response==null?"Không nhận được kết quả.":S(response,"error"));
        return D(V(response,"view"));
    }
    async System.Threading.Tasks.Task LoadFirst() { try { a=await Inspect(first); Render(); } catch(OperationCanceledException) {} catch(Exception ex) { notice.Text="Không thể mở kết quả: "+ex.Message; } }
    async System.Threading.Tasks.Task LoadComparison()
    {
        int g=++generation; b=null; Render(); var item=compare.SelectedItem;
        if(!(item is KeyValuePair<string,string>))return;
        string id=((KeyValuePair<string,string>)item).Key; if(id=="")return;
        try { var loaded=await Inspect(id); if(g==generation) { b=loaded; Render(); } } catch(OperationCanceledException) {} catch(Exception ex) { if(g==generation)notice.Text="Không thể so sánh: "+ex.Message; }
    }
    void ResizeSides() {
        if(paneScroll==null)return; int n=columns.Children.Count; if(n==0)return;
        double width=Math.Max(555,(paneScroll.ActualWidth-20)/n-6);
        foreach(UIElement child in columns.Children) { var side=child as ResultSide; if(side!=null)side.Width=width; }
    }
    void Render()
    {
        columns.Children.Clear(); if(a==null)return; Width=b==null?620:1190;
        columns.Children.Add(new ResultSide(a,lot,"A",cancel.Token));
        if(b!=null) columns.Children.Add(new ResultSide(b,lot,"B",cancel.Token));
        ResizeSides();
        if(b==null) { notice.Text="Chọn lần tính thứ hai để so sánh trong cùng lô."; return; }
        var ar=List(V(a,"rows")).Select(D).Where(x=>x!=null).ToDictionary(x=>S(x,"uid"));
        var br=List(V(b,"rows")).Select(D).Where(x=>x!=null).ToDictionary(x=>S(x,"uid"));
        var changes=new List<string>();
        foreach(string uid in ar.Keys.Union(br.Keys).OrderBy(x=>x)) {
            Dictionary<string,object> x,y; ar.TryGetValue(uid,out x); br.TryGetValue(uid,out y);
            if(x==null || y==null) changes.Add(uid+": chỉ có ở "+(x==null?"B":"A"));
            else if(S(x,"sku")!=S(y,"sku") || S(x,"lot")!=S(y,"lot") || Vec(V(x,"input_size"))!=Vec(V(y,"input_size")) || Vec(V(x,"origin"))!=Vec(V(y,"origin")) || Vec(V(x,"size"))!=Vec(V(y,"size")) || S(x,"placed")!=S(y,"placed"))
                changes.Add(uid+": SKU/lô "+S(x,"sku")+"/"+S(x,"lot")+" → "+S(y,"sku")+"/"+S(y,"lot")+"; kích thước "+Vec(V(x,"input_size"))+" → "+Vec(V(y,"input_size"))+"; vị trí "+Vec(V(x,"origin"))+" → "+Vec(V(y,"origin"))+"; xếp "+S(x,"placed")+" → "+S(y,"placed"));
        }
        notice.Text="Mã kiện trùng được ghép theo mã lưu, không xác nhận cùng kiện vật lý.\nA → B: container "+S(a,"container_id")+" → "+S(b,"container_id")+"; tải "+Val(a,"payload_kg")+" → "+Val(b,"payload_kg")+" kg; đã xếp "+Val(a,"placed")+" → "+Val(b,"placed")+"; tải còn "+Val(a,"remaining_kg")+" → "+Val(b,"remaining_kg")+" kg.\n"+(changes.Count==0?"Không thấy thay đổi theo mã kiện.":String.Join("\n",changes.ToArray()));
    }
    public class ResultSide : Border
    {
        readonly Dictionary<string,object> view; readonly string lot,side; readonly CancellationToken token;
        readonly DataGrid grid=new DataGrid(); readonly Canvas canvas=new Canvas(); readonly ComboBox projection=new ComboBox(); readonly Slider zoom=new Slider(); readonly TextBlock message=new TextBlock();
        readonly List<Part> rows=new List<Part>(); bool choosing;
        public class Part { public string uid {get;set;} public string sku {get;set;} public string required {get;set;} public string state {get;set;} public string reason {get;set;} public string input {get;set;} public string pos {get;set;} public string size {get;set;} public Dictionary<string,object> source; }
        public ResultSide(Dictionary<string,object> v,string l,string s,CancellationToken t)
        {
            view=v; lot=l; side=s; token=t; Width=555; Margin=new Thickness(3); Padding=new Thickness(8); BorderBrush=Brushes.LightGray; BorderThickness=new Thickness(1);
            var root=new StackPanel(); Child=root;
            root.Children.Add(new TextBlock { Text=(s=="A"?"A · Đang xem: ":"B · So sánh với: ")+S(v,"id")+"  ·  Phiên bản đầu vào: "+Val(v,"revision"), FontWeight=FontWeights.SemiBold,TextWrapping=TextWrapping.Wrap });
            var summary=new TextBlock { Text="Trạng thái: "+State(S(v,"state"))+"  "+S(v,"reason")+"\nĐã xếp/tổng: "+Val(v,"placed")+"/"+Val(v,"total")+"  ·  Kiện bắt buộc ngoài: "+Val(v,"required_outside")+(List(V(v,"required_outside_uids")).Any()?" ("+Vec(V(v,"required_outside_uids"))+")":"")+"\nTải đã xếp: "+Val(v,"mass_kg")+" kg  ·  Tải còn: "+Val(v,"remaining_kg")+" kg",TextWrapping=TextWrapping.Wrap,Margin=new Thickness(0,5,0,5) };
            Id(summary,"ResultSummary"+s); summary.FontSize=14; root.Children.Add(summary);
            root.Children.Add(new TextBlock { Text="Container "+S(v,"container_id")+" · Dài × rộng × cao (mm): "+Vec(V(v,"container")), Foreground=Brushes.DarkSlateGray, Margin=new Thickness(0,0,0,5) });
            var controls=new StackPanel { Orientation=Orientation.Horizontal }; root.Children.Add(controls);
            projection.Items.Add("Nhìn từ trên (X/Y)"); projection.Items.Add("Nhìn từ cửa (Y/Z)"); projection.SelectedIndex=0; Id(projection,"Projection"+s); projection.SelectionChanged+=delegate { Draw(); }; controls.Children.Add(projection);
            controls.Children.Add(new TextBlock {Text="  Phóng to ",VerticalAlignment=VerticalAlignment.Center}); zoom.Minimum=1;zoom.Maximum=3;zoom.Value=1;zoom.Width=110; Id(zoom,"Zoom"+s); zoom.ValueChanged+=delegate {Draw();}; controls.Children.Add(zoom);
            var export=new Button { Content="Xuất Excel",Margin=new Thickness(8,0,0,0),IsEnabled=Yes(v,"validated") }; Id(export,"ExportResult"+s); export.Click+=async delegate { await Export(); }; controls.Children.Add(export);
            var scroller=new ScrollViewer { Height=245,HorizontalScrollBarVisibility=ScrollBarVisibility.Auto,VerticalScrollBarVisibility=ScrollBarVisibility.Auto,Content=canvas,Margin=new Thickness(0,5,0,0) }; Id(canvas,"Diagram"+s); root.Children.Add(scroller);
            root.Children.Add(new TextBlock { Text="Sơ đồ theo tọa độ mô hình; không chứng nhận đường đưa hàng vào hoặc chằng buộc an toàn.",TextWrapping=TextWrapping.Wrap,Foreground=Brushes.DarkSlateGray,FontSize=11 });
            grid.AutoGenerateColumns=false;grid.IsReadOnly=true;grid.CanUserAddRows=false;grid.SelectionMode=DataGridSelectionMode.Single;grid.Height=210;Id(grid,"ResultTable"+s);
            foreach(var spec in new[]{"uid|Mã kiện","sku|SKU","required|Bắt buộc","state|Trạng thái","reason|Lý do","input|Kích thước vào","pos|Tọa độ","size|Kích thước xếp"}) { var pair=spec.Split('|');grid.Columns.Add(new DataGridTextColumn {Header=pair[1],Binding=new Binding(pair[0])}); }
            foreach(var o in List(V(v,"rows"))) {var d=D(o);if(d==null)continue; rows.Add(new Part {uid=S(d,"uid"),sku=S(d,"sku"),required=Yes(d,"required")?"Có":"Không",state=V(d,"placed")==null?"Chưa xác định":Yes(d,"placed")?"Đã xếp":"Ngoài",reason=S(d,"reason"),input=Vec(V(d,"input_size")),pos=Vec(V(d,"origin")),size=Vec(V(d,"size")),source=d});}
            grid.ItemsSource=rows;grid.SelectionChanged+=delegate { var item=grid.SelectedItem as Part; AutomationProperties.SetName(grid,item==null?"Bảng kiện, chưa chọn":"Bảng kiện, đang chọn "+item.uid); if(!choosing)Draw(); }; root.Children.Add(grid);
            Id(message,"ResultMessage"+s);message.TextWrapping=TextWrapping.Wrap;root.Children.Add(message); Draw();
        }
        void Draw()
        {
            canvas.Children.Clear(); if(!Yes(view,"validated")){canvas.Width=500;canvas.Height=200;message.Text="Không có phương án đã kiểm tra để vẽ hoặc xuất.";return;}
            var dims=VecNum(V(view,"container"));if(dims.Length!=3)return;
            int h=projection.SelectedIndex==1?1:0, vert=projection.SelectedIndex==1?2:1;
            double z=zoom.Value, scale=Math.Min(490.0/dims[h],210.0/dims[vert])*z; canvas.Width=dims[h]*scale+2;canvas.Height=dims[vert]*scale+2;
            canvas.Background=Brushes.White; var selected=grid.SelectedItem as Part;
            var outline=new Rectangle { Width=dims[h]*scale,Height=dims[vert]*scale,Stroke=Brushes.Black,StrokeThickness=2,IsHitTestVisible=false }; canvas.Children.Add(outline); Panel.SetZIndex(outline,1000);
            foreach(var p in rows.Where(x=>Yes(x.source,"placed"))) {
                var origin=VecNum(V(p.source,"origin"));var size=VecNum(V(p.source,"size"));if(origin.Length!=3||size.Length!=3)continue;
                int hash=0; foreach(char c in p.sku) hash=unchecked(hash*31+c); var palette=new[]{Colors.CadetBlue,Colors.SteelBlue,Colors.MediumSeaGreen,Colors.MediumPurple,Colors.Peru,Colors.DarkCyan}; var fill=new SolidColorBrush(palette[(hash & 0x7fffffff)%palette.Length]);
                var box=new Button {Width=Math.Max(1,size[h]*scale),Height=Math.Max(1,size[vert]*scale),Background=selected==p?Brushes.Orange:fill,Opacity=.8,BorderBrush=selected==p?Brushes.Red:Brushes.DarkSlateGray,BorderThickness=new Thickness(selected==p?3:1),Padding=new Thickness(0),ToolTip=p.uid}; Id(box,"Shape"+side+"_"+p.uid); AutomationProperties.SetName(box,"Kiện "+p.uid);
                Canvas.SetLeft(box,origin[h]*scale);Canvas.SetTop(box,projection.SelectedIndex==1?(dims[vert]-origin[vert]-size[vert])*scale:origin[vert]*scale);canvas.Children.Add(box); Panel.SetZIndex(box,selected==p?999:1);
                box.Click+=delegate {choosing=true;grid.SelectedItem=p;grid.ScrollIntoView(p);choosing=false;Draw();};
            }
            message.Text=selected==null?"Chọn một kiện trong bảng hoặc sơ đồ.":selected.uid+": "+selected.state+(selected.reason.Length>0?" · "+selected.reason:"");
        }
        async System.Threading.Tasks.Task Export()
        {
            var dialog=new Microsoft.Win32.SaveFileDialog { Filter="Excel workbook (*.xlsx)|*.xlsx",FileName="ket-qua-"+side+".xlsx" }; if(dialog.ShowDialog()!=true)return;
            try {var r=await D2Bridge.CallAsync("export_result",new Dictionary<string,object>{{"id",lot},{"run_id",S(view,"id")}},token);if(!Yes(r,"ok"))throw new Exception(S(r,"error"));byte[] bytes=Convert.FromBase64String(S(r,"xlsx"));
                string temporary=System.IO.Path.Combine(System.IO.Path.GetDirectoryName(dialog.FileName),"."+Guid.NewGuid().ToString("N")+".tmp");
                try { File.WriteAllBytes(temporary,bytes); if(File.Exists(dialog.FileName)) File.Replace(temporary,dialog.FileName,null); else File.Move(temporary,dialog.FileName); }
                finally { if(File.Exists(temporary)) File.Delete(temporary); }
                message.Text="Đã lưu bảng Excel: "+dialog.FileName;} catch(OperationCanceledException){} catch(Exception ex){message.Text="Không thể xuất: "+ex.Message;}
        }
    }
}
