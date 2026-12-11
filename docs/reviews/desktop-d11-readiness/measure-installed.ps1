param([Parameter(Mandatory)][string]$Seed, [Parameter(Mandatory)][string]$Shortcut, [switch]$Flat)
. (Join-Path $PSScriptRoot '../desktop-d10-comparison/installed-result-window.ps1')
Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies 'System.Drawing.Common','System.Drawing.Primitives','System.Private.Windows.Core','System.Private.Windows.GdiPlus','System.Threading.Thread' -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class BenchWindow {
    [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint flags);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    public static double[] Sample(IntPtr h, int xScreen, int yScreen, int width, int height, int duration, string screenshot) {
        int samples=0, changes=0, maxBody=0;
        long previous=0;
        var clock=System.Diagnostics.Stopwatch.StartNew();
        using(var image=new System.Drawing.Bitmap(width,height))
        using(var graphics=System.Drawing.Graphics.FromImage(image)){
            var bounds=new System.Drawing.Rectangle(0,0,width,height);
            var bytes=new byte[width*height*4];
            while(clock.ElapsedMilliseconds<duration){
                if(GetForegroundWindow()!=h) throw new Exception("Benchmark lost foreground");
                graphics.CopyFromScreen(xScreen,yScreen,0,0,new System.Drawing.Size(width,height));
                if(samples==0) image.Save(screenshot,System.Drawing.Imaging.ImageFormat.Png);
                var locked=image.LockBits(bounds,System.Drawing.Imaging.ImageLockMode.ReadOnly,System.Drawing.Imaging.PixelFormat.Format32bppArgb);
                try { Marshal.Copy(locked.Scan0,bytes,0,bytes.Length); }
                finally { image.UnlockBits(locked); }
                long hash=17; int body=0;
                for(int y=0;y<height;y+=2) for(int x=0;x<width;x+=2){
                    int i=(y*width+x)*4, b=bytes[i], g=bytes[i+1], r=bytes[i+2];
                    if((r==95 && g==158 && b==160) || (r==70 && g==130 && b==180) || (r==32 && g==178 && b==170)) {
                        hash=unchecked(hash*31+i+r); body++;
                    }
                }
                if(samples>0 && hash!=previous) changes++;
                samples++; previous=hash; maxBody=Math.Max(maxBody,body);
                System.Threading.Thread.Sleep(4);
            }
        }
        return new double[]{samples,changes,clock.Elapsed.TotalSeconds,maxBody};
    }
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left,Top,Right,Bottom; }
    [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h,out RECT r);
    [DllImport("user32.dll")] public static extern IntPtr SetThreadDpiAwarenessContext(IntPtr context);
}
'@

Invoke-InstalledResult $Seed $Shortcut {
    $window.GetCurrentPattern([Windows.Automation.WindowPattern]::Pattern).SetWindowVisualState([Windows.Automation.WindowVisualState]::Maximized)
    Start-Sleep -Milliseconds 650
    $detail=Ready 'D7Detail'
    $gridPattern=$grid.GetCurrentPattern([Windows.Automation.GridPattern]::Pattern)
    $watch.Restart()
    $cell=$gridPattern.GetItem(1,0)
    $row=[Windows.Automation.TreeWalker]::ControlViewWalker.GetParent($cell)
    $row.GetCurrentPattern([Windows.Automation.SelectionItemPattern]::Pattern).Select()
    $selection=WaitFor {$t=$detail.Current.Name; if ($t.StartsWith($data.probe_uid)) {$t}} 'second carton selected'
    $selectMs=$watch.Elapsed.TotalMilliseconds
    $yaw=Ready 'D7Yaw'
    $range=$yaw.GetCurrentPattern([Windows.Automation.RangeValuePattern]::Pattern)
    $watch.Restart()
    $range.SetValue(10)
    WaitFor { $range.Current.Value -eq 10 -and $detail.Current.Name -eq $selection } 'camera and selection' | Out-Null
    $yawMs=$watch.Elapsed.TotalMilliseconds
    if ($Flat) {
        Click 'CameraTop'
        if (!(Ready 'CameraStatus').Current.Name.Contains('X/Y') -or $detail.Current.Name -ne $selection) {throw 'Top-view fallback lost the selected UID'}
    }
    $progress=Ready 'D7Progress'
    # Sample actual carton pixels during a dense part of playback. This is a
    # lower bound on distinct frames observed with the capture overhead.
    for ($i=0;$i -lt 3;$i++) { Click 'D7Previous' }
    WaitFor { $progress.Current.Name -match '96/99' } '96 cartons placed' | Out-Null
    $playButton=Ready 'D7Play'
    [void](New-Object -ComObject WScript.Shell).AppActivate($proc.Id)
    $playButton.SetFocus()
    Start-Sleep -Milliseconds 300
    Click 'D7Play'
    $bounds=$window.Current.BoundingRectangle
    $capture=Join-Path (Split-Path -Parent (Resolve-Path $Seed)) ($data.edition+'-dense-'+[int][bool]$Flat+'.png')
    $frames=[BenchWindow]::Sample($proc.MainWindowHandle,[int]$bounds.X+10,[int]$bounds.Y+42,[int]$bounds.Width-20,[int]$bounds.Height-55,1800,$capture)
    if ((Ready 'D7Play').Current.Name -like '*Tạm dừng*') {Click 'D7Play'}
    Click 'D7Reset'
    Click 'D7Play'
    $watch.Restart()
    $steps=New-Object 'System.Collections.Generic.List[string]'
    do {
        $s=$progress.Current.Name
        if (!$steps.Contains($s)) {$steps.Add($s)}
        Start-Sleep -Milliseconds 60
    } while ($watch.Elapsed.TotalSeconds -lt 2)
    Click 'D7Play'
    $rect=New-Object BenchWindow+RECT
    [void][BenchWindow]::GetClientRect($proc.MainWindowHandle,[ref]$rect)
    $dpi=[BenchWindow]::GetDpiForWindow($proc.MainWindowHandle)
    $report=[ordered]@{projected_fallback=[bool]$Flat;app_sha256=$data.app_sha256;run=$data.run;summary=$summary;selected=$selection;
        view_ready_s=[math]::Round($selectable,3);selection_ms=[math]::Round($selectMs,1);yaw_ack_ms=[math]::Round($yawMs,1);
        playback_states=@($steps.ToArray()); dense_samples=$frames[0];dense_distinct_transitions=$frames[1];dense_sample_s=$frames[2];dense_max_colored_samples=$frames[3];dpi=$dpi;client_dip=@([math]::Round($rect.Right*96/$dpi),[math]::Round($rect.Bottom*96/$dpi));
        high_contrast=[System.Windows.SystemParameters]::HighContrast;wpf_test_process_render_tier=([System.Windows.Media.RenderCapability]::Tier -shr 16)}
    $report | ConvertTo-Json -Depth 5
}
