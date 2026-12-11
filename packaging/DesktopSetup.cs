using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Security.Cryptography;
using System.Windows.Forms;

internal static class DesktopSetup
{
#if DESKTOP_D11_RC2
    private const string Edition = "D11-RC2";
#elif DESKTOP_D11
    private const string Edition = "D11";
#elif DESKTOP_D10
    private const string Edition = "D10";
#elif DESKTOP_D9
    private const string Edition = "D9";
#elif DESKTOP_D8
    private const string Edition = "D8";
#elif DESKTOP_D7
    private const string Edition = "D7";
#elif DESKTOP_D3 || DESKTOP_D2
    private const string Edition = "D2";
#else
    private const string Edition = "D1";
#endif
#if DESKTOP_D11_RC2
    private const string ProductName = "Container Lab - Kiểm tra RC2";
#elif DESKTOP_D11
    private const string ProductName = "Container Lab - Kiểm tra";
#elif DESKTOP_D10
    private const string ProductName = "Container Lab - So sánh";
#elif DESKTOP_D9
    private const string ProductName = "Container Lab - Nhập hàng";
#elif DESKTOP_D8
    private const string ProductName = "Container Lab - Thư viện";
#elif DESKTOP_D7
    private const string ProductName = "Container Lab - Phương án xếp";
#elif DESKTOP_D3
    private const string ProductName = "Container Lab Desktop";
#else
    private const string ProductName = "Container Lab Desktop " + Edition;
#endif

    private static string DisplayName
    {
        get
        {
#if DESKTOP_D6
            return ProductName + " " + Application.ProductVersion;
#else
            return ProductName;
#endif
        }
    }

    [STAThread]
    private static int Main(string[] args)
    {
        bool quiet = args.Length == 1 && args[0] == "--quiet";
        try
        {
            if (args.Length != 0 && !quiet)
            {
                throw new ArgumentException("Tham số cài đặt không hợp lệ.");
            }
            Install();
            if (!quiet)
            {
                MessageBox.Show("Đã cài đặt. Mở " + ProductName + " từ menu Start.", DisplayName,
                    MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            return 0;
        }
        catch (Exception error)
        {
            if (quiet)
            {
                Console.Error.WriteLine(error);
            }
            else
            {
                MessageBox.Show("Cài đặt dừng. " + error.Message, DisplayName,
                    MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            return 1;
        }
    }

    private static void Install()
    {
        string product = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "ContainerLabDesktop-" + Edition);
        string app = Path.Combine(product, "app");
        string programs = Environment.GetFolderPath(Environment.SpecialFolder.Programs);
        if (!Directory.Exists(programs))
        {
            throw new IOException("Không tìm thấy thư mục menu Start của tài khoản Windows.");
        }
        RequireRegularFolder(product);
        RequireRegularFolder(app);
        Directory.CreateDirectory(app);

        using (Stream payload = Assembly.GetExecutingAssembly().GetManifestResourceStream("ContainerLab.Desktop.Payload"))
        {
            if (payload == null)
            {
                throw new InvalidDataException("Bộ cài thiếu dữ liệu ứng dụng.");
            }
            string destination = Path.Combine(app, Digest(payload).Substring(0, 20));
            payload.Position = 0;
            using (var archive = new ZipArchive(payload, ZipArchiveMode.Read))
            {
                RequireRegularFolder(destination);
                if (Directory.Exists(destination))
                {
                    VerifyPayload(archive, destination);
                }
                else
                {
                    string staging = Path.Combine(app, ".setup-" + Guid.NewGuid().ToString("N"));
                    Directory.CreateDirectory(staging);
                    try
                    {
                        foreach (ZipArchiveEntry entry in archive.Entries)
                        {
                            string target = EntryPath(staging, entry.FullName);
                            Directory.CreateDirectory(Path.GetDirectoryName(target));
                            entry.ExtractToFile(target);
                        }
                        VerifyPayload(archive, staging);
                        Directory.Move(staging, destination);
                    }
                    finally
                    {
                        if (Directory.Exists(staging))
                        {
                            Directory.Delete(staging, true);
                        }
                    }
                }
            }
#if DESKTOP_D11_RC2
            const string shortcutName = "Container Lab - Kiem tra RC2";
#elif DESKTOP_D11
            const string shortcutName = "Container Lab - Kiem tra";
#elif DESKTOP_D10
            const string shortcutName = "Container Lab - So sanh";
#elif DESKTOP_D9
            const string shortcutName = "Container Lab - Nhap hang";
#elif DESKTOP_D8
            const string shortcutName = "Container Lab - Thu vien";
#elif DESKTOP_D7
            const string shortcutName = "Container Lab - Phuong an xep";
#else
            const string shortcutName = ProductName;
#endif
            CreateShortcut(Path.Combine(programs, shortcutName + ".lnk"), app, destination);
        }
    }

    private static string EntryPath(string root, string archivePath)
    {
        if (archivePath.IndexOfAny(new[] { '\\', ':' }) >= 0 || archivePath.EndsWith("/", StringComparison.Ordinal))
        {
            throw new InvalidDataException("Dữ liệu bộ cài có tên tệp không hợp lệ.");
        }
        string prefix = root + Path.DirectorySeparatorChar;
        string path = Path.GetFullPath(Path.Combine(root, archivePath.Replace('/', Path.DirectorySeparatorChar)));
        if (!path.StartsWith(prefix, StringComparison.OrdinalIgnoreCase))
        {
            throw new InvalidDataException("Dữ liệu bộ cài vượt ngoài thư mục ứng dụng.");
        }
        return path;
    }

    private static void VerifyPayload(ZipArchive archive, string root)
    {
        foreach (ZipArchiveEntry entry in archive.Entries)
        {
            string path = EntryPath(root, entry.FullName);
            string directory = Path.GetDirectoryName(path);
            while (!directory.Equals(root, StringComparison.OrdinalIgnoreCase))
            {
                RequireRegularFolder(directory);
                directory = Path.GetDirectoryName(directory);
            }
            if (!File.Exists(path) || (File.GetAttributes(path) & FileAttributes.ReparsePoint) != 0)
            {
                throw new InvalidDataException("Dữ liệu ứng dụng thiếu tệp hoặc có đường dẫn chuyển hướng.");
            }
            using (Stream packaged = entry.Open())
            using (Stream installed = File.OpenRead(path))
            {
                if (installed.Length != entry.Length || Digest(installed) != Digest(packaged))
                {
                    throw new InvalidDataException("Mã kiểm tra tệp ứng dụng không khớp: " + entry.FullName);
                }
            }
        }
    }

    private static void RequireRegularFolder(string path)
    {
        if (Directory.Exists(path) && (File.GetAttributes(path) & FileAttributes.ReparsePoint) != 0)
        {
            throw new IOException("Thư mục cài đặt có đường dẫn chuyển hướng: " + path);
        }
    }

    private static string Digest(Stream data)
    {
        using (SHA256 sha = SHA256.Create())
        {
            return BitConverter.ToString(sha.ComputeHash(data)).Replace("-", "").ToLowerInvariant();
        }
    }

    private static void CreateShortcut(string shortcutPath, string appRoot, string destination)
    {
        string executable = Path.Combine(destination, "ContainerLab.exe");
        if (!File.Exists(executable))
        {
            throw new InvalidDataException("Bộ cài thiếu tệp mở Container Lab.");
        }
        dynamic shell = Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell", true));
        if (File.Exists(shortcutPath) && (File.GetAttributes(shortcutPath) & FileAttributes.ReparsePoint) != 0)
        {
            throw new IOException("Lối mở trên Start có đường dẫn chuyển hướng.");
        }
        dynamic shortcut = shell.CreateShortcut(shortcutPath);
        if (File.Exists(shortcutPath) && !((string)shortcut.TargetPath).StartsWith(appRoot + Path.DirectorySeparatorChar,
            StringComparison.OrdinalIgnoreCase))
        {
            throw new IOException("Đã có lối mở cùng tên trên menu Start.");
        }
        shortcut.TargetPath = executable;
        shortcut.WorkingDirectory = destination;
        shortcut.IconLocation = executable + ",0";
        shortcut.Description = ProductName;
        shortcut.Save();
    }
}
