using System;
using System.Collections.Generic;
using System.IO;
using System.Windows.Controls;
using System.Windows.Threading;

public partial class MainWindow
{
    readonly TextBlock selectedCargoFile = new TextBlock { TextWrapping=System.Windows.TextWrapping.Wrap, Foreground=muted };
    void UpdateSelectedCargoFile()
    {
        string path=cargoPath.Text.Trim();
        try { selectedCargoFile.Text=path.Length==0 ? "Chưa chọn tệp." : "Tệp đã chọn: "+Path.GetFileName(path); }
        catch(ArgumentException) { selectedCargoFile.Text="Đường dẫn tệp không hợp lệ."; }
    }
    void FocusCargoError(Dictionary<string,object> response)
    {
        string source=S(response,"source"), field=S(response,"field"); int rowNumber;
        Int32.TryParse(S(response,"row"),out rowNumber);
        Dispatcher.BeginInvoke(DispatcherPriority.ContextIdle,new Action(delegate {
            if(source=="file") { chooseCargo.Focus(); return; }
            if(source=="paste") { cargo.Focus(); return; }
            if(field=="preset") { preset.Focus(); return; }
            if(field=="payload") { payload.Focus(); payload.SelectAll(); return; }
            if(field=="goal_mode") { goal.Focus(); return; }
            string[] fields={"sku","lot","quantity","length_mm","width_mm","height_mm","mass_kg","max_above_kg","required"};
            int column=Array.IndexOf(fields,field);
            if(rowNumber>0 && rowNumber<=cargoRows.Count && column>=0 && column<cargo.Columns.Count) {
                var item=cargoRows[rowNumber-1]; cargo.SelectedItem=item;
                cargo.CurrentCell=new DataGridCellInfo(item,cargo.Columns[column]);
                cargo.ScrollIntoView(item,cargo.Columns[column]); cargo.Focus();
                cargo.BeginEdit(); return;
            }
            cargo.Focus();
        }));
    }
}
