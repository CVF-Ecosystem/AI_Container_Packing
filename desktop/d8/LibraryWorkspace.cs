using System;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;

public partial class MainWindow
{
    Grid d8Root, d8Editor;
    readonly TextBlock libraryEmpty = new TextBlock();
    readonly Button openLibraryLot = new Button();
    string SelectedLibraryId() { var row=lots.SelectedItem as Row; return row==null ? (current==null ? null : S(current,"id")) : row.Id; }
    void BuildD8LibraryHeader(Panel parent)
    {
        var heading=T("Thư viện lô",23,ink); heading.FontWeight=FontWeights.SemiBold; Id(heading,"LibraryHeading"); parent.Children.Add(heading);
        Label(parent,"Tên lô mới");
    }
    void BuildD8LibraryActions(Panel parent)
    {
        libraryEmpty.TextWrapping=TextWrapping.Wrap; libraryEmpty.Foreground=muted; Id(libraryEmpty,"LibraryEmptyState"); parent.Children.Add(libraryEmpty);
        var libraryStatus=new TextBlock { TextWrapping=TextWrapping.Wrap, Foreground=muted };
        libraryStatus.SetBinding(TextBlock.TextProperty,new System.Windows.Data.Binding("Text") { Source=status });
        Id(libraryStatus,"LibraryStatus"); parent.Children.Add(libraryStatus);
        var actions=new WrapPanel(); parent.Children.Add(actions);
        Setup(openLibraryLot,"Mở lô","OpenLot",true); actions.Children.Add(openLibraryLot);
        openLibraryLot.Click+=async delegate { await OpenSelectedLot(); };
        lots.MouseDoubleClick+=async delegate { await OpenSelectedLot(); };
        lots.KeyDown+=async delegate(object sender,KeyEventArgs e) { if(e.Key==Key.Enter) { e.Handled=true; await OpenSelectedLot(); } };
        var clear=new Button(); Setup(clear,"Xóa tìm kiếm","ClearSearch",false); actions.Children.Add(clear);
        clear.Click+=delegate { search.Text=""; search.Focus(); };
        var refresh=new Button(); Setup(refresh,"Làm mới","RefreshLots",false); actions.Children.Add(refresh);
        refresh.Click+=async delegate { await Refresh(SelectedLibraryId()); };
    }
    async System.Threading.Tasks.Task UpdateLibraryEmptyState(string query,int count,int generation)
    {
        if(count>0) { libraryEmpty.Text=""; return; }
        if(query.Length==0) { libraryEmpty.Text="Chưa có lô nào. Nhập tên và chọn Tạo lô để bắt đầu."; return; }
        var all=await Call("list",Args("query",""));
        if(generation!=searchGeneration)return;
        bool any=false; foreach(object item in Items(V(all,"lots"))) { any=true; break; }
        libraryEmpty.Text=any ? "Không tìm thấy lô phù hợp. Hãy xóa hoặc đổi từ tìm kiếm." : "Chưa có lô nào. Nhập tên và chọn Tạo lô để bắt đầu.";
    }
    void ShowLibrary()
    {
        d8Editor.Visibility=Visibility.Collapsed;
        d8Root.ColumnDefinitions[0].Width=new GridLength(1,GridUnitType.Star);
        d8Root.ColumnDefinitions[1].Width=new GridLength(0);
    }
    void ShowEditor()
    {
        d8Root.ColumnDefinitions[0].Width=new GridLength(190);
        d8Root.ColumnDefinitions[1].Width=new GridLength(1,GridUnitType.Star);
        d8Editor.Visibility=Visibility.Visible;
    }
    bool DraftIsDirty()
    {
        return current!=null && (cargoDirty || draftName.Text.Trim()!=S(current,"name") || !SamePayload(payload.Text.Trim(),S(current,"payload")));
    }
    async System.Threading.Tasks.Task<bool> ConfirmDraftNavigation()
    {
        if(current==null) return true;
        if(!cargo.CommitEdit(DataGridEditingUnit.Cell,true) || !cargo.CommitEdit(DataGridEditingUnit.Row,true)) { cargoMessage.Text="Sửa ô đang nhập trước khi chuyển lô."; ShowEditor(); cargo.Focus(); return false; }
        if(!DraftIsDirty())return true;
        var prompt=new Window { Owner=this, Title="Bản nháp chưa lưu", Width=410, Height=170, WindowStartupLocation=WindowStartupLocation.CenterOwner, ResizeMode=ResizeMode.NoResize, ShowInTaskbar=false };
        var panel=new StackPanel { Margin=new Thickness(15) }; prompt.Content=panel;
        panel.Children.Add(T("Bạn muốn làm gì với thay đổi chưa lưu?",15,ink));
        var buttons=new WrapPanel { Margin=new Thickness(0,12,0,0) }; panel.Children.Add(buttons);
        int choice=0;
        var saveChoice=new Button(); Setup(saveChoice,"Lưu","DraftSave",true); buttons.Children.Add(saveChoice); saveChoice.Click+=delegate { choice=1; prompt.Close(); };
        var discard=new Button(); Setup(discard,"Bỏ thay đổi","DraftDiscard",false); buttons.Children.Add(discard); discard.Click+=delegate { choice=2; prompt.Close(); };
        var cancel=new Button(); Setup(cancel,"Quay lại","DraftCancel",false); buttons.Children.Add(cancel); cancel.Click+=delegate { prompt.Close(); };
        prompt.ShowDialog();
        if(choice==0) { ShowEditor(); return false; }
        if(choice==2) return true;
        busy=true; SetEnabled();
        bool saved=false;
        try { saved=await PersistCargo(); }
        catch(Exception ex) { ShowError(ex); }
        finally { busy=false; SetEnabled(); }
        if(!saved) { ShowEditor(); cargo.Focus(); }
        return saved;
    }
    async System.Threading.Tasks.Task OpenSelectedLot()
    {
        if(busy||cargoLoading)return;
        var row=lots.SelectedItem as Row; if(row==null)return;
        if(current!=null && S(current,"id")==row.Id) { ShowEditor(); return; }
        if(!await ConfirmDraftNavigation())return;
        busy=true; SetEnabled();
        try { var r=await Call("open",Args("id",row.Id)); DisplayLot(D(V(r,"lot"))); status.Text="Đã mở lô."; ShowEditor(); }
        catch(Exception ex) { ShowError(ex); ShowEditor(); }
        finally { busy=false; SetEnabled(); }
    }
}
