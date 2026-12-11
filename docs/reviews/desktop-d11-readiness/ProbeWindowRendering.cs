using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Windows;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Threading;

// Exercise the same installed window and its application-level resources.
// Change rendering only in this diagnostic process and close it afterwards.
public class ProbeWindowRendering
{
    [DllImport("user32.dll")] static extern bool PrintWindow(IntPtr h,IntPtr dc,uint flags);
    [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h,out Rect32 rect);
    struct Rect32 { public int left,top,right,bottom; }
    [STAThread]
    public static int Main(string[] args)
    {
        if(args[0]!="--child") {
            var domain=AppDomain.CreateDomain("installed",null,new AppDomainSetup {ApplicationBase=Path.GetFullPath(args[0])});
            var child=new List<string>(args); child.Insert(0,"--child");
            try { return domain.ExecuteAssembly(Assembly.GetExecutingAssembly().Location,child.ToArray()); }
            finally {AppDomain.Unload(domain);}
        }
        Environment.SetEnvironmentVariable("CONTAINER_LAB_TEST_LIBRARY_ID",args[2]);
        if(args[3]=="software") RenderOptions.ProcessRenderMode=RenderMode.SoftwareOnly;
        var package=Assembly.LoadFrom(Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"ContainerLab.exe"));
        var app=(Application)Activator.CreateInstance(package.GetType("DesktopApp",true));
        var window=(Window)Activator.CreateInstance(package.GetType("MainWindow",true));
        var timer=new DispatcherTimer {Interval=TimeSpan.FromSeconds(3)};
        timer.Tick+=delegate {
            timer.Stop();
            var hwnd=new WindowInteropHelper(window).Handle;
            Rect32 rect; GetWindowRect(hwnd,out rect);
            using(var bm=new Bitmap(rect.right-rect.left,rect.bottom-rect.top))
            using(var g=Graphics.FromImage(bm)){
                var dc=g.GetHdc();
                try {if(!PrintWindow(hwnd,dc,2))throw new InvalidDataException("PrintWindow");}
                finally {g.ReleaseHdc(dc);}
                bm.Save(args[4],ImageFormat.Png);
            }
            window.Close();
        };
        window.ContentRendered+=delegate {timer.Start();};
        return app.Run(window);
    }
}
