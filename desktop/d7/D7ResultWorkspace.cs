#if DESKTOP_D7
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Threading;
using System.Windows;
using System.Windows.Automation;
using System.Windows.Controls;
using System.Windows.Data;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Shapes;
using System.Windows.Threading;

public partial class D7ResultWorkspace : UserControl, IDisposable
{
    readonly string lot, run, revision; readonly bool dirty;
    readonly CancellationTokenSource cancel=new CancellationTokenSource();
    readonly List<KeyValuePair<string,string>> history;
    readonly List<Part> parts=new List<Part>(); readonly List<Dictionary<string,object>> steps=new List<Dictionary<string,object>>();
    readonly DataGrid grid=new DataGrid(); readonly Canvas canvas=new Canvas();
    readonly TextBlock heading=new TextBlock(), status=new TextBlock(), detail=new TextBlock(), progress=new TextBlock(), notice=new TextBlock();
    readonly Slider yaw=new Slider(), pitch=new Slider(), zoom=new Slider(), cut=new Slider();
    readonly ComboBox speed=new ComboBox(); readonly Button play=new Button(), export=new Button();
    readonly DispatcherTimer timer=new DispatcherTimer();
    Dictionary<string,object> view; double time; DateTime last; bool running, selecting, fullFit=true, disposed; int lastStep=-1;
    public event EventHandler Back;
#if DESKTOP_D10
    public event EventHandler CompareRequested;
#endif
    public class Part { public string uid {get;set;} public string sku {get;set;} public string state {get;set;} public string reason {get;set;} public string origin {get;set;} public string size {get;set;} public Dictionary<string,object> source; }
    static object V(Dictionary<string,object> d,string k) { object v; return d!=null && d.TryGetValue(k,out v)?v:null; }
    static Dictionary<string,object> D(object v) { return v as Dictionary<string,object>; }
    static string S(Dictionary<string,object> d,string k) { var v=V(d,k); return v==null?"":Convert.ToString(v,CultureInfo.InvariantCulture); }
    static IEnumerable<object> L(object v) { var a=v as IEnumerable; return a==null?Enumerable.Empty<object>():a.Cast<object>(); }
    static double[] N(object v) { return L(v).Select(x=>Convert.ToDouble(x,CultureInfo.InvariantCulture)).ToArray(); }
    static string Vec(object v) { return v==null?"—":String.Join(" × ",L(v).Select(x=>Convert.ToString(x,CultureInfo.InvariantCulture)).ToArray()); }
    static bool Yes(Dictionary<string,object> d,string k) { return String.Equals(S(d,k),"true",StringComparison.OrdinalIgnoreCase); }
    static void Id(DependencyObject d,string s) { AutomationProperties.SetAutomationId(d,s); }
    static string Val(Dictionary<string,object> d,string k) { return V(d,k)==null?"chưa xác định":S(d,k); }
    static Button Button(string text,string id) { var b=new Button {Content=text,Margin=new Thickness(2),Padding=new Thickness(7,4,7,4)}; Id(b,id); return b; }
    static TextBlock Text(string text) {return new TextBlock {Text=text,TextWrapping=TextWrapping.Wrap,Margin=new Thickness(3)};}
    public D7ResultWorkspace(string lotId,string lotName,string runId,List<KeyValuePair<string,string>> choices,string draftRevision,bool isDirty)
    {
        lot=lotId;run=runId;history=choices;revision=draftRevision;dirty=isDirty;
#if DESKTOP_D11
        if (SystemParameters.HighContrast)
        {
            SetResourceReference(BackgroundProperty, SystemColors.WindowBrushKey);
            SetResourceReference(ForegroundProperty, SystemColors.WindowTextBrushKey);
        }
#endif
        var root=new DockPanel {Margin=new Thickness(8)}; Content=root;
#if DESKTOP_D11
        if (SystemParameters.HighContrast) root.SetResourceReference(Panel.BackgroundProperty, SystemColors.WindowBrushKey);
#endif
        var top=new StackPanel(); DockPanel.SetDock(top,Dock.Top);root.Children.Add(top);
        var nav=new WrapPanel();top.Children.Add(nav);
        var back=Button("← Quay lại nhập hàng","D7Back");back.Click+=delegate { if(Back!=null)Back(this,EventArgs.Empty); };nav.Children.Add(back);
        heading.Text="Phương án xếp · "+lotName;heading.FontSize=18;heading.FontWeight=FontWeights.SemiBold;heading.Margin=new Thickness(8,4,4,4); nav.Children.Add(heading);
        var compare=Button("So sánh lần tính","D7Compare");
#if DESKTOP_D10
        compare.Click+=delegate {Stop(); if(CompareRequested!=null)CompareRequested(this,EventArgs.Empty);};
#else
        compare.Click+=delegate {var w=new ResultWindow(lot,lotName,run,history); w.Owner=Window.GetWindow(this);w.Show();};
#endif
        nav.Children.Add(compare);
#if DESKTOP_D11
        compareButton=compare;
#endif
        export=Button("Xuất Excel","D7Export");export.IsEnabled=false;export.Click+=async delegate {await Export();};nav.Children.Add(export);
        Id(status,"D7Summary");status.Text="Đang mở lần tính đã lưu…";status.TextWrapping=TextWrapping.Wrap;top.Children.Add(status);
        Id(notice,"D7Notice");notice.TextWrapping=TextWrapping.Wrap;notice.Foreground=Brushes.DarkSlateGray;top.Children.Add(notice);
        var scroll=new ScrollViewer {VerticalScrollBarVisibility=ScrollBarVisibility.Auto,HorizontalScrollBarVisibility=ScrollBarVisibility.Auto};root.Children.Add(scroll);
#if DESKTOP_D11
        resultScroll = scroll;
#endif
#if DESKTOP_D10
        scroll.HorizontalScrollBarVisibility=ScrollBarVisibility.Disabled;
#endif
        var body=new StackPanel();scroll.Content=body;
        var toolbar=new WrapPanel();body.Children.Add(toolbar);
        play=Button("▶ Phát","D7Play");play.Click+=delegate {if(running) Stop();else Start();};toolbar.Children.Add(play);
        var previous=Button("◀ Bước trước","D7Previous");previous.Click+=delegate {Stop();time=Math.Max(0,Math.Ceiling(time-0.000001)-1);RefreshScene();};toolbar.Children.Add(previous);
        var next=Button("Bước tiếp ▶","D7Next");next.Click+=delegate {Stop();time=Math.Min(steps.Count,Math.Floor(time+0.000001)+1);RefreshScene();};toolbar.Children.Add(next);
        var reset=Button("Về đầu","D7Reset");reset.Click+=delegate {Stop();time=0;RefreshScene();};toolbar.Children.Add(reset);
        toolbar.Children.Add(Text("Tốc độ"));speed.Items.Add("0,5×");speed.Items.Add("1×");speed.Items.Add("2×");speed.SelectedIndex=1;Id(speed,"D7Speed");toolbar.Children.Add(speed);
        Id(progress,"D7Progress");toolbar.Children.Add(progress);
        var safetyNote=Text("Thứ tự và chuyển động chỉ để minh họa; đường đưa hàng chưa được kiểm tra, không chứng nhận an toàn bốc xếp.");
        body.Children.Add(safetyNote);
        var cameras=new WrapPanel();body.Children.Add(cameras);
        MakeSlider(cameras,"Góc xoay",yaw,-180,180,-35,"D7Yaw");MakeSlider(cameras,"Góc nhìn",pitch,10,80,30,"D7Pitch");MakeSlider(cameras,"Phóng to",zoom,0.6,4,1,"D7Zoom");
        var fit=Button("Thu vào cụm hàng","D7FitCargo");fit.Click+=delegate {fullFit=false;RefreshScene();};cameras.Children.Add(fit);
        var all=Button("Toàn container","D7FitContainer");all.Click+=delegate {fullFit=true;RefreshScene();};cameras.Children.Add(all);
        var cuts=new WrapPanel();body.Children.Add(cuts);MakeSlider(cuts,"Cắt tại cao độ (mm)",cut,0,3000,3000,"D7Cut");
        var restore=Button("Khôi phục toàn cảnh","D7Restore");restore.Click+=delegate {cut.Value=cut.Maximum;};cuts.Children.Add(restore);
        canvas.Height=350;canvas.MinWidth=600;canvas.ClipToBounds=true;canvas.Background=Brushes.White;Id(canvas,"D7Scene");
#if DESKTOP_D11
        BuildReadableLayout(body);
#else
        body.Children.Add(canvas);
#endif
        canvas.SizeChanged+=delegate {RefreshScene();};
#if DESKTOP_D10
        AddSavedCamera(cameras);
#endif
#if DESKTOP_D11_RC2
        FitFirstResultViewport(body,toolbar,safetyNote,cameras,cuts);
#endif
#if !DESKTOP_D11
        body.Children.Add(Text("Cửa ở đầu X = 0; +X hướng vào trong. Chọn kiện trong hình hoặc dùng bảng bên dưới. Kiện bị cắt hoặc che vẫn thuộc phương án."));
#endif
        grid.IsReadOnly=true;grid.AutoGenerateColumns=false;grid.SelectionMode=DataGridSelectionMode.Single;grid.Height=170;grid.CanUserAddRows=false;Id(grid,"D7Parts");
        foreach(string col in new[]{"uid|Mã kiện","sku|SKU","state|Trạng thái","reason|Lý do","origin|Tọa độ (mm)","size|Kích thước (mm)"}) {var c=col.Split('|');grid.Columns.Add(new DataGridTextColumn {Header=c[1],Binding=new Binding(c[0])});}
#if DESKTOP_D11
        grid.SelectionChanged+=delegate {if(!selecting){var p=grid.SelectedItem as Part;if(p!=null)selectedPart=p;RefreshScene();}};
        AddReadableInspector();
#else
        grid.SelectionChanged+=delegate {if(!selecting)RefreshScene();};body.Children.Add(grid);
        Id(detail,"D7Detail");detail.TextWrapping=TextWrapping.Wrap;body.Children.Add(detail);
#endif
        timer.Interval=TimeSpan.FromMilliseconds(30); timer.Tick+=delegate { var now=DateTime.UtcNow;var delta=(now-last).TotalSeconds;last=now;double factor=speed.SelectedIndex==0?0.5:speed.SelectedIndex==2?2:1; if(time<steps.Count){int index=Math.Min((int)time,steps.Count-1);double ms=Number(V(steps[index],"duration_ms"),1200);time=Math.Min(steps.Count,time+delta*1000*factor/ms);RefreshScene();} if(time>=steps.Count)Stop();};
        Loaded+=async delegate {if(view==null && !disposed)await Load();};
#if !DESKTOP_D10
        Unloaded+=delegate {Dispose();};
#endif
    }
    static double Number(object value,double fallback) {double n;return value!=null && Double.TryParse(Convert.ToString(value,CultureInfo.InvariantCulture),NumberStyles.Float,CultureInfo.InvariantCulture,out n) && n>0?n:fallback;}
    void MakeSlider(Panel panel,string label,Slider slider,double min,double max,double value,string id) {panel.Children.Add(Text(label));slider.Minimum=min;slider.Maximum=max;slider.Value=value;slider.Width=110;slider.Margin=new Thickness(3);Id(slider,id);slider.ValueChanged+=delegate {if(view!=null)RefreshScene();};panel.Children.Add(slider);}
    async System.Threading.Tasks.Task Load()
    {
        try {var r=await D2Bridge.CallAsync("inspect_result",new Dictionary<string,object>{{"id",lot},{"run_id",run}},cancel.Token);if(!Yes(r,"ok"))throw new Exception(S(r,"error"));view=D(V(r,"view"));if(view==null || S(view,"id")!=run)throw new Exception("Lần tính không khớp nguồn đã chọn.");
            foreach(var o in L(V(view,"rows"))) {var d=D(o);if(d==null)continue;parts.Add(new Part {uid=S(d,"uid"),sku=S(d,"sku"),state=V(d,"placed")==null?"Chưa xác định":Yes(d,"placed")?"Đã xếp":"Còn ngoài",reason=S(d,"reason"),origin=Vec(V(d,"origin")),size=Vec(V(d,"size")),source=d});}
            grid.ItemsSource=parts;
#if DESKTOP_D11
            ApplyResultFilter();
#endif
            var replay=D(V(view,"replay"));foreach(var o in L(V(replay,"steps"))) {var step=D(o);if(step!=null)steps.Add(step);}
            bool valid=Yes(view,"validated");export.IsEnabled=valid;play.IsEnabled=valid && steps.Count>0;time=steps.Count;
#if DESKTOP_D11
            UpdateReadableSummary(valid);
#else
            string outcome=!valid?"Chưa có phương án đạt kiểm tra":S(view,"state")=="TIMEOUT"?"Hết thời gian; phương án hiển thị đã được kiểm tra":Convert.ToInt32(V(view,"placed"))<Convert.ToInt32(V(view,"total"))?"Xếp một phần":"Đã xếp đủ";
            status.Text=outcome+" · Đã xếp/tổng: "+Val(view,"placed")+"/"+Val(view,"total")+" · Kiện bắt buộc còn ngoài: "+Val(view,"required_outside")+" · Tải đã xếp: "+Val(view,"mass_kg")+(V(view,"mass_kg")==null?"":" kg")+"\n"+S(view,"reason");
#endif
            notice.Text="Phương án của phiên bản đã lưu "+S(view,"revision")+(dirty || revision!=S(view,"revision")?" · Bản nháp đã thay đổi so với lần tính này.":" · Bản nháp hiện tại khớp phiên bản đã lưu.")+"  Nguồn: "+run;
            var dims=N(V(view,"container"));if(dims.Length==3){cut.Maximum=Math.Max(1,dims[2]);cut.Value=cut.Maximum;}
            RefreshScene();
#if DESKTOP_D11
            Dispatcher.BeginInvoke(DispatcherPriority.ContextIdle, new Action(delegate
            {
                if (resultLayout.ActualWidth < ReadableSplitWidth) resultScroll.ScrollToTop();
            }));
#endif
        } catch(OperationCanceledException){} catch(Exception ex){status.Text="Không mở được lần tính đã lưu: "+ex.Message;}
    }
    void Start(){if(steps.Count==0)return;if(time>=steps.Count)time=0;running=true;play.Content="Ⅱ Tạm dừng";last=DateTime.UtcNow;timer.Start();}
    void Stop(){timer.Stop();running=false;play.Content="▶ Phát";}
    struct Point3 {public double x,y,z;public Point3(double a,double b,double c){x=a;y=b;z=c;}}
#if DESKTOP_D10
    Point Project(Point3 p,double a,double e) { return ProjectSavedPoint(p,a,e); }
#else
    Point Project(Point3 p,double a,double e) {double x=p.x*Math.Cos(a)-p.y*Math.Sin(a),y=p.x*Math.Sin(a)+p.y*Math.Cos(a);return new Point(x, y*Math.Sin(e)-p.z*Math.Cos(e));}
#endif
    void RefreshScene()
    {
#if DESKTOP_D10
        if(settingCamera)return;
#endif
        if(view==null)return;canvas.Children.Clear();var dims=N(V(view,"container"));if(dims.Length!=3 || dims.Any(x=>x<=0)){detail.Text="Không có phương án đã kiểm tra để hiển thị.";return;}
        int activeStep=(int)Math.Ceiling(time-0.000001); if(activeStep!=lastStep){lastStep=activeStep;if(activeStep>0 && activeStep<=steps.Count){var active=parts.FirstOrDefault(x=>x.uid==S(steps[activeStep-1],"uid"));if(active!=null){selecting=true;grid.SelectedItem=active;grid.ScrollIntoView(active);selecting=false;
#if DESKTOP_D11
selectedPart=active;
#endif
}}}
#if DESKTOP_D11
        var selected=selectedPart;
#else
        var selected=grid.SelectedItem as Part;
#endif
        var display=new List<Tuple<Part,Point3,double[],double>>();
        for(int i=0;i<steps.Count;i++){double fraction=Math.Max(0,Math.Min(1,time-i));if(fraction<=0)continue;var step=steps[i];var part=parts.FirstOrDefault(x=>x.uid==S(step,"uid"));if(part==null)continue;var from=N(V(step,"from_mm"));var to=N(V(step,"to_mm"));var size=N(V(part.source,"size"));if(from.Length!=3||to.Length!=3||size.Length!=3)continue;var o=new Point3(from[0]+(to[0]-from[0])*fraction,from[1]+(to[1]-from[1])*fraction,from[2]+(to[2]-from[2])*fraction);double height=Math.Min(size[2],cut.Value-o.z);if(height<=0)continue;display.Add(Tuple.Create(part,o,size,height));}
        double angle=yaw.Value*Math.PI/180,elev=pitch.Value*Math.PI/180;
        var points=new List<Point>();
        if(fullFit || display.Count==0){foreach(double x in new[]{0.0,dims[0]})foreach(double y in new[]{0.0,dims[1]})foreach(double z in new[]{0.0,dims[2]})points.Add(Project(new Point3(x,y,z),angle,elev));}
        else foreach(var item in display)foreach(double x in new[]{item.Item2.x,item.Item2.x+item.Item3[0]})foreach(double y in new[]{item.Item2.y,item.Item2.y+item.Item3[1]})foreach(double z in new[]{item.Item2.z,item.Item2.z+item.Item4})points.Add(Project(new Point3(x,y,z),angle,elev));
        double minX=points.Min(p=>p.X),maxX=points.Max(p=>p.X),minY=points.Min(p=>p.Y),maxY=points.Max(p=>p.Y);double w=Math.Max(
#if DESKTOP_D11
        250,
#else
        600,
#endif
        canvas.ActualWidth),h=canvas.Height,scale=Math.Min((w-40)/Math.Max(1,maxX-minX),(h-40)/Math.Max(1,maxY-minY))*zoom.Value;
        Func<Point3,Point> p3=p=>{var q=Project(p,angle,elev);return new Point(w/2+(q.X-(minX+maxX)/2)*scale,h/2+(q.Y-(minY+maxY)/2)*scale);};
        Brush containerOutline = Brushes.SlateGray;
#if DESKTOP_D11
        if (SystemParameters.HighContrast) containerOutline = SystemColors.WindowTextBrush;
#endif
        Action<Point3,Point3> line=(a,b)=> {var p=p3(a);var q=p3(b);canvas.Children.Add(new Line {X1=p.X,Y1=p.Y,X2=q.X,Y2=q.Y,Stroke=containerOutline,StrokeThickness=1,IsHitTestVisible=false});};
        line(new Point3(0,0,0),new Point3(dims[0],0,0));line(new Point3(0,0,0),new Point3(0,dims[1],0));line(new Point3(0,dims[1],0),new Point3(dims[0],dims[1],0));line(new Point3(dims[0],0,0),new Point3(dims[0],dims[1],0));line(new Point3(0,0,0),new Point3(0,0,dims[2]));line(new Point3(0,dims[1],0),new Point3(0,dims[1],dims[2]));line(new Point3(0,0,dims[2]),new Point3(0,dims[1],dims[2]));
#if DESKTOP_D10
        foreach(var item in display.OrderByDescending(t=>SavedDepth(t,angle,elev)))
#else
        foreach(var item in display.OrderByDescending(t=>((t.Item2.x+t.Item3[0]/2)*Math.Sin(angle)+(t.Item2.y+t.Item3[1]/2)*Math.Cos(angle))*Math.Cos(elev)-(t.Item2.z+t.Item4/2)*Math.Sin(elev)))
#endif
        {var part=item.Item1;var o=item.Item2;var s=item.Item3;double z=item.Item4;var a=new Point3(o.x,o.y,o.z);var b=new Point3(o.x+s[0],o.y,o.z);var c=new Point3(o.x+s[0],o.y+s[1],o.z);var d=new Point3(o.x,o.y+s[1],o.z);var at=new Point3(a.x,a.y,a.z+z);var bt=new Point3(b.x,b.y,b.z+z);var ct=new Point3(c.x,c.y,c.z+z);var dt=new Point3(d.x,d.y,d.z+z);
            Action<Point3[],Brush,string> face=(verts,fill,suffix)=>{var poly=new Polygon {Fill=fill,Stroke=part==selected?Brushes.OrangeRed:Brushes.DarkSlateGray,StrokeThickness=part==selected?3:1,ToolTip=part.uid};foreach(var v in verts)poly.Points.Add(p3(v));Id(poly,"D7Shape_"+part.uid+"_"+suffix);AutomationProperties.SetName(poly,"Kiện "+part.uid);
#if DESKTOP_D10
                BindSavedFace(poly,part);
#else
                poly.MouseLeftButtonDown+=delegate {selecting=true;grid.SelectedItem=part;grid.ScrollIntoView(part);selecting=false;RefreshScene();};
#endif
                canvas.Children.Add(poly);};
#if DESKTOP_D10
            if(!flatCamera || pitch.Value!=90) {
                if(!flatCamera) {
                    if(Math.Cos(angle)<=0)face(new[]{a,b,bt,at},Brushes.CadetBlue,"Y");
                    else face(new[]{d,c,ct,dt},Brushes.CadetBlue,"Y");
                }
                if(Math.Sin(angle)<0)face(new[]{b,c,ct,bt},Brushes.SteelBlue,"X");
                else face(new[]{a,d,dt,at},Brushes.SteelBlue,"X");
            }
            if(!flatCamera || pitch.Value==90) {
                if(elev>=0)face(new[]{at,bt,ct,dt},Brushes.LightSeaGreen,"Top");
                else face(new[]{a,b,c,d},Brushes.DarkCyan,"Bottom");
            }
#else
            if(Math.Cos(angle)>=0)face(new[]{a,b,bt,at},Brushes.CadetBlue,"Y");else face(new[]{d,c,ct,dt},Brushes.CadetBlue,"Y");
            if(Math.Sin(angle)<0)face(new[]{b,c,ct,bt},Brushes.SteelBlue,"X");else face(new[]{a,d,dt,at},Brushes.SteelBlue,"X");face(new[]{at,bt,ct,dt},Brushes.LightSeaGreen,"Top");
#endif
        }
#if DESKTOP_D11
        progress.Text=Yes(view,"validated") ? "Bước "+Math.Min(steps.Count,(int)Math.Floor(time))+"/"+steps.Count+" · Đang hiện: "+display.Count+" · Tổng đã xếp: "+Val(view,"placed")+"/"+Val(view,"total") : "Chưa có phương án để phát.";
#else
        progress.Text="Bước "+Math.Min(steps.Count,(int)Math.Floor(time))+"/"+steps.Count+" · Đang hiện: "+display.Count+" · Tổng đã xếp: "+Val(view,"placed")+"/"+Val(view,"total");
#endif
#if DESKTOP_D11
        UpdateReadableDetail(selected, display.Any(x=>x.Item1==selected));
#else
        if(selected==null) detail.Text="Chọn một kiện trong bảng hoặc sơ đồ.";else {var o=N(V(selected.source,"origin"));var supports=L(V(selected.source,"supporters")).Select(x=>Convert.ToString(x,CultureInfo.InvariantCulture)).ToArray();detail.Text=selected.uid+" · "+selected.state+(selected.reason.Length>0?" · "+selected.reason:"")+(Yes(selected.source,"placed") && !display.Any(x=>x.Item1==selected)?" · Chưa hiện ở bước hoặc cao độ này.":"")+"\nĐáy: "+(o.Length==3?o[2].ToString(CultureInfo.InvariantCulture)+" mm":"chưa xác định")+" · Được đỡ bởi: "+(o.Length!=3?"chưa xác định":o[2]==0?"Sàn":supports.Length==0?"chưa xác định":String.Join(", ",supports))+" · Hướng: "+(S(selected.source,"orientation").Length>0?S(selected.source,"orientation"):"chưa xác định");}
#endif
    }
    async System.Threading.Tasks.Task Export(){var dialog=new Microsoft.Win32.SaveFileDialog {Filter="Excel workbook (*.xlsx)|*.xlsx",FileName="phuong-an.xlsx"};if(dialog.ShowDialog()!=true)return;try{var r=await D2Bridge.CallAsync("export_result",new Dictionary<string,object>{{"id",lot},{"run_id",run}},cancel.Token);if(!Yes(r,"ok"))throw new Exception(S(r,"error"));var bytes=Convert.FromBase64String(S(r,"xlsx"));var tmp=System.IO.Path.Combine(System.IO.Path.GetDirectoryName(dialog.FileName),"."+Guid.NewGuid().ToString("N")+".tmp");try{System.IO.File.WriteAllBytes(tmp,bytes);if(System.IO.File.Exists(dialog.FileName))System.IO.File.Replace(tmp,dialog.FileName,null);else System.IO.File.Move(tmp,dialog.FileName);}finally{if(System.IO.File.Exists(tmp))System.IO.File.Delete(tmp);}notice.Text="Đã xuất Excel từ lần tính "+run+": "+dialog.FileName;}catch(OperationCanceledException){}catch(Exception ex){notice.Text="Không thể xuất: "+ex.Message;}}
    public void Dispose(){if(disposed)return;disposed=true;Stop();cancel.Cancel();cancel.Dispose();}
}
#endif
