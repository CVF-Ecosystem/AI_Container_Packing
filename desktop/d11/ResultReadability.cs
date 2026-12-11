#if DESKTOP_D11
using System;
using System.Linq;
using System.Windows;
using System.Windows.Automation;
using System.Windows.Controls;
using System.Windows.Data;
using System.Windows.Media;
using System.Windows.Threading;

public partial class D7ResultWorkspace
{
    const double ReadableSplitWidth = 1100;
    readonly Grid resultLayout=new Grid();
    readonly StackPanel scenePanel=new StackPanel(), inspector=new StackPanel();
    readonly TextBox resultSearch=new TextBox();
    readonly ComboBox resultFilter=new ComboBox();
    readonly TextBlock detailNotice=new TextBlock();
    ScrollViewer resultScroll;
    Button compareButton;
    Part selectedPart;
    void BuildReadableLayout(Panel parent)
    {
        Id(resultLayout,"ResultLayout");Id(scenePanel,"ResultScenePanel");Id(inspector,"ResultInspector");
        resultLayout.ColumnDefinitions.Add(new ColumnDefinition());resultLayout.ColumnDefinitions.Add(new ColumnDefinition());
        resultLayout.RowDefinitions.Add(new RowDefinition {Height=GridLength.Auto});resultLayout.RowDefinitions.Add(new RowDefinition {Height=GridLength.Auto});
        resultLayout.Children.Add(scenePanel);resultLayout.Children.Add(inspector);parent.Children.Add(resultLayout);
        canvas.MinWidth=250;canvas.Focusable=true;AutomationProperties.SetName(canvas,"Sơ đồ phương án, chọn kiện trong bảng để xem chi tiết");
        scenePanel.Children.Add(canvas);
        scenePanel.Children.Add(Text("Cửa ở đầu X = 0; +X hướng vào trong. Kiện bị cắt hoặc che vẫn thuộc phương án."));
        resultLayout.SizeChanged+=delegate {SetReadableLayout();};
        SetReadableLayout();
    }
    void SetReadableLayout()
    {
        bool wide=resultLayout.ActualWidth>=ReadableSplitWidth;
        resultLayout.ColumnDefinitions[0].Width=new GridLength(wide?65:1,GridUnitType.Star);
        resultLayout.ColumnDefinitions[1].Width=wide?new GridLength(35,GridUnitType.Star):new GridLength(0);
        Grid.SetColumn(scenePanel,0);Grid.SetRow(scenePanel,0);
        Grid.SetColumn(inspector,wide?1:0);Grid.SetRow(inspector,wide?0:1);
    }
#if DESKTOP_D11_RC2
    void FitFirstResultViewport(Panel body, FrameworkElement playback, FrameworkElement safetyNote,
        Panel cameraControls, Panel cutControls)
    {
        const double normalSceneHeight = 350;
        const double minimumSceneHeight = 120;
        const double minimumSceneInset = 4;
        bool compact = false;
        Action fit = delegate
        {
            if (resultScroll.ViewportHeight <= 0) return;
            double available = resultScroll.ViewportHeight - playback.ActualHeight - safetyNote.ActualHeight - minimumSceneInset;
            bool useCompactLayout = available < normalSceneHeight;
            if (useCompactLayout != compact)
            {
                compact = useCompactLayout;
                if (compact)
                {
                    body.Children.Remove(cameraControls);
                    body.Children.Remove(cutControls);
                    scenePanel.Children.Add(cameraControls);
                    scenePanel.Children.Add(cutControls);
                }
                else
                {
                    scenePanel.Children.Remove(cameraControls);
                    scenePanel.Children.Remove(cutControls);
                    int layoutIndex = body.Children.IndexOf(resultLayout);
                    body.Children.Insert(layoutIndex, cameraControls);
                    body.Children.Insert(layoutIndex + 1, cutControls);
                }
            }
            canvas.Height = Math.Min(normalSceneHeight, Math.Max(minimumSceneHeight, available));
        };
        resultScroll.ScrollChanged += delegate(object sender, ScrollChangedEventArgs e)
        {
            if (e.ViewportHeightChange != 0) fit();
        };
        playback.SizeChanged += delegate { fit(); };
        safetyNote.SizeChanged += delegate { fit(); };
    }
#endif
    void AddReadableInspector()
    {
        inspector.Margin=new Thickness(8,0,0,0);inspector.Children.Add(Text("Tìm theo mã kiện hoặc SKU"));
        Id(resultSearch,"ResultSearch");AutomationProperties.SetName(resultSearch,"Tìm mã kiện hoặc SKU");resultSearch.Margin=new Thickness(3);inspector.Children.Add(resultSearch);
        resultFilter.Items.Add("Tất cả");resultFilter.Items.Add("Đã xếp");resultFilter.Items.Add("Còn ngoài");resultFilter.Items.Add("Bắt buộc");resultFilter.SelectedIndex=0;Id(resultFilter,"ResultFilter");AutomationProperties.SetName(resultFilter,"Lọc kiện theo trạng thái");inspector.Children.Add(resultFilter);
        resultSearch.TextChanged+=delegate {ApplyResultFilter();};resultFilter.SelectionChanged+=delegate {ApplyResultFilter();};
        inspector.Children.Add(grid);Id(detailNotice,"ResultDetailNotice");detailNotice.TextWrapping=TextWrapping.Wrap;inspector.Children.Add(detailNotice);
        Id(detail,"D7Detail");detail.TextWrapping=TextWrapping.Wrap;inspector.Children.Add(detail);
    }
    bool MatchesResultFilter(Part part)
    {
        string term=resultSearch.Text.Trim();
        if(term.Length>0 && part.uid.IndexOf(term,StringComparison.OrdinalIgnoreCase)<0 && part.sku.IndexOf(term,StringComparison.OrdinalIgnoreCase)<0)return false;
        if(resultFilter.SelectedIndex==1)return Yes(part.source,"placed");
        if(resultFilter.SelectedIndex==2)return V(part.source,"placed")!=null && !Yes(part.source,"placed");
        if(resultFilter.SelectedIndex==3)return Yes(part.source,"required");
        return true;
    }
    void ApplyResultFilter()
    {
        var collection=CollectionViewSource.GetDefaultView(grid.ItemsSource);if(collection==null)return;
        selecting=true;try {collection.Filter=o=>o is Part && MatchesResultFilter((Part)o);collection.Refresh();grid.SelectedItem=selectedPart!=null&&MatchesResultFilter(selectedPart)?selectedPart:null;}
        finally {selecting=false;}
        if(view!=null)RefreshScene();
    }
    void UpdateReadableDetail(Part part,bool sceneVisible)
    {
        if(part==null){detailNotice.Text="";detail.Text="Chọn một kiện trong bảng hoặc sơ đồ.";return;}
        bool filtered=!MatchesResultFilter(part);detailNotice.Text=filtered?"Kiện đang chọn bị ẩn bởi bộ lọc; phương án không thay đổi.":"";
        var source=part.source;var origin=N(V(source,"origin"));
        string state=V(source,"placed")==null?"Chưa có phương án":Yes(source,"placed")?"Đã xếp":"Còn ngoài";
        string supporters=origin.Length!=3?"chưa xác định":origin[2]==0?"Sàn":String.Join(", ",L(V(source,"supporters")).Select(x=>Convert.ToString(x)).ToArray());
        if(supporters.Length==0)supporters="chưa xác định";
        detail.Text=part.uid+" · SKU "+part.sku+" · "+state+(part.reason.Length>0?" · "+part.reason:"")+
            (Yes(source,"placed")&&!sceneVisible?" · Chưa hiện ở bước hoặc cao độ này.":"")+
            "\nKích thước đầu vào (mm): "+Vec(V(source,"input_size"))+" · Kích thước xếp (mm): "+Vec(V(source,"size"))+
            "\nKhối lượng: "+S(source,"mass_kg")+" kg · Bắt buộc: "+(Yes(source,"required")?"Có":"Không")+
            "\nTọa độ (mm): "+Vec(V(source,"origin"))+" · Đáy: "+(origin.Length==3?origin[2]+" mm":"chưa xác định")+
            " · Được đỡ bởi: "+supporters+" · Hướng: "+(S(source,"orientation").Length>0?S(source,"orientation"):"chưa xác định");
    }
    void UpdateReadableSummary(bool valid)
    {
        string runState;
        switch(S(view,"state")){case "TIMEOUT":runState="Hết thời gian";break;case "CANCELED":runState="Đã dừng";break;case "COMPLETED":runState="Hoàn tất";break;default:runState="Chưa thành công";break;}
        string outcome=valid?(Convert.ToInt32(V(view,"placed"))<Convert.ToInt32(V(view,"total"))?"Xếp một phần":"Đã xếp đủ"):
            "Chưa có phương án đạt kiểm tra; lô có "+S(view,"total")+" kiện trong mục tiêu";
        DateTimeOffset date;string dateText=DateTimeOffset.TryParse(S(view,"created_utc"),out date)?date.ToLocalTime().ToString("dd/MM/yyyy HH:mm:ss"):S(view,"created_utc");
        status.Text="Lần tính: "+runState+" · Kết quả: "+outcome+(valid?" · Đã xếp/tổng: "+S(view,"placed")+"/"+S(view,"total")+" · Bắt buộc còn ngoài: "+S(view,"required_outside"):"")+
            "\n"+dateText+" · Container "+S(view,"container_id")+" · Tải đã xếp: "+(valid?S(view,"mass_kg")+" kg":"chưa xác định")+" / "+S(view,"payload_kg")+" kg\n"+S(view,"reason");
    }
    public void RestoreComparisonFocus() {Dispatcher.BeginInvoke(DispatcherPriority.Input,new Action(delegate {if(compareButton!=null)compareButton.Focus();}));}
}
#endif
