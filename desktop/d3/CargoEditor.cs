using System;
using System.Collections.Generic;
using System.Collections.ObjectModel;
using System.ComponentModel;
using System.Globalization;
using System.IO;
using System.Windows;
using System.Windows.Automation;
using System.Windows.Controls;
using System.Windows.Data;
using System.Windows.Input;
using System.Windows.Media;
public partial class MainWindow
{
    readonly DataGrid cargo = new DataGrid();
    readonly ObservableCollection<CargoRow> cargoRows = new ObservableCollection<CargoRow>();
    readonly ComboBox preset = new ComboBox(), goal = new ComboBox(), mode = new ComboBox();
    readonly TextBox cargoPath = new TextBox(), bulge = new TextBox(), reserve = new TextBox();
    readonly TextBlock cargoMessage = new TextBlock(), dirtyIndicator = new TextBlock();
    readonly Button chooseCargo = new Button(), importCargo = new Button();
    bool cargoLoading, cargoDirty;
    int cargoGeneration;
    public class CargoRow : IDataErrorInfo
    {
        public CargoRow() {
            required = true;
        }
        public string sku {
            get;
            set;
        }
        public string lot {
            get;
            set;
        }
        public string quantity {
            get;
            set;
        }
        public string length_mm {
            get;
            set;
        }
        public string width_mm {
            get;
            set;
        }
        public string height_mm {
            get;
            set;
        }
        public string mass_kg {
            get;
            set;
        }
        public string max_above_kg {
            get;
            set;
        }
        public bool required {
            get;
            set;
        }
        public string row_key {
            get;
            set;
        }
        public string dimension_mode {
            get;
            set;
        }
        public object physical_bulge_faces_mm {
            get;
            set;
        }
        public object uncertainty_reserve_faces_mm {
            get;
            set;
        }
        public bool measurement_locked {
            get;
            set;
        }
        public string Error {
            get {
                return error;
            }
        }
        internal string field, error;
        public string ErrorField {
            get {
                return field;
            }
        }
        public string this[string name] {
            get {
                return name == field ? error : null;
            }
        }
        public Dictionary<string,object> Data() {
            var d=Args("sku",sku,"lot",lot,"quantity",quantity,"length_mm",length_mm,"width_mm",width_mm,"height_mm",height_mm,"mass_kg",mass_kg,"max_above_kg",max_above_kg,"required",required);
            if(!String.IsNullOrEmpty(row_key)) d["row_key"]=row_key;
            if(!String.IsNullOrEmpty(dimension_mode)) d["dimension_mode"]=dimension_mode;
            if(physical_bulge_faces_mm!=null)d["physical_bulge_faces_mm"]=physical_bulge_faces_mm;
            if(uncertainty_reserve_faces_mm!=null)d["uncertainty_reserve_faces_mm"]=uncertainty_reserve_faces_mm;
            return d;
        }
        public static CargoRow From(Dictionary<string,object> d) {
            bool b;
            Boolean.TryParse(S(d,"required"),out b);
            return new CargoRow {
                sku=S(d,"sku"),lot=S(d,"lot"),quantity=EditableNumber(S(d,"quantity")),length_mm=EditableNumber(S(d,"length_mm")),width_mm=EditableNumber(S(d,"width_mm")),height_mm=EditableNumber(S(d,"height_mm")),mass_kg=EditableNumber(S(d,"mass_kg")),max_above_kg=EditableNumber(S(d,"max_above_kg")),required=b,row_key=S(d,"row_key"),dimension_mode=S(d,"dimension_mode"),physical_bulge_faces_mm=V(d,"physical_bulge_faces_mm"),uncertainty_reserve_faces_mm=V(d,"uncertainty_reserve_faces_mm"),measurement_locked=String.Equals(S(d,"measurement_locked"),"True",StringComparison.OrdinalIgnoreCase)
            }
            ;
        }
    }
    static void AddColumn(DataGrid grid,string label,string property,double width) {
        var binding=new Binding(property) {
            Mode=BindingMode.TwoWay, UpdateSourceTrigger=UpdateSourceTrigger.LostFocus
        }
        ;
        var col=new DataGridTextColumn {
            Header=label, Binding=binding, Width=new DataGridLength(width)
        }
        ;
        var style=new Style(typeof(DataGridCell));
        style.Setters.Add(new Setter(Control.PaddingProperty,new Thickness(5,4,5,3)));
        style.Setters.Add(new Setter(Control.BorderThicknessProperty,new Thickness(0)));
        var invalid=new DataTrigger {
            Binding=new Binding("ErrorField"), Value=property
        }
        ;
        invalid.Setters.Add(new Setter(Control.BackgroundProperty,Brush("#FFE5E2")));
        invalid.Setters.Add(new Setter(FrameworkElement.ToolTipProperty,new Binding("Error")));
        style.Triggers.Add(invalid);
        col.CellStyle=style;
        grid.Columns.Add(col);
    }
    static StackPanel Horizontal() {
        return new StackPanel {
            Orientation=Orientation.Horizontal
        }
        ;
    }
    public MainWindow() {
        Title="Container Lab Desktop";
        Width=1080;
        Height=550;
        MinWidth=800;
        MinHeight=440;
        Background=Brush("#F1F6F6");
        FontFamily=new FontFamily("Segoe UI");
        WindowStartupLocation=WindowStartupLocation.CenterScreen;
        var root=new Grid {
            Margin=new Thickness(8)
        }
        ;
        root.ColumnDefinitions.Add(new ColumnDefinition {
            Width=new GridLength(190)
        }
        );
        root.ColumnDefinitions.Add(new ColumnDefinition());
        Content=root;
#if DESKTOP_D8
        d8Root=root;
#endif
        BuildLibrary(root);
        BuildEditor(root);
#if DESKTOP_D8
        ShowLibrary();
#endif
        Closed+=delegate {
            cancellation.Cancel();
        }
        ;
        SetEnabled();
        Loaded+=async delegate {
            await Refresh(null);
        }
        ;
    }
    void BuildLibrary(Grid root)
    {
        var left=new StackPanel {
            Margin=new Thickness(0,0,8,0)
        }
        ;
        var leftScroll=new ScrollViewer {
            VerticalScrollBarVisibility=ScrollBarVisibility.Auto, Content=left
        }
        ;
        root.Children.Add(leftScroll);
#if DESKTOP_D8
        BuildD8LibraryHeader(left);
#else
        left.Children.Add(T("CONTAINER LAB",17,teal));
#endif
#if DESKTOP_D6
        var help = new Button();
        Setup(help,"Trợ giúp và phiên bản","HelpAbout",false);
        help.Click += delegate { DesktopSupport.Show(this); };
        left.Children.Add(help);
#endif
        Input(newName,"LotName");
        left.Children.Add(newName);
        Setup(create,"+ Tạo lô","CreateLot",true);
        create.Click+=Create;
        left.Children.Add(create);
        Label(left,"Tìm lô");
        Input(search,"SearchLots");
        left.Children.Add(search);
        search.TextChanged+=async delegate {
#if DESKTOP_D8
            if(!loading)await Refresh(SelectedLibraryId());
#else
            if(!loading)await Refresh(current==null?null:S(current,"id"));
#endif
        }
        ;
        Id(lots,"LotList");
        lots.DisplayMemberPath="Label";
        lots.Height=150;
        lots.SelectionChanged+=Select;
        left.Children.Add(lots);
#if DESKTOP_D8
        BuildD8LibraryActions(left);
#endif
        Setup(clone,"Nhân bản","CloneLot",false);
        clone.Click+=Clone;
        left.Children.Add(clone);
        #if DESKTOP_D5
        BuildTransfer(left);
        #endif
        var side=new Expander {
            Header="Lịch sử và hồ sơ cũ",Margin=new Thickness(0,6,0,0)
        }
        ;
        left.Children.Add(side);
        var sp=new StackPanel();
        side.Content=sp;
        runs.Height=70;
        runs.DisplayMemberPath="Label";
        Id(runs,"RunList");
        runs.SelectionChanged+=SelectRun;
        sp.Children.Add(runs);
        Id(result,"ResultText");
        result.TextWrapping=TextWrapping.Wrap;
        runDetails.MaxHeight=70;
        Id(runDetails,"RunDetails");
        sp.Children.Add(runDetails);
        Input(importPath,"ImportPath");
        sp.Children.Add(importPath);
        var bdir=new Button();
        Setup(bdir,"Chọn thư mục","BrowseImport",false);
        bdir.Click+=Browse;
        sp.Children.Add(bdir);
        Setup(importD1,"Nhập D1","ImportD1",false);
        importD1.Click+=ImportD1;
        sp.Children.Add(importD1);
        Setup(importLegacy,"Nhập hồ sơ cũ","ImportLegacy",false);
        importLegacy.Click+=ImportLegacy;
        sp.Children.Add(importLegacy);
        Id(report,"ImportReport");
        sp.Children.Add(report);
    }
    void BuildEditor(Grid root)
    {
        var main=new Grid();
#if DESKTOP_D8
        d8Editor=main;
#endif
        Grid.SetColumn(main,1);
        root.Children.Add(main);
        main.RowDefinitions.Add(new RowDefinition {
            Height=GridLength.Auto
        }
        );
        main.RowDefinitions.Add(new RowDefinition {
            Height=new GridLength(1,GridUnitType.Star)
        }
        );
        main.RowDefinitions.Add(new RowDefinition {
            Height=GridLength.Auto
        }
        );
        var top=new StackPanel();
        main.Children.Add(top);
#if DESKTOP_D8
        var back=new Button(); Setup(back,"← Thư viện lô","BackToLibrary",false);
        back.Click+=delegate { ShowLibrary(); }; top.Children.Add(back);
#endif
        Id(title,"CurrentLot");
        title.FontSize=17;
        title.Foreground=ink;
        top.Children.Add(title);
        var bar=Horizontal();
        top.Children.Add(bar);
        bar.Children.Add(T("Tên lô",12,muted));
        Input(draftName,"DraftName");
        draftName.Width=125;
        bar.Children.Add(draftName);
        bar.Children.Add(T(" Container ",12,muted));
        preset.Width=115;
        Id(preset,"ContainerPreset");
        preset.SelectionChanged+=delegate {
            if(!cargoLoading)MarkCargoDirty();
        }
        ;
        bar.Children.Add(preset);
        bar.Children.Add(T(" Tải kg ",12,muted));
        Input(payload,"DraftPayloadKg");
        payload.Width=68;
        bar.Children.Add(payload);
        Setup(save,"Lưu bản nháp","SaveDraft",false);
        save.Click+=SaveCargo;
        bar.Children.Add(save);
        Setup(solve,"Tính phương án","SolveSample",true);
        solve.Click+=SolveCargo;
        bar.Children.Add(solve);
#if DESKTOP_D4
        AddD4Controls(bar);
#endif
        var bar2=Horizontal();
        top.Children.Add(bar2);
        bar2.Children.Add(T("Chế độ ",12,muted));
        goal.Width=190;
        Id(goal,"GoalMode");
        goal.Items.Add("Xếp đủ tất cả");
        goal.Items.Add("Xếp một phần");
        goal.SelectionChanged+=delegate {
            if(cargo.Columns.Count>8)cargo.Columns[8].IsReadOnly=goal.SelectedIndex!=1;
            if(goal.SelectedIndex==0)AllRequired();
            if(!cargoLoading)MarkCargoDirty();
        }
        ;
        bar2.Children.Add(goal);
        bar2.Children.Add(T("  Tệp ",12,muted));
        Input(cargoPath,"CargoImportPath");
#if DESKTOP_D9
        AutomationProperties.SetName(preset,"Loại container");
        AutomationProperties.SetName(payload,"Tải cho phép, kilôgam");
        AutomationProperties.SetName(goal,"Chế độ xếp hàng");
        AutomationProperties.SetName(cargoPath,"Đường dẫn tệp hàng hóa");
        cargoPath.TextChanged+=delegate { UpdateSelectedCargoFile(); };
#endif
        cargoPath.Width=200;
        bar2.Children.Add(cargoPath);
        Setup(chooseCargo,"Chọn tệp","BrowseCargo",false);
        chooseCargo.Click+=BrowseCargo;
        bar2.Children.Add(chooseCargo);
        Setup(importCargo,"Nhập danh sách","ImportCargo",false);
        importCargo.Click+=ImportCargo;
        bar2.Children.Add(importCargo);
        var template=new Button();
        Setup(template,"Lưu mẫu Excel","SaveCargoTemplate",false);
        template.Click+=SaveTemplate;
        bar2.Children.Add(template);
#if DESKTOP_D9
        top.Children.Add(selectedCargoFile);
        Id(selectedCargoFile,"CargoSelectedFile");
        UpdateSelectedCargoFile();
#endif
        top.Children.Add(new TextBlock {
            Text="Danh sách hàng · dán nhiều dòng từ Excel để thay bảng", FontSize=14, FontWeight=FontWeights.SemiBold, Foreground=ink, Margin=new Thickness(0,5,0,2)
        }
        );
        cargo.AutoGenerateColumns=false;
        cargo.CanUserAddRows=true;
        cargo.CanUserDeleteRows=true;
        cargo.ItemsSource=cargoRows;
        cargo.Margin=new Thickness(0,3,0,3);
        cargo.Background=Brushes.White;
        cargo.BorderBrush=Brush("#DCE8E8");
        cargo.GridLinesVisibility=DataGridGridLinesVisibility.Horizontal;
        cargo.HorizontalGridLinesBrush=Brush("#E4EDED");
        cargo.RowBackground=Brushes.White;
        cargo.AlternatingRowBackground=Brush("#F6FAFA");
        cargo.AlternationCount=2;
        cargo.RowHeight=30;
        cargo.ColumnHeaderHeight=32;
        cargo.FontSize=13;
        var headerStyle=new Style(typeof(System.Windows.Controls.Primitives.DataGridColumnHeader));
        headerStyle.Setters.Add(new Setter(BackgroundProperty,Brush("#E4F0EF")));
        headerStyle.Setters.Add(new Setter(ForegroundProperty,ink));
        headerStyle.Setters.Add(new Setter(Control.PaddingProperty,new Thickness(6,4,6,4)));
        headerStyle.Setters.Add(new Setter(Control.FontWeightProperty,FontWeights.SemiBold));
        cargo.ColumnHeaderStyle=headerStyle;
        var cellStyle=new Style(typeof(DataGridCell));
        cellStyle.Setters.Add(new Setter(Control.PaddingProperty,new Thickness(5,4,5,3)));
        cellStyle.Setters.Add(new Setter(Control.BorderThicknessProperty,new Thickness(0)));
        cargo.CellStyle=cellStyle;
        cargo.SelectionUnit=DataGridSelectionUnit.CellOrRowHeader;
        Id(cargo,"CargoGrid");
        AddColumn(cargo,"SKU","sku",100);
        AddColumn(cargo,"Lô","lot",85);
        AddColumn(cargo,"Số lượng","quantity",70);
        AddColumn(cargo,"Dài mm","length_mm",70);
        AddColumn(cargo,"Rộng mm","width_mm",70);
        AddColumn(cargo,"Cao mm","height_mm",70);
        AddColumn(cargo,"Kg/kiện","mass_kg",75);
        AddColumn(cargo,"Tải trên kg","max_above_kg",85);
        cargo.Columns.Add(new DataGridCheckBoxColumn {
            Header="Bắt buộc",Binding=new Binding("required") {
                Mode=BindingMode.TwoWay
            }
            ,Width=new DataGridLength(75),IsReadOnly=true
        }
        );
        cargo.BeginningEdit+=delegate(object sender, DataGridBeginningEditEventArgs e) {
#if DESKTOP_D8
            MarkCargoDirty();
#endif
            var row=e.Row.Item as CargoRow;
            if(row!=null) {
                row.field=null;
                row.error=null;
            }
        }
        ;
        cargo.ToolTip="Dán nhiều dòng thay toàn bộ bảng; thứ tự cột như mẫu Excel. Dán một ô trong khi sửa sẽ giữ cách dán thông thường.";
        cargo.CellEditEnding+=delegate(object sender, DataGridCellEditEndingEventArgs e) {
            if(e.EditAction==DataGridEditAction.Commit)MarkCargoDirty();
        }
        ;
        cargoRows.CollectionChanged+=delegate { if(!cargoLoading)MarkCargoDirty(); };
        cargo.PreviewKeyDown+=PasteCargo;
        cargo.CurrentCellChanged+=CargoSelected;
        Grid.SetRow(cargo,1);
        main.Children.Add(cargo);
        var foot=new StackPanel();
        Grid.SetRow(foot,2);
        main.Children.Add(foot);
        var advanced=new Expander {
            Header="Độ phồng / khoảng chừa (mm): X−, X+, Y−, Y+, Z−, Z+"
        }
        ;
        foot.Children.Add(advanced);
        var ap=Horizontal();
        advanced.Content=ap;
        mode.Width=115;
        mode.Items.Add("MEASURED");
        mode.Items.Add("NOMINAL");
        mode.Items.Add("CONSERVATIVE");
        mode.ToolTip="MEASURED giữ số đo đang có; NOMINAL là số danh nghĩa; CONSERVATIVE cộng độ phồng.";
        Id(mode,"DimensionMode");
        ap.Children.Add(mode);
        ap.Children.Add(T(" 6 mặt phồng ",12,muted));
        bulge.Width=140;
        Id(bulge,"BulgeFaces");
        ap.Children.Add(bulge);
        ap.Children.Add(T(" 6 mặt chừa ",12,muted));
        reserve.Width=140;
        Id(reserve,"ReserveFaces");
        ap.Children.Add(reserve);
        var apply=new Button();
        Setup(apply,"Áp dụng dòng","ApplyAdvanced",false);
        apply.Click+=ApplyAdvanced;
        ap.Children.Add(apply);
        Id(cargoMessage,"CargoError");
        cargoMessage.Foreground=Brushes.Firebrick;
        cargoMessage.TextWrapping=TextWrapping.Wrap;
        foot.Children.Add(cargoMessage);
        dirtyIndicator.Foreground=teal;
        Id(dirtyIndicator,"CargoDirty");
        foot.Children.Add(dirtyIndicator);
        result.Foreground=ink;
        foot.Children.Add(result);
        Id(status,"StatusText");
        status.Foreground=muted;
        status.TextWrapping=TextWrapping.Wrap;
        foot.Children.Add(status);
        Id(draftState,"DraftState");
        foot.Children.Add(draftState);
    }
    void MarkCargoDirty()
    {
        cargoDirty=true;
        dirtyIndicator.Text=cargoDirty ? "Bảng có thay đổi chưa lưu." : "";
    }
    void ClearCargoDirty()
    {
        cargoDirty=false;
        dirtyIndicator.Text=cargoDirty ? "Bảng có thay đổi chưa lưu." : "";
    }
    async void LoadCargo(Dictionary<string,object> lot) {
        if(lot==null)return;
        string id=S(lot,"id");
        int generation=++cargoGeneration;
        cargoLoading=true;
        SetEnabled();
        try {
            var r=await Call("cargo_open",Args("id",id));
            if(generation!=cargoGeneration||current==null||S(current,"id")!=id)return;
            cargoRows.Clear();
            foreach(object o in Items(V(r,"rows"))) {
                var d=D(o);
                if(d!=null)cargoRows.Add(CargoRow.From(d));
            }
            preset.Items.Clear();
            foreach(object o in Items(V(r,"presets")))preset.Items.Add(Convert.ToString(o));
            string p=S(lot,"preset");
            if(!preset.Items.Contains(p))preset.Items.Insert(0,p);
            preset.SelectedItem=p;
            goal.SelectedIndex=S(r,"goal_mode")=="BEST_FEASIBLE_PARTIAL"?1:0;
            ClearCargoDirty();
            cargoMessage.Text="";
        }
        catch(Exception ex) {
            if(generation==cargoGeneration)ShowError(ex);
        }
        finally {
            if(generation==cargoGeneration) {
                cargoLoading=false;
                SetEnabled();
            }
        }
    }
    async System.Threading.Tasks.Task<bool> PersistCargo() {
        if(!cargo.CommitEdit(DataGridEditingUnit.Cell,true) || !cargo.CommitEdit(DataGridEditingUnit.Row,true)) {
            cargoMessage.Text="Sửa ô đang nhập trước khi lưu hoặc tính.";
            return false;
        }
        var rows=new List<Dictionary<string,object>>();
        foreach(var row in cargoRows) {
            row.field=null;
            row.error=null;
            rows.Add(row.Data());
        }
        var a=Args("id",S(current,"id"),"expected_revision",V(current,"revision"),"name",draftName.Text.Trim(),"preset",Convert.ToString(preset.SelectedItem),"payload",payload.Text.Trim(),"goal_mode",goal.SelectedIndex==1?"BEST_FEASIBLE_PARTIAL":"CAN_ALL_FIT","rows",rows);
        var r=await D2Bridge.CallAsync("cargo_save",a,cancellation.Token);
        if(!String.Equals(S(r,"ok"),"True",StringComparison.OrdinalIgnoreCase)) {
            DisplayCargoError(r);
            return false;
        }
        DisplayLot(D(V(r,"lot")));
        await Refresh(S(current,"id"));
        ClearCargoDirty();
        status.Text="Đã lưu bản nháp.";
        return true;
    }
    async void SaveCargo(object sender,RoutedEventArgs e) {
        if(current==null||busy)return;
        busy=true;
        SetEnabled();
        try {
            await PersistCargo();
        }
        catch(Exception ex) {
            ShowError(ex);
        }
        finally {
            busy=false;
            SetEnabled();
        }
    }
    async void SolveCargo(object sender,RoutedEventArgs e) {
        if(current==null||busy)return;
        busy=true;
        SetEnabled();
        try {
            if(!await PersistCargo())return;
        }
        catch(Exception ex) {
            ShowError(ex);
            return;
        }
        finally {
            busy=false;
            SetEnabled();
        }
        Solve(sender,e);
    }
    void DisplayCargoError(Dictionary<string,object> r) {
        string msg=S(r,"error");
        cargoMessage.Text=msg;
#if DESKTOP_D9
        FocusCargoError(r);
#endif
        int n;
        if(Int32.TryParse(S(r,"row"),out n)&&n>0&&n<=cargoRows.Count&&S(r,"source")=="grid") {
            var row=cargoRows[n-1];
            row.field=S(r,"field");
            row.error=msg;
            cargo.Items.Refresh();
            cargo.SelectedItem=row;
            cargo.ScrollIntoView(row);
        }
    }
    async System.Threading.Tasks.Task Preview(Dictionary<string,object> args) {
        if(current==null||busy||cargoLoading)return;
        string id=S(current,"id");
        string revision=S(current,"revision");
        int generation=++cargoGeneration;
        busy=true;
        SetEnabled();
        try {
            var r=await D2Bridge.CallAsync("cargo_preview",args,cancellation.Token);
            if(generation!=cargoGeneration||current==null||S(current,"id")!=id||S(current,"revision")!=revision)return;
            if(!String.Equals(S(r,"ok"),"True",StringComparison.OrdinalIgnoreCase)) {
                DisplayCargoError(r);
                return;
            }
            cargoRows.Clear();
            foreach(object o in Items(V(r,"rows"))) {
                var d=D(o);
                if(d!=null)cargoRows.Add(CargoRow.From(d));
            }
            if(goal.SelectedIndex==0)AllRequired();
            MarkCargoDirty();
            cargoMessage.Text="";
            status.Text="Đã nhập danh sách. Lưu bản nháp để giữ thay đổi.";
        }
        catch(Exception ex) {
            ShowError(ex);
        }
        finally {
            busy=false;
            SetEnabled();
        }
    }
    async void PasteCargo(object sender,KeyEventArgs e) {
        if(e.Key==Key.V&&(Keyboard.Modifiers&ModifierKeys.Control)!=0&&Clipboard.ContainsText()) {
            string text=Clipboard.GetText();
            if(!text.Contains("\t")&&!text.Contains("\n")&&!text.Contains("\r"))return;
            e.Handled=true;
            await Preview(Args("paste",text));
        }
    }
    void BrowseCargo(object sender,RoutedEventArgs e) {
        var d=new Microsoft.Win32.OpenFileDialog {
            Filter="Excel và CSV (*.xlsx;*.csv)|*.xlsx;*.csv"
        }
        ;
        if(d.ShowDialog()==true)cargoPath.Text=d.FileName;
    }
    async void ImportCargo(object sender,RoutedEventArgs e) {
        if(current!=null)await Preview(Args("path",cargoPath.Text.Trim()));
    }
    void SaveTemplate(object sender,RoutedEventArgs e) {
        try {
            var d=new Microsoft.Win32.SaveFileDialog {
                FileName="mau-danh-sach-kien.xlsx",Filter="Excel (*.xlsx)|*.xlsx"
            }
            ;
            if(d.ShowDialog()==true) {
                File.Copy(Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"app","mau-danh-sach-kien.xlsx"),d.FileName,true);
                status.Text="Đã lưu tệp mẫu.";
            }
        }
        catch(Exception ex) {
            ShowError(ex);
        }
    }
    void AllRequired() {
        foreach(var row in cargoRows)row.required=true;
        cargo.Items.Refresh();
    }
    static string Faces(object value) {
        var a=new List<string>();
        foreach(object x in Items(value))a.Add(Convert.ToString(x,CultureInfo.InvariantCulture));
        return String.Join(",",a.ToArray());
    }
    void CargoSelected(object sender,EventArgs e) {
        var r=cargo.CurrentItem as CargoRow;
        if(r==null)return;
        mode.SelectedItem=r.dimension_mode;
        bulge.Text=Faces(r.physical_bulge_faces_mm);
        reserve.Text=Faces(r.uncertainty_reserve_faces_mm);
        if(bulge.Text.Length==0)bulge.Text="0,0,0,0,0,0";
        if(reserve.Text.Length==0)reserve.Text="0,0,0,0,0,0";
        if(mode.SelectedIndex<0)mode.SelectedItem="MEASURED";
    }
    void ApplyAdvanced(object sender,RoutedEventArgs e) {
        var r=cargo.CurrentItem as CargoRow;
        if(r==null)return;
        r.dimension_mode=Convert.ToString(mode.SelectedItem);
        r.physical_bulge_faces_mm=bulge.Text.Split(',');
        r.uncertainty_reserve_faces_mm=reserve.Text.Split(',');
        MarkCargoDirty();
        status.Text="Đã áp dụng cho dòng; lưu bản nháp.";
    }
}
