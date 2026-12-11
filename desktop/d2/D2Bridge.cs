using Microsoft.Win32.SafeHandles;
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Web.Script.Serialization;

internal static class D2Bridge
{
    internal static Task<Dictionary<string, object>> CallAsync(string action,
        Dictionary<string, object> args, CancellationToken token)
    {
        return Task.Run(() => Call(action, args, token), token);
    }

    private static Dictionary<string, object> Call(string action,
        Dictionary<string, object> args, CancellationToken token)
    {
        string root = AppDomain.CurrentDomain.BaseDirectory;
#if DESKTOP_D6
        string data = Path.Combine(DesktopSupport.LibraryRoot(), "data");
#else
        string data = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "ContainerLabDesktop-D2", "data");
#endif
#if DESKTOP_D5
        string script = Path.Combine(root, "desktop", "d2", "transfer.py");
#elif DESKTOP_D4
        string script = Path.Combine(root, "desktop", "d2", "result_view.py");
#elif DESKTOP_D3
        string script = Path.Combine(root, "desktop", "d2", "cargo_editor.py");
#else
        string script = Path.Combine(root, "desktop", "d2", "storage.py");
#endif
        var start = new ProcessStartInfo(Path.Combine(root, "runtime", "python", "python.exe"),
            "-E -s -B \"" + script + "\" --rpc \"" + data + "\"")
        {
            WorkingDirectory = root,
            CreateNoWindow = true,
            UseShellExecute = false,
            RedirectStandardInput = true,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            StandardOutputEncoding = Encoding.UTF8,
            StandardErrorEncoding = Encoding.UTF8
        };
        foreach (string key in start.EnvironmentVariables.Keys.Cast<string>().ToArray())
        {
            if (key.StartsWith("PYTHON", StringComparison.OrdinalIgnoreCase) ||
                key.Equals("VIRTUAL_ENV", StringComparison.OrdinalIgnoreCase))
            {
                start.EnvironmentVariables.Remove(key);
            }
        }

        var json = new JavaScriptSerializer { MaxJsonLength = 64 * 1024 * 1024, RecursionLimit = 200 };
        byte[] request = Encoding.UTF8.GetBytes(json.Serialize(new {
            action = action, args = args ?? new Dictionary<string, object>()
        }));
        TimeSpan deadline = TimeSpan.FromSeconds(action.StartsWith("import_", StringComparison.Ordinal) ? 180 : 45);
        token.ThrowIfCancellationRequested();
        using (SafeFileHandle job = CreateWorkerJob())
        using (Process worker = Process.Start(start))
        {
            if (worker == null)
            {
                throw new InvalidOperationException("Không mở được thư viện đi kèm.");
            }

            try
            {
                // The worker reads to EOF before opening the store. Assign it first,
                // so a canceled request also stops its native solver descendants.
                if (!AssignProcessToJobObject(job, worker.Handle))
                {
                    throw new Win32Exception(Marshal.GetLastWin32Error(), "Không giữ được tiến trình trong ứng dụng.");
                }
                Task<string> output = worker.StandardOutput.ReadToEndAsync();
                Task<string> error = worker.StandardError.ReadToEndAsync();
                token.ThrowIfCancellationRequested();
                worker.StandardInput.BaseStream.Write(request, 0, request.Length);
                worker.StandardInput.Close();
                var elapsed = Stopwatch.StartNew();
                while (!worker.WaitForExit(100))
                {
                    token.ThrowIfCancellationRequested();
                    if (elapsed.Elapsed > deadline)
                    {
                        throw new TimeoutException("Thao tác đã hết thời gian.");
                    }
                }
                job.Dispose();
                if (worker.ExitCode != 0)
                {
                    string diagnostic = error.GetAwaiter().GetResult().Trim();
                    throw new InvalidOperationException("Thư viện dừng với lỗi." +
                        (diagnostic.Length == 0 ? "" : " " + diagnostic));
                }
                return json.Deserialize<Dictionary<string, object>>(output.GetAwaiter().GetResult());
            }
            finally
            {
                job.Dispose();
                if (!worker.HasExited)
                {
                    try { worker.Kill(); }
                    catch (InvalidOperationException) { }
                    worker.WaitForExit(3000);
                }
            }
        }
    }

    private static SafeFileHandle CreateWorkerJob()
    {
        var job = CreateJobObject(IntPtr.Zero, null);
        if (job.IsInvalid)
        {
            int error = Marshal.GetLastWin32Error();
            job.Dispose();
            throw new Win32Exception(error);
        }
        var limits = new ExtendedLimitInformation();
        limits.Basic.LimitFlags = 0x00002000; // JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if (!SetInformationJobObject(job, 9, ref limits, (uint)Marshal.SizeOf(limits)))
        {
            int error = Marshal.GetLastWin32Error();
            job.Dispose();
            throw new Win32Exception(error);
        }
        return job;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct BasicLimitInformation
    {
        public long PerProcessUserTimeLimit, PerJobUserTimeLimit;
        public uint LimitFlags;
        public UIntPtr MinimumWorkingSetSize, MaximumWorkingSetSize;
        public uint ActiveProcessLimit;
        public UIntPtr Affinity;
        public uint PriorityClass, SchedulingClass;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct IoCounters
    {
        public ulong ReadOperationCount, WriteOperationCount, OtherOperationCount;
        public ulong ReadTransferCount, WriteTransferCount, OtherTransferCount;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct ExtendedLimitInformation
    {
        public BasicLimitInformation Basic;
        public IoCounters Counters;
        public UIntPtr ProcessMemoryLimit, JobMemoryLimit, PeakProcessMemoryUsed, PeakJobMemoryUsed;
    }

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern SafeFileHandle CreateJobObject(IntPtr attributes, string name);

    [DllImport("kernel32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    private static extern bool SetInformationJobObject(SafeFileHandle job, int informationClass,
        ref ExtendedLimitInformation information, uint length);

    [DllImport("kernel32.dll", SetLastError = true)]
    [return: MarshalAs(UnmanagedType.Bool)]
    private static extern bool AssignProcessToJobObject(SafeFileHandle job, IntPtr process);
}
