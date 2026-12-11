using System;
using System.Windows;
using System.Windows.Controls;
using Microsoft.Win32;

public partial class MainWindow
{
    readonly Button exportLot = new Button(), importLot = new Button(), backupLibrary = new Button(), restoreLibrary = new Button();
    readonly TextBlock transferStatus = new TextBlock();

    void BuildTransfer(Panel parent)
    {
        Label(parent, "CHUYỂN VÀ SAO LƯU");
        var note = T("Tệp chỉ chứa dữ liệu đã lưu. Phục hồi bổ sung lô còn thiếu, giữ nguyên lô đã có.", 11, muted);
        note.Margin = new Thickness(0, 2, 0, 1);
        parent.Children.Add(note);
        Setup(exportLot, "Xuất lô đang chọn", "ExportLot", false);
        Setup(importLot, "Nhập một lô", "ImportLot", false);
        Setup(backupLibrary, "Sao lưu cả thư viện", "BackupLibrary", false);
        Setup(restoreLibrary, "Phục hồi thư viện", "RestoreLibrary", false);
        exportLot.Click += async delegate { await Transfer("export_lot", true, true); };
        importLot.Click += async delegate { await Transfer("import_lot", false, true); };
        backupLibrary.Click += async delegate { await Transfer("backup_library", true, false); };
        restoreLibrary.Click += async delegate { await Transfer("restore_library", false, false); };
        parent.Children.Add(exportLot);
        parent.Children.Add(importLot);
        parent.Children.Add(backupLibrary);
        parent.Children.Add(restoreLibrary);
        transferStatus.TextWrapping = TextWrapping.Wrap;
        transferStatus.Foreground = ink;
        transferStatus.Margin = new Thickness(0, 5, 0, 0);
        Id(transferStatus, "TransferStatus");
        parent.Children.Add(transferStatus);
    }

    void SetTransferEnabled()
    {
        exportLot.IsEnabled = !busy && current != null && !cargoLoading;
        importLot.IsEnabled = backupLibrary.IsEnabled = restoreLibrary.IsEnabled = !busy && !cargoLoading;
    }

    async System.Threading.Tasks.Task Transfer(string action, bool saving, bool oneLot)
    {
        string path;
        string filter = oneLot ? "Tệp lô Container Lab (*.cllot)|*.cllot" : "Bản sao thư viện Container Lab (*.clbackup)|*.clbackup";
        if (saving)
        {
            var dialog = new SaveFileDialog { Filter = filter, DefaultExt = oneLot ? ".cllot" : ".clbackup", AddExtension = true, OverwritePrompt = true,
                Title = oneLot ? "Xuất lô đã lưu" : "Sao lưu thư viện" };
            if (dialog.ShowDialog(this) != true) return;
            path = dialog.FileName;
        }
        else
        {
            var dialog = new OpenFileDialog { Filter = filter, CheckFileExists = true, Multiselect = false,
                Title = oneLot ? "Nhập một lô" : "Phục hồi thư viện" };
            if (dialog.ShowDialog(this) != true) return;
            path = dialog.FileName;
        }
        busy = true;
        SetEnabled();
        try
        {
            var args = action == "export_lot" ? Args("id", S(current, "id"), "path", path) : Args("path", path);
            var answer = await Call(action, args);
            if (action == "export_lot") transferStatus.Text = "Đã xuất lô đã lưu.";
            else if (action == "backup_library") transferStatus.Text = "Đã sao lưu " + S(answer, "lots") + " lô.";
            else
            {
                int inserted = Convert.ToInt32(V(answer, "inserted"));
                int skipped = Convert.ToInt32(V(answer, "skipped"));
                transferStatus.Text = oneLot
                    ? (inserted > 0 ? "Đã nhập một lô." : "Lô này đã có; không thêm bản sao.")
                    : "Đã phục hồi " + inserted + " lô; giữ nguyên " + skipped + " lô đã có.";
#if DESKTOP_D8
                bool dirty = DraftIsDirty();
#else
                bool dirty = current != null && (cargoDirty || draftName.Text.Trim() != S(current, "name") ||
                    !SamePayload(payload.Text.Trim(), S(current, "payload")));
#endif
                if (oneLot && !dirty)
                {
                    string importedId = S(answer, "id");
                    loading = true;
                    try { search.Text = ""; }
                    finally { loading = false; }
                    var opened = await Call("open", Args("id", importedId));
                    DisplayLot(D(V(opened, "lot")));
                    await Refresh(importedId);
                    transferStatus.Text += " Đã mở lô này.";
                }
                else
                {
                    if (inserted > 0) await Refresh(current == null ? null : S(current, "id"));
                    if (oneLot && dirty) transferStatus.Text += " Bản đang sửa được giữ; xóa ô tìm kiếm để tìm lô vừa nhập trong danh sách.";
                }
            }
        }
        catch (Exception e)
        {
#if DESKTOP_D6
            if (!(e is OperationCanceledException)) DesktopSupport.Record("transfer", "TRANSFER_FAILED");
#endif
            if (!(e is OperationCanceledException)) transferStatus.Text = "Không thể hoàn tất: " + e.Message;
        }
        finally
        {
            busy = false;
            SetEnabled();
        }
    }
}
