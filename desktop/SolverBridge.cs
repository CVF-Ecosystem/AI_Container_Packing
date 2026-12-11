using Microsoft.Win32.SafeHandles;
using System;
using System.Collections;
using System.Collections.Generic;
using System.ComponentModel;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Web.Script.Serialization;

internal static class SolverBridge
{
    public static Task<Dictionary<string, object>> SolveSampleAsync(CancellationToken cancellationToken)
    {
        return Task.Run(() => SolveSample(cancellationToken), cancellationToken);
    }

    private static Dictionary<string, object> SolveSample(CancellationToken cancellationToken)
    {
        string root = AppDomain.CurrentDomain.BaseDirectory;
        string data = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "ContainerLabDesktop-D1", "data");
        string script = Path.Combine(root, "desktop", "solver_bridge.py");
        var start = new ProcessStartInfo(Path.Combine(root, "runtime", "python", "python.exe"),
            "-E -s -B \"" + script + "\" --prepare-and-solve \"" + data + "\"")
        {
            WorkingDirectory = root,
            CreateNoWindow = true,
            UseShellExecute = false,
            RedirectStandardInput = true,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            StandardOutputEncoding = Encoding.UTF8,
            StandardErrorEncoding = Encoding.UTF8,
        };
        var environmentKeys = new List<string>();
        foreach (DictionaryEntry entry in start.EnvironmentVariables)
        {
            string key = (string)entry.Key;
            if (key.StartsWith("PYTHON", StringComparison.OrdinalIgnoreCase) ||
                key.Equals("VIRTUAL_ENV", StringComparison.OrdinalIgnoreCase))
            {
                environmentKeys.Add(key);
            }
        }
        foreach (string key in environmentKeys)
        {
            start.EnvironmentVariables.Remove(key);
        }
        start.EnvironmentVariables["PYTHONNOUSERSITE"] = "1";

        cancellationToken.ThrowIfCancellationRequested();
        using (SafeFileHandle job = CreateWorkerJob())
        using (Process worker = Process.Start(start))
        {
            if (worker == null)
            {
                throw new InvalidOperationException("Không mở được bộ giải đi kèm.");
            }
            try
            {
                if (!AssignProcessToJobObject(job, worker.Handle))
                {
                    throw new Win32Exception(Marshal.GetLastWin32Error(), "Không giữ được tiến trình bộ giải trong ứng dụng.");
                }
                cancellationToken.ThrowIfCancellationRequested();
                Task<string> output = worker.StandardOutput.ReadToEndAsync();
                Task<string> error = worker.StandardError.ReadToEndAsync();
                byte[] request = Encoding.ASCII.GetBytes("{\"action\":\"sample\"}\n");
                worker.StandardInput.BaseStream.Write(request, 0, request.Length);
                worker.StandardInput.Close();
                var elapsed = Stopwatch.StartNew();
                while (!worker.WaitForExit(100))
                {
                    cancellationToken.ThrowIfCancellationRequested();
                    if (elapsed.Elapsed > TimeSpan.FromSeconds(35))
                    {
                        throw new TimeoutException("Bộ giải đã hết thời gian.");
                    }
                }
                cancellationToken.ThrowIfCancellationRequested();
                job.Dispose();
                if (worker.ExitCode != 0)
                {
                    string diagnostic = error.GetAwaiter().GetResult().Trim();
                    throw new InvalidOperationException("Bộ giải dừng với lỗi." +
                        (diagnostic.Length == 0 ? "" : " " + diagnostic));
                }
                var json = new JavaScriptSerializer { MaxJsonLength = Int32.MaxValue, RecursionLimit = 200 };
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
