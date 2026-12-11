using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Security.Cryptography;
using System.Windows;
using System.Windows.Automation;
using System.Windows.Automation.Peers;
using System.Windows.Controls;
using System.Windows.Interop;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Threading;
using System.Web.Script.Serialization;

// Uses the installed view and its ordinary asynchronous result service. The
// hidden presentation source allows raster sampling without taking foreground.
public static class MeasureScene
{
    [STAThread]
    public static int Main(string[] args)
    {
        if (args[0] != "--child") {
            var setup = new AppDomainSetup { ApplicationBase = Path.GetFullPath(args[0]) };
            var domain = AppDomain.CreateDomain("installed-view", null, setup);
            var childArgs = new List<string>(args);
            childArgs.Insert(0, "--child");
            try { return domain.ExecuteAssembly(Assembly.GetExecutingAssembly().Location, childArgs.ToArray()); }
            finally { AppDomain.Unload(domain); }
        }
        string candidate = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "ContainerLab.exe");
        var json = new JavaScriptSerializer();
        var seed = json.Deserialize<Dictionary<string,object>>(File.ReadAllText(args[2]));
        using (var hash = SHA256.Create()) using (var file = File.OpenRead(candidate)) {
            if (BitConverter.ToString(hash.ComputeHash(file)).Replace("-", "").ToLowerInvariant() != (string)seed["app_sha256"])
                throw new InvalidDataException("Installed application hash mismatch");
        }
        Environment.SetEnvironmentVariable("CONTAINER_LAB_TEST_LIBRARY_ID", (string)seed["library"]);
        if(args.Length>7 && args[7]=="software") RenderOptions.ProcessRenderMode=RenderMode.SoftwareOnly;
        bool flat = args[3] == "flat";
        string run = (string)seed["run"], output = args[4];
        var history = new List<KeyValuePair<string,string>> { new KeyValuePair<string,string>(run,run) };
        var view = (UserControl)Activator.CreateInstance(Assembly.LoadFrom(candidate).GetType("D7ResultWorkspace", true),
            (string)seed["lot"], "100 cartons", run, history, "", false);
        double layoutWidth = args.Length > 5 ? Double.Parse(args[5]) : 1250;
        double layoutHeight = args.Length > 6 ? Double.Parse(args[6]) : 850;
        view.Width = layoutWidth;
        view.Height = layoutHeight;
        var settings = new HwndSourceParameters("Synthetic offscreen result") {
            Width = 1250, Height = 850, PositionX = -32000, PositionY = -32000,
            WindowStyle = unchecked((int)0x80000000), ExtendedWindowStyle = 0x08000000
        };
        using (var host = new HwndSource(settings)) {
            host.RootVisual = view;
            view.Measure(new Size(layoutWidth,layoutHeight));
            view.Arrange(new Rect(0,0,layoutWidth,layoutHeight));
            view.UpdateLayout();
            var summary = Find<TextBlock>(view, "D7Summary");
            var clock = Stopwatch.StartNew();
            while (!summary.Text.Contains("99/100") && clock.Elapsed.TotalSeconds < 20) Pump(20);
            if (!summary.Text.Contains("99/100")) throw new InvalidDataException("Saved result never became usable: " + summary.Text);
            view.UpdateLayout();
            var canvas = Find<Canvas>(view,"D7Scene");
            if (flat) Click(view,"CameraTop");
            Click(view,"D7FitCargo");
            view.UpdateLayout();
            var layout = new RenderTargetBitmap((int)layoutWidth,(int)layoutHeight,96,96,PixelFormats.Pbgra32);
            var page = new DrawingVisual();
            using(var drawing=page.RenderOpen()) {
                var bounds=new Rect(0,0,layoutWidth,layoutHeight);
                drawing.DrawRectangle(SystemColors.WindowBrush,null,bounds);
                drawing.DrawRectangle(new VisualBrush(view) { Stretch=Stretch.Fill },null,bounds);
            }
            layout.Render(page);
            var layoutPng = new PngBitmapEncoder();
            layoutPng.Frames.Add(BitmapFrame.Create(layout));
            using(var file=File.Create(Path.ChangeExtension(output,"layout.png"))) layoutPng.Save(file);
            Click(view,"D7Previous"); Click(view,"D7Previous"); Click(view,"D7Previous");
            var progress = Find<TextBlock>(view,"D7Progress");
            if (!progress.Text.Contains("96/99")) throw new InvalidDataException(progress.Text);
            view.UpdateLayout();
            var visual = new DrawingVisual();
            using (var ctx=visual.RenderOpen()) ctx.DrawRectangle(new VisualBrush(canvas),null,new Rect(0,0,800,320));
            Click(view,"D7Play");
            clock.Restart();
            long prior = 0;
            int samples = 0, changes = 0, maxColored = 0;
            var pixels = new byte[800*320*4];
            while (clock.ElapsedMilliseconds < 1900) {
                Pump(16);
                view.UpdateLayout();
                var image = new RenderTargetBitmap(800,320,96,96,PixelFormats.Pbgra32);
                image.Render(visual);
                if(samples == 0) {
                    var png = new PngBitmapEncoder();
                    png.Frames.Add(BitmapFrame.Create(image));
                    using(var file=File.Create(output)) png.Save(file);
                }
                image.CopyPixels(pixels,800*4,0);
                long fingerprint = 17;
                int colored = 0;
                for(int i=0;i<pixels.Length;i+=4) {
                    int b=pixels[i],g=pixels[i+1],r=pixels[i+2];
                    if ((r==95 && g==158 && b==160) || (r==70 && g==130 && b==180) || (r==32 && g==178 && b==170)) {
                        colored++; fingerprint=unchecked(fingerprint*31+i+r);
                    }
                }
                if(samples>0 && prior!=fingerprint) changes++;
                maxColored=Math.Max(maxColored,colored); prior=fingerprint; samples++;
            }
            double seconds=clock.Elapsed.TotalSeconds;
            Console.WriteLine(json.Serialize(new { app=seed["app_sha256"], run, flat, samples, distinct_transitions=changes,
                elapsed_s=seconds, observed_transitions_per_second=changes/seconds, max_colored_pixels=maxColored,
                final_progress=progress.Text, wpf_tier=RenderCapability.Tier>>16, scene_width=canvas.ActualWidth,
                scene_height=canvas.ActualHeight, canvas_focusable=canvas.Focusable,
                canvas_tab_stop=KeyboardNavigation.GetIsTabStop(canvas),
                canvas_automation_peer=UIElementAutomationPeer.CreatePeerForElement(canvas)!=null,
                capture="RenderTargetBitmap of installed view in separate hidden WPF host" }));
            ((IDisposable)view).Dispose();
            return changes>0 && maxColored>0 ? 0 : 2;
        }
    }
    static void Pump(int milliseconds)
    {
        var frame = new DispatcherFrame();
        var timer = new DispatcherTimer(DispatcherPriority.Background) { Interval = TimeSpan.FromMilliseconds(milliseconds) };
        timer.Tick += delegate { timer.Stop(); frame.Continue=false; };
        timer.Start(); Dispatcher.PushFrame(frame);
    }
    static T Find<T>(DependencyObject parent, string id) where T:DependencyObject
    {
        if (parent is T && AutomationProperties.GetAutomationId(parent)==id) return (T)parent;
        for(int i=0;i<VisualTreeHelper.GetChildrenCount(parent);i++) {
            var item=Find<T>(VisualTreeHelper.GetChild(parent,i),id);
            if(item!=null)return item;
        }
        return null;
    }
    static void Click(DependencyObject view,string id)
    {
        var button=Find<Button>(view,id);
        if(button==null || !button.IsEnabled)throw new InvalidDataException("Unavailable control: "+id);
        button.RaiseEvent(new RoutedEventArgs(Button.ClickEvent));
    }
}
