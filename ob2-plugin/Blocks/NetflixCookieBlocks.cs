using NetflixCookieParser.Core;
using RuriLib.Attributes;
using RuriLib.Models.Bots;

namespace NetflixCookieParser.Blocks;

[BlockCategory("Netflix Cookies", "Parse and check Netflix cookie folders or files (Raw, Netscape, JSON)", "#E50914", "#FFFFFF")]
public static class NetflixCookieBlocks
{
    [Block("Parses a .txt/.json Netflix cookie file path or raw cookie text (Raw, Netscape TSV, JSON) into a clean Cookie header", name = "Parse Netflix Cookies")]
    public static string ParseNetflixCookies(BotData data, string input)
    {
        var result = CookieParser.ParseInputToHeader(input);
        data.Logger.Log($"[NetflixCookieParser] Parse result: {(result.StartsWith("INVALID:", StringComparison.Ordinal) ? result : "OK")}");
        return result;
    }

    [Block("Dequeues the next .txt/.json Netflix cookie file from a folder so multiple bots can check in parallel", name = "Dequeue Netflix Cookie File")]
    public static string DequeueNetflixCookieFile(BotData data, string folderPath)
    {
        return FolderQueueManager.DequeueNextFile(folderPath);
    }

    [Block("Checks a single .txt/.json Netflix cookie file, copies it into output/live, output/die, or output/invalid, and returns Verdict|FileName|Detail", name = "Check Single Netflix Cookie File")]
    public static string CheckSingleNetflixCookieFile(BotData data, string filePath, string outputRoot = "")
    {
        string? proxyUri = null;
        if (data.UseProxy && data.Proxy != null)
        {
            var scheme = data.Proxy.Type.ToString().ToLowerInvariant();
            if (scheme == "http")
                proxyUri = $"http://{data.Proxy.Host}:{data.Proxy.Port}";
            else if (scheme is "socks4" or "socks4a" or "socks5")
                proxyUri = $"{scheme}://{data.Proxy.Host}:{data.Proxy.Port}";
        }

        var res = NetflixFolderChecker.CheckSingleFile(filePath, proxyUri, outputRoot: outputRoot);
        var line = $"{res.Verdict}|{res.FileName}|{res.Detail}";
        data.Logger.Log($"[NetflixCookieParser] {line}");
        return line;
    }
}
