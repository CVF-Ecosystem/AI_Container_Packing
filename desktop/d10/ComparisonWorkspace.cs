#if DESKTOP_D10
using System;
using System.Collections;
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

public sealed class ComparisonWorkspace : UserControl, IDisposable
{
    readonly string lot; readonly CancellationTokenSource cancel=new CancellationTokenSource();
    readonly ComboBox aSelect=new ComboBox(), bSelect=new ComboBox(), projection=new ComboBox(); readonly Slider zoom=new Slider();
    readonly Grid sides=new Grid(); readonly StackPanel[] panels={new StackPanel(),new StackPanel()}; readonly TextBlock[] summaries={new TextBlock(),new TextBlock()};
    readonly DataGrid[] tables={new DataGrid(),new DataGrid()}; readonly Canvas[] drawings={new Canvas(),new Canvas()}; readonly Button[] exports={new Button(),new Button()};
    readonly TextBlock diff=new TextBlock(), hint=new TextBlock(); readonly Button narrowA=new Button(),narrowB=new Button();
    readonly Dictionary<string,object>[] views=new Dictionary<string,object>[2]; readonly int[] generations=new int[2];
    bool choosing, initializing=true,disposed; int shown; string selectedUid="";
    public event EventHandler Back;
    static object V(Dictionary<string,object> d,string k) { object x; return d!=null && d.TryGetValue(k,out x)?x:null; }
    static string S(Dictionary<string,object> d,string k) { var x=V(d,k);return x==null?"":Convert.ToString(x,CultureInfo.InvariantCulture); }
    static Dictionary<string,object> D(object x) {return x as Dictionary<string,object>;}
    static IEnumerable<object> L(object x) { var e=x as IEnumerable;return e==null?Enumerable.Empty<object>():e.Cast<object>(); }
    static bool Yes(Dictionary<string,object> d,string k) {return String.Equals(S(d,k),"true",StringComparison.OrdinalIgnoreCase);}
    static string Vec(object x) {return x==null?"—":String.Join(" × ",L(x).Select(v=>Convert.ToString(v,CultureInfo.InvariantCulture)).ToArray());}
    static double[] Num(object x) {return L(x).Select(v=>Convert.ToDouble(v,CultureInfo.InvariantCulture)).ToArray();}
    static void Id(DependencyObject o,string s) { AutomationProperties.SetAutomationId(o,s); }
    static TextBlock Txt(string s) {return new TextBlock {Text=s,TextWrapping=TextWrapping.Wrap,Margin=new Thickness(3)};}
    static Button Btn(string label,string id) {var b=new Button {Content=label,Padding=new Thickness(8,4,8,4),Margin=new Thickness(3)};Id(b,id);return b;}
    static string RunState(string state)
    {
        switch(state.ToUpperInvariant()) {
            case "COMPLETED": return "Hoàn tất";
            case "PARTIAL": return "Một phần";
            case "TIMEOUT": return "Hết thời gian";
            case "CANCELED": return "Đã dừng";
            case "FAILED": return "Chưa thành công";
            case "ERROR": return "Có lỗi";
            default: return "Chưa rõ";
        }
    }
    static string Status(Dictionary<string,object> view,Dictionary<string,object> row) {if(row==null)return "Không có kiện trong lần này";if(!Yes(view,"validated") || V(row,"placed")==null)return "Chưa có phương án";return Yes(row,"placed")?"Đã xếp":"Còn ngoài";}
    public class Item {public string uid {get;set;} public string sku {get;set;} public string state {get;set;} public string reason {get;set;} public string position {get;set;} public string size {get;set;} public Dictionary<string,object> source;}
    public ComparisonWorkspace(string lotId,string lotName,string initial,List<KeyValuePair<string,string>> choices)
    {
#if DESKTOP_D11
        if (SystemParameters.HighContrast)
        {
            SetResourceReference(BackgroundProperty, SystemColors.WindowBrushKey);
            SetResourceReference(ForegroundProperty, SystemColors.WindowTextBrushKey);
        }
#endif
        lot=lotId; var root=new DockPanel {Margin=new Thickness(8)}; Content=root;
#if DESKTOP_D11
        if (SystemParameters.HighContrast) root.SetResourceReference(Panel.BackgroundProperty, SystemColors.WindowBrushKey);
#endif
        var head=new StackPanel(); DockPanel.SetDock(head,Dock.Top);root.Children.Add(head);
        var nav=new WrapPanel();head.Children.Add(nav);var back=Btn("← Quay lại phương án","CompareBack");back.Click+=delegate {if(Back!=null)Back(this,EventArgs.Empty);};nav.Children.Add(back);nav.Children.Add(Txt("So sánh · "+lotName));
        nav.Children.Add(Txt("Lần A"));SetupSelect(aSelect,"CompareRunA",choices);nav.Children.Add(aSelect);nav.Children.Add(Txt("Lần B"));SetupSelect(bSelect,"CompareRunB",choices);nav.Children.Add(bSelect);
        int first=choices.FindIndex(x=>x.Key==initial); if(first<0)throw new ArgumentException("Không tìm thấy lần tính ban đầu.");
        aSelect.SelectedIndex=first; bSelect.SelectedIndex=choices.Count>1?(first==0?1:0):-1;
        aSelect.SelectionChanged+=async delegate {if(!initializing)await LoadSide(0);};bSelect.SelectionChanged+=async delegate {if(!initializing)await LoadSide(1);};
        var controls=new WrapPanel();head.Children.Add(controls);controls.Children.Add(Txt("Hướng nhìn chung"));projection.Items.Add("Từ trên (X/Y)");projection.Items.Add("Từ cửa (Y/Z)");projection.SelectedIndex=0;Id(projection,"CompareProjection");controls.Children.Add(projection);projection.SelectionChanged+=delegate {Draw(0);Draw(1);};
        controls.Children.Add(Txt("Phóng to chung"));zoom.Minimum=1;zoom.Maximum=3;zoom.Value=1;zoom.Width=100;Id(zoom,"CompareZoom");controls.Children.Add(zoom);zoom.ValueChanged+=delegate {Draw(0);Draw(1);};
        narrowA.Content="Xem A";Id(narrowA,"CompareNarrowA");narrowA.Margin=new Thickness(3);narrowA.Click+=delegate {shown=0;ResizeLayout();};controls.Children.Add(narrowA);
        narrowB.Content="Xem B";Id(narrowB,"CompareNarrowB");narrowB.Margin=new Thickness(3);narrowB.Click+=delegate {shown=1;ResizeLayout();};controls.Children.Add(narrowB);
        hint.Text="Cửa tại X = 0; +X vào trong. Hai sơ đồ dùng chung hướng và độ phóng. Đường đưa hàng và chằng buộc chưa được kiểm chứng.";hint.TextWrapping=TextWrapping.Wrap;head.Children.Add(hint);
        Id(diff,"CompareDiff");diff.TextWrapping=TextWrapping.Wrap;var diffScroll=new ScrollViewer {MaxHeight=95,VerticalScrollBarVisibility=ScrollBarVisibility.Auto,Content=diff};head.Children.Add(diffScroll);
        sides.ColumnDefinitions.Add(new ColumnDefinition());sides.ColumnDefinitions.Add(new ColumnDefinition());root.Children.Add(sides);
        for(int i=0;i<2;i++) BuildSide(i);
        SizeChanged+=delegate {ResizeLayout();};Loaded+=async delegate {if(initializing){initializing=false;await System.Threading.Tasks.Task.WhenAll(LoadSide(0),LoadSide(1));ResizeLayout();}};
    }
    void SetupSelect(ComboBox c,string id,List<KeyValuePair<string,string>> choices) {Id(c,id);c.Width=280;c.DisplayMemberPath="Value";foreach(var x in choices)c.Items.Add(x);}
    void BuildSide(int n)
    {
        string label=n==0?"A":"B"; var border=new Border {BorderBrush=Brushes.LightGray,BorderThickness=new Thickness(1),Margin=new Thickness(3),Padding=new Thickness(5)};Grid.SetColumn(border,n);sides.Children.Add(border);
        var scroll=new ScrollViewer {VerticalScrollBarVisibility=ScrollBarVisibility.Auto,HorizontalScrollBarVisibility=ScrollBarVisibility.Auto,Content=panels[n]};border.Child=scroll;
        summaries[n].TextWrapping=TextWrapping.Wrap;Id(summaries[n],"CompareSummary"+label);panels[n].Children.Add(summaries[n]);
        exports[n]=Btn("Xuất Excel "+label,"CompareExport"+label);exports[n].IsEnabled=false;int side=n;exports[n].Click+=async delegate {await Export(side);};panels[n].Children.Add(exports[n]);
        drawings[n].Width=490;drawings[n].Height=210;drawings[n].Background=Brushes.White;Id(drawings[n],"CompareDiagram"+label);panels[n].Children.Add(drawings[n]);
#if DESKTOP_D11
        if (SystemParameters.HighContrast) drawings[n].SetResourceReference(Panel.BackgroundProperty, SystemColors.WindowBrushKey);
#endif
        var grid=tables[n];grid.AutoGenerateColumns=false;grid.IsReadOnly=true;grid.CanUserAddRows=false;grid.Height=200;grid.SelectionMode=DataGridSelectionMode.Single;Id(grid,"CompareRows"+label);
        foreach(var spec in new[]{"uid|Mã kiện","sku|SKU","state|Trạng thái","reason|Lý do","position|Tọa độ","size|Kích thước"}) {var pair=spec.Split('|');grid.Columns.Add(new DataGridTextColumn {Header=pair[1],Binding=new Binding(pair[0])});}
        grid.SelectionChanged+=delegate {if(choosing)return;var item=grid.SelectedItem as Item;if(item==null)return;selectedUid=item.uid;SyncSelection();};panels[n].Children.Add(grid);
    }
    async System.Threading.Tasks.Task LoadSide(int n)
    {
        int generation=++generations[n];views[n]=null;exports[n].IsEnabled=false;tables[n].ItemsSource=null;drawings[n].Children.Clear();summaries[n].Text="Đang mở lần tính…";UpdateDiff();
        var selected=(n==0?aSelect:bSelect).SelectedItem;if(!(selected is KeyValuePair<string,string>)){summaries[n].Text="Chọn lần tính.";return;}
        string id=((KeyValuePair<string,string>)selected).Key;
        try {var response=await D2Bridge.CallAsync("inspect_result",new Dictionary<string,object>{{"id",lot},{"run_id",id}},cancel.Token);if(generation!=generations[n]||disposed)return;if(!Yes(response,"ok"))throw new Exception(S(response,"error"));var v=D(V(response,"view"));if(v==null || S(v,"id")!=id || S(v,"lot_id")!=lot)throw new Exception("Nguồn lần tính không khớp lô hoặc lựa chọn.");
            views[n]=v;var items=L(V(v,"rows")).Select(D).Where(x=>x!=null).Select(x=>new Item {uid=S(x,"uid"),sku=S(x,"sku"),state=Status(v,x),reason=S(x,"reason"),position=Vec(V(x,"origin")),size=Vec(V(x,"size")),source=x}).ToList();tables[n].ItemsSource=items;
            DateTimeOffset date;string d=DateTimeOffset.TryParse(S(v,"created_utc"),out date)?date.ToLocalTime().ToString("dd/MM/yyyy HH:mm:ss"):S(v,"created_utc");
            bool validated=Yes(v,"validated");
            string outcome=validated
                ? (Convert.ToInt32(V(v,"placed")) < Convert.ToInt32(V(v,"total")) ? "Xếp một phần" : "Đã xếp đủ")
                : "Chưa có phương án đạt kiểm tra";
            string count=validated ? "Đã xếp/tổng: " + S(v,"placed") + "/" + S(v,"total")
                : "Lô có " + S(v,"total") + " kiện trong mục tiêu.";
            summaries[n].Text=(n==0?"A":"B")+" · "+d+" · Phiên bản "+S(v,"revision")+
                "\nMã lần tính: "+id+"\nLần tính: "+RunState(S(v,"state"))+"\nKết quả: "+outcome+" · "+S(v,"reason")+
                "\nContainer: "+S(v,"container_id")+" · Tải cho phép: "+S(v,"payload_kg")+" kg\n"+count;
            exports[n].IsEnabled=validated;SyncSelection();UpdateDiff();Draw(n);
        }catch(OperationCanceledException){}catch(Exception ex){if(generation==generations[n]){summaries[n].Text="Không thể mở lần tính: "+ex.Message;UpdateDiff();}}
    }
    void SyncSelection()
    {
        choosing=true;try {for(int n=0;n<2;n++){var items=tables[n].ItemsSource as IEnumerable<Item>;var item=items==null?null:items.FirstOrDefault(x=>x.uid==selectedUid);tables[n].SelectedItem=item;if(item!=null)tables[n].ScrollIntoView(item);}}finally{choosing=false;}
        Draw(0);Draw(1);UpdateDiff();
    }
    void UpdateDiff()
    {
        if(views[0]==null||views[1]==null){diff.Text="Chọn hai lần tính đã lưu trong cùng lô để so sánh.";return;}
        var a=L(V(views[0],"rows")).Select(D).Where(x=>x!=null).ToDictionary(x=>S(x,"uid"));var b=L(V(views[1],"rows")).Select(D).Where(x=>x!=null).ToDictionary(x=>S(x,"uid"));
        var lines=new List<string>();
        foreach(string uid in a.Keys.Union(b.Keys).OrderBy(x=>x))
        {
            Dictionary<string,object> x,y; a.TryGetValue(uid,out x); b.TryGetValue(uid,out y);
            string sa=Status(views[0],x), sb=Status(views[1],y);
            var changes=new List<string>();
            if(x==null || y==null || sa!=sb) changes.Add("trạng thái "+sa+" → "+sb);
            if(x!=null && y!=null)
            {
                AddChange(changes,"SKU",S(x,"sku"),S(y,"sku"));
                AddChange(changes,"lô",S(x,"lot"),S(y,"lot"));
                AddChange(changes,"kích thước đầu vào (mm)",Vec(V(x,"input_size")),Vec(V(y,"input_size")));
                AddChange(changes,"tọa độ (mm)",Vec(V(x,"origin")),Vec(V(y,"origin")));
                AddChange(changes,"kích thước đã xếp (mm)",Vec(V(x,"size")),Vec(V(y,"size")));
                AddChange(changes,"hướng xếp",S(x,"orientation"),S(y,"orientation"));
                AddChange(changes,"bắt buộc",Yes(x,"required")?"có":"không",Yes(y,"required")?"có":"không");
            }
            if(changes.Count>0) lines.Add(uid+": "+String.Join("; ",changes.ToArray()));
        }
        var shared=new List<string>();
        AddChange(shared,"container",S(views[0],"container_id"),S(views[1],"container_id"));
        AddChange(shared,"tải cho phép (kg)",S(views[0],"payload_kg"),S(views[1],"payload_kg"));
        diff.Text=(selectedUid.Length>0?"Đang chọn "+selectedUid+(a.ContainsKey(selectedUid)?"":" · không có ở A")+(b.ContainsKey(selectedUid)?"":" · không có ở B")+"\n":"")+
            "Ghép theo mã kiện đã lưu, không xác nhận cùng kiện vật lý.\n"+
            (shared.Count>0?String.Join("; ",shared.ToArray())+"\n":"")+
            (lines.Count==0?"Không thấy thay đổi theo mã kiện.":String.Join("\n",lines.ToArray()));
    }
    static void AddChange(List<string> changes,string label,string before,string after)
    {
        if(before!=after)changes.Add(label+" "+(before.Length==0?"—":before)+" → "+(after.Length==0?"—":after));

    }
    void ResizeLayout() {bool narrow=ActualWidth<1100;narrowA.Visibility=narrowB.Visibility=narrow?Visibility.Visible:Visibility.Collapsed;sides.ColumnDefinitions[0].Width=new GridLength(!narrow||shown==0?1:0,GridUnitType.Star);sides.ColumnDefinitions[1].Width=new GridLength(!narrow||shown==1?1:0,GridUnitType.Star);for(int i=0;i<2;i++)sides.Children[i].Visibility=!narrow||shown==i?Visibility.Visible:Visibility.Collapsed;}
    void Draw(int n)
    {
        var canvas=drawings[n];canvas.Children.Clear();var v=views[n];if(v==null||!Yes(v,"validated")){canvas.Children.Add(Txt("Không có phương án đã kiểm tra để vẽ."));return;}var dims=Num(V(v,"container"));if(dims.Length!=3||dims.Any(x=>x<=0))return;
        int h=projection.SelectedIndex==1?1:0,z=projection.SelectedIndex==1?2:1;double scale=Math.Min(480/dims[h],200/dims[z])*zoom.Value;canvas.Width=dims[h]*scale+2;canvas.Height=dims[z]*scale+2;
        Brush outline=Brushes.Black, carton=Brushes.CadetBlue, selectedCarton=Brushes.Orange, cartonBorder=Brushes.DarkSlateGray;
#if DESKTOP_D11
        if (SystemParameters.HighContrast)
        {
            outline = cartonBorder = SystemColors.WindowTextBrush;
            carton = SystemColors.WindowBrush;
            selectedCarton = SystemColors.HighlightBrush;
        }
#endif
        canvas.Children.Add(new Rectangle {Width=dims[h]*scale,Height=dims[z]*scale,Stroke=outline,StrokeThickness=2,IsHitTestVisible=false});
        foreach(var row in L(V(v,"rows")).Select(D).Where(x=>x!=null&&Yes(x,"placed"))){var o=Num(V(row,"origin"));var size=Num(V(row,"size"));if(o.Length!=3||size.Length!=3)continue;string uid=S(row,"uid");var b=new Button {Width=Math.Max(1,size[h]*scale),Height=Math.Max(1,size[z]*scale),Padding=new Thickness(0),Background=uid==selectedUid?selectedCarton:carton,BorderBrush=cartonBorder,ToolTip=uid};AutomationProperties.SetName(b,"Kiện "+uid);Canvas.SetLeft(b,o[h]*scale);Canvas.SetTop(b,projection.SelectedIndex==1?(dims[z]-o[z]-size[z])*scale:o[z]*scale);canvas.Children.Add(b);b.Click+=delegate {selectedUid=uid;SyncSelection();};}
    }
    async System.Threading.Tasks.Task Export(int n)
    {
        var v=views[n];if(v==null||!Yes(v,"validated"))return;string id=S(v,"id");var dialog=new Microsoft.Win32.SaveFileDialog {Filter="Excel workbook (*.xlsx)|*.xlsx",FileName="so-sanh-"+(n==0?"A":"B")+".xlsx"};if(dialog.ShowDialog()!=true)return;
        try {var r=await D2Bridge.CallAsync("export_result",new Dictionary<string,object>{{"id",lot},{"run_id",id}},cancel.Token);if(!Yes(r,"ok"))throw new Exception(S(r,"error"));var bytes=Convert.FromBase64String(S(r,"xlsx"));string tmp=System.IO.Path.Combine(System.IO.Path.GetDirectoryName(dialog.FileName),"."+Guid.NewGuid().ToString("N")+".tmp");try{File.WriteAllBytes(tmp,bytes);if(File.Exists(dialog.FileName))File.Replace(tmp,dialog.FileName,null);else File.Move(tmp,dialog.FileName);}finally{if(File.Exists(tmp))File.Delete(tmp);}if(views[n]==v && !disposed) summaries[n].Text+="\nĐã xuất từ lần "+id+": "+dialog.FileName;}catch(OperationCanceledException){}catch(Exception ex){if(views[n]==v && !disposed)summaries[n].Text+="\nKhông thể xuất: "+ex.Message;}
    }
    public void Dispose(){if(disposed)return;disposed=true;cancel.Cancel();cancel.Dispose();}
}
#endif
