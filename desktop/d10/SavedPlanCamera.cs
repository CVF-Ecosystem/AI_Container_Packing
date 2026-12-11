#if DESKTOP_D10
using System;
using System.Windows;
using System.Windows.Automation;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Shapes;

public partial class D7ResultWorkspace
{
    readonly TextBlock cameraStatus = new TextBlock { Margin = new Thickness(3), TextWrapping = TextWrapping.Wrap };
    Point dragStart;
    double startYaw, startPitch;
    bool movingCamera, settingCamera, flatCamera, pressedInScene;

    void AddSavedCamera(Panel controls)
    {
        yaw.Minimum = -180;
        yaw.Value = 35;
        pitch.Minimum = -89;
        pitch.Maximum = 90;
        var initial = Button("Góc ban đầu", "CameraHome");
        var door = Button("Từ cửa", "CameraDoor");
        var top = Button("Từ trên · 2D", "CameraTop");
        initial.Click += delegate { SetCamera(35, 30, 1, false); };
        door.Click += delegate { SetCamera(90, 0, 1, true); };
        top.Click += delegate { SetCamera(0, 90, 1, true); };
        controls.Children.Add(initial);
        controls.Children.Add(door);
        controls.Children.Add(top);
        Id(cameraStatus, "CameraStatus");
        controls.Children.Add(cameraStatus);
        cameraStatus.Text = "Kéo để xoay · Lăn chuột để thu phóng.";
        AutomationProperties.SetName(yaw, "Góc xoay ngang");
        AutomationProperties.SetName(pitch, "Góc nhìn dọc");
        AutomationProperties.SetName(zoom, "Độ phóng đại");
        canvas.PreviewMouseLeftButtonDown += delegate(object sender, MouseButtonEventArgs e) {
            dragStart = e.GetPosition(canvas);
            pressedInScene = true;
            startYaw = yaw.Value;
            startPitch = pitch.Value;
            movingCamera = false;
        };
        canvas.PreviewMouseMove += delegate(object sender, MouseEventArgs e) {
            if (e.LeftButton != MouseButtonState.Pressed) { pressedInScene = false; return; }
            if (!pressedInScene) return;
            var p = e.GetPosition(canvas);
            double dx = p.X - dragStart.X, dy = p.Y - dragStart.Y;
            if (!movingCamera && Math.Abs(dx) < SystemParameters.MinimumHorizontalDragDistance &&
                Math.Abs(dy) < SystemParameters.MinimumVerticalDragDistance) return;
            if (!movingCamera && !canvas.CaptureMouse()) return;
            movingCamera = true;
            SetCamera((((startYaw + dx * 0.5 + 180) % 360 + 360) % 360) - 180,
                      Math.Max(pitch.Minimum, Math.Min(pitch.Maximum, startPitch - dy * 0.4)), zoom.Value, false);
            e.Handled = true;
        };
        canvas.PreviewMouseLeftButtonUp += delegate {
            movingCamera = false;
            pressedInScene = false;
            if (canvas.IsMouseCaptured) canvas.ReleaseMouseCapture();
        };
        canvas.PreviewMouseWheel += delegate(object sender, MouseWheelEventArgs e) {
            zoom.Value = Math.Max(zoom.Minimum, Math.Min(zoom.Maximum, zoom.Value * Math.Pow(1.15, e.Delta / 120.0)));
            e.Handled = true;
        };
        yaw.ValueChanged += delegate { if (!settingCamera) LeaveFlatCamera(); };
        pitch.ValueChanged += delegate { if (!settingCamera) LeaveFlatCamera(); };
        if (SystemParameters.HighContrast) {
            notice.Foreground = SystemColors.WindowTextBrush;
            canvas.Background = SystemColors.WindowBrush;
        }
    }

    Point ProjectSavedPoint(Point3 p, double azimuth, double elevation)
    {
        double horizontal = p.x * Math.Cos(azimuth) + p.y * Math.Sin(azimuth);
        double inward = p.x * Math.Sin(azimuth) - p.y * Math.Cos(azimuth);
        return new Point(horizontal, -inward * Math.Sin(elevation) - p.z * Math.Cos(elevation));
    }

    double SavedDepth(Tuple<Part, Point3, double[], double> body, double azimuth, double elevation)
    {
        double x = body.Item2.x + body.Item3[0] / 2;
        double y = body.Item2.y + body.Item3[1] / 2;
        double z = body.Item2.z + body.Item4 / 2;
        return (x * Math.Sin(azimuth) - y * Math.Cos(azimuth)) * Math.Cos(elevation) - z * Math.Sin(elevation);
    }

    void BindSavedFace(Polygon face, Part part)
    {
        if (SystemParameters.HighContrast) {
            face.Fill = SystemColors.WindowBrush;
#if DESKTOP_D11
            face.Stroke = part == selectedPart ? SystemColors.HighlightBrush : SystemColors.WindowTextBrush;
#else
            face.Stroke = part == grid.SelectedItem ? SystemColors.HighlightBrush : SystemColors.WindowTextBrush;
#endif
        }
        face.MouseLeftButtonUp += delegate {
            if (movingCamera) return;
            selecting = true;
            grid.SelectedItem = part;
#if DESKTOP_D11
            selectedPart = part;
#endif
            grid.ScrollIntoView(part);
            selecting = false;
            RefreshScene();
        };
    }

    void LeaveFlatCamera()
    {
        if (!flatCamera) return;
        flatCamera = false;
        cameraStatus.Text = "Góc xoay tự do";
        RefreshScene();
    }

    void SetCamera(double horizontal, double vertical, double scale, bool flat)
    {
        settingCamera = true;
        flatCamera = flat;
        try {
            yaw.Value = horizontal;
            pitch.Value = vertical;
            zoom.Value = scale;
        } finally { settingCamera = false; }
        cameraStatus.Text = flat ? (vertical == 90 ? "Hình chiếu bằng (X/Y)" : "Hình chiếu từ cửa (Y/Z)") : "Góc xoay tự do";
        RefreshScene();
    }
}
#endif
