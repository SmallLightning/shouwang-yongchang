using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;

internal static class DisplayProbe
{
    [StructLayout(LayoutKind.Sequential)]
    private struct Rect
    {
        public int Left, Top, Right, Bottom;
        public int Width { get { return Right - Left; } }
        public int Height { get { return Bottom - Top; } }
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct Point { public int X, Y; }

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    private struct MonitorInfo
    {
        public int Size;
        public Rect Desktop, Work;
        public uint Flags;
        [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)]
        public string Device;
    }

    [StructLayout(LayoutKind.Explicit, Size = 220)]
    private struct DisplayMode
    {
        [FieldOffset(68)] public ushort Size;
        [FieldOffset(172)] public int Width;
        [FieldOffset(176)] public int Height;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct ProcessInfo
    {
        public IntPtr ExitStatus, Peb, Affinity, Priority, ProcessId, ParentId;
    }

    [DllImport("ntdll.dll")]
    private static extern int NtQueryInformationProcess(
        IntPtr process, int infoClass, out ProcessInfo info, int size, IntPtr returnedSize);
    [DllImport("user32.dll")]
    private static extern IntPtr SetThreadDpiAwarenessContext(IntPtr context);
    [DllImport("user32.dll")]
    private static extern IntPtr MonitorFromWindow(IntPtr window, uint flags);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    private static extern bool GetMonitorInfo(IntPtr monitor, ref MonitorInfo info);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    private static extern bool EnumDisplaySettings(string device, int index, ref DisplayMode mode);
    [DllImport("user32.dll")]
    private static extern bool GetWindowRect(IntPtr window, out Rect rect);
    [DllImport("user32.dll")]
    private static extern bool GetClientRect(IntPtr window, out Rect rect);
    [DllImport("user32.dll")]
    private static extern bool ClientToScreen(IntPtr window, ref Point point);
    [DllImport("user32.dll")]
    private static extern uint GetDpiForWindow(IntPtr window);
    [DllImport("user32.dll")]
    private static extern bool IsIconic(IntPtr window);
    [DllImport("user32.dll")]
    private static extern bool IsZoomed(IntPtr window);
    [DllImport("user32.dll")]
    private static extern bool AdjustWindowRectExForDpi(
        ref Rect rect, uint style, bool menu, uint extraStyle, uint dpi);

    private static int ParentId()
    {
        using (Process current = Process.GetCurrentProcess())
        {
            ProcessInfo info;
            if (NtQueryInformationProcess(current.Handle, 0, out info,
                Marshal.SizeOf(typeof(ProcessInfo)), IntPtr.Zero) != 0)
                throw new InvalidOperationException("parent");
            return info.ParentId.ToInt32();
        }
    }

    private static string ReadDisplay(string expectedExecutable)
    {
        IntPtr window;
        using (Process parent = Process.GetProcessById(ParentId()))
        {
            if (!string.Equals(parent.MainModule.FileName, expectedExecutable, StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("unexpected parent");
            window = parent.MainWindowHandle;
        }

        var monitor = new MonitorInfo { Size = Marshal.SizeOf(typeof(MonitorInfo)) };
        Rect outer, client;
        var origin = new Point();
        if (window == IntPtr.Zero || !GetMonitorInfo(MonitorFromWindow(window, 0), ref monitor)
            || !GetWindowRect(window, out outer) || !GetClientRect(window, out client)
            || !ClientToScreen(window, ref origin))
            throw new InvalidOperationException("window geometry");

        var currentMode = new DisplayMode { Size = (ushort)Marshal.SizeOf(typeof(DisplayMode)) };
        if (!EnumDisplaySettings(monitor.Device, -1, ref currentMode))
            throw new InvalidOperationException("current desktop mode");

        uint dpi = GetDpiForWindow(window);
        // Reserve the frames of a standard resizable window, including when SDL is fullscreen.
        var frame = new Rect();
        const uint OverlappedWindow = 0x00CF0000;
        if (dpi == 0 || !AdjustWindowRectExForDpi(ref frame, OverlappedWindow, false, 0, dpi))
            throw new InvalidOperationException("window frame");

        string display = monitor.Device.Substring(monitor.Device.LastIndexOf('\\') + 1);
        if (!display.StartsWith("DISPLAY", StringComparison.Ordinal))
            throw new InvalidOperationException("monitor id");

        return "YC-DISPLAY-1 " + display + " " + string.Join(" ", new int[] {
            (int)dpi, IsIconic(window) || IsZoomed(window) ? 0 : 1,
            monitor.Desktop.Left, monitor.Desktop.Top, monitor.Desktop.Width, monitor.Desktop.Height,
            monitor.Work.Left, monitor.Work.Top, monitor.Work.Width, monitor.Work.Height,
            outer.Left, outer.Top, outer.Width, outer.Height,
            origin.X, origin.Y, client.Width, client.Height,
            currentMode.Width, currentMode.Height, -frame.Left, -frame.Top, frame.Right, frame.Bottom
        });
    }

    private static int Main(string[] args)
    {
        try
        {
            if (args.Length != 1) return 2;
            CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
            IntPtr previous = SetThreadDpiAwarenessContext(new IntPtr(-4));
            if (previous == IntPtr.Zero) return 3;
            try
            {
                using (var output = new StreamWriter(Console.OpenStandardOutput(), Encoding.ASCII))
                    output.WriteLine(ReadDisplay(args[0]));
                return 0;
            }
            finally { SetThreadDpiAwarenessContext(previous); }
        }
        catch (Exception error)
        {
            using (var output = new StreamWriter(Console.OpenStandardError(), Encoding.ASCII))
                output.WriteLine(error.Message);
            return 4;
        }
    }
}
