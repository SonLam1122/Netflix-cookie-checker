using System.Collections.Concurrent;

namespace NetflixCookieParser.Core;

/// <summary>
/// Thread-safe folder queue so multiple OpenBullet 2 workers each process one Netflix cookie file at a time.
/// </summary>
public static class FolderQueueManager
{
    private sealed class QueueState
    {
        public ConcurrentQueue<string> Files { get; } = new();
    }

    private static readonly ConcurrentDictionary<string, QueueState> Queues = new(StringComparer.OrdinalIgnoreCase);

    public static string DequeueNextFile(string rawInput)
    {
        var input = (rawInput ?? string.Empty).Trim().Trim('"').Trim();
        if (string.IsNullOrWhiteSpace(input))
            return "INVALID: empty path";

        if (File.Exists(input))
        {
            var state = Queues.GetOrAdd(input, path =>
            {
                var s = new QueueState();
                s.Files.Enqueue(path);
                return s;
            });

            return state.Files.TryDequeue(out var file) ? file : "DONE";
        }

        if (Directory.Exists(input))
        {
            var outputPrefix = Path.GetFullPath(Path.Combine(input, "output")) + Path.DirectorySeparatorChar;
            var state = Queues.GetOrAdd(input, dir =>
            {
                var s = new QueueState();
                var files = Directory.EnumerateFiles(dir, "*.*", SearchOption.AllDirectories)
                    .Where(f => !Path.GetFullPath(f).StartsWith(outputPrefix, StringComparison.OrdinalIgnoreCase))
                    .Where(f => f.EndsWith(".txt", StringComparison.OrdinalIgnoreCase)
                             || f.EndsWith(".json", StringComparison.OrdinalIgnoreCase))
                    .OrderBy(f => f, StringComparer.OrdinalIgnoreCase);

                foreach (var f in files)
                    s.Files.Enqueue(f);

                return s;
            });

            return state.Files.TryDequeue(out var file) ? file : "DONE";
        }

        return "INVALID: folder or file not found";
    }
}
