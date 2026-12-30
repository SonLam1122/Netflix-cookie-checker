using System.Text.Json;
using System.Text.RegularExpressions;

namespace NetflixCookieParser.Core;

/// <summary>
/// Parses Netflix cookies from Raw, Netscape TSV, or JSON formats
/// (inline text or .txt/.json file paths).
/// </summary>
public static class CookieParser
{
    private static readonly Regex NetflixIdRegex = new(
        @"NetflixId\s*=\s*([^\s;\r\n""'<>]+)",
        RegexOptions.IgnoreCase | RegexOptions.Compiled);

    private static readonly Regex SecureNetflixIdRegex = new(
        @"SecureNetflixId\s*=\s*([^\s;\r\n""'<>]+)",
        RegexOptions.IgnoreCase | RegexOptions.Compiled);

    private static readonly Regex NfvdidRegex = new(
        @"nfvdid\s*=\s*([^\s;\r\n""'<>]+)",
        RegexOptions.IgnoreCase | RegexOptions.Compiled);

    public static string ParseInputToHeader(string input)
    {
        if (string.IsNullOrWhiteSpace(input))
            return "INVALID: empty input";

        var content = input.Trim();
        var candidatePath = content.Trim('"');
        if (LooksLikeFilePath(candidatePath) && File.Exists(candidatePath))
        {
            content = File.ReadAllText(candidatePath);
        }

        content = content.TrimStart('\uFEFF').Trim();
        if (string.IsNullOrEmpty(content))
            return "INVALID: empty file or input";

        try
        {
            Dictionary<string, string> values;
            if (content.StartsWith('{') || content.StartsWith('['))
            {
                values = ParseJson(content);
            }
            else if (LooksNetscape(content))
            {
                values = ParseNetscape(content);
            }
            else
            {
                values = ParseRaw(content);
            }

            RequireNetflixKeys(values);
            return string.Join("; ", values.Select(kv => $"{kv.Key}={kv.Value}"));
        }
        catch (Exception ex)
        {
            return $"INVALID: {ex.Message}";
        }
    }

    private static bool LooksLikeFilePath(string text)
    {
        if (text.Contains('\n') || text.Contains('\r'))
            return false;

        return text.EndsWith(".txt", StringComparison.OrdinalIgnoreCase)
            || text.EndsWith(".json", StringComparison.OrdinalIgnoreCase)
            || text.Contains('\\')
            || text.Contains('/');
    }

    private static bool LooksNetscape(string text)
    {
        foreach (var line in text.Split('\n'))
        {
            if (line.Count(c => c == '\t') >= 6)
                return true;
        }
        return false;
    }

    private static Dictionary<string, string> ParseJson(string text)
    {
        using var doc = JsonDocument.Parse(text);
        var root = doc.RootElement;
        var values = new Dictionary<string, string>(StringComparer.Ordinal);

        if (root.ValueKind == JsonValueKind.Array)
        {
            ExtractCookieArray(root, values);
        }
        else if (root.ValueKind == JsonValueKind.Object)
        {
            if (root.TryGetProperty("cookies", out var cookiesProp) && cookiesProp.ValueKind == JsonValueKind.Array)
            {
                ExtractCookieArray(cookiesProp, values);
            }
            else
            {
                foreach (var prop in root.EnumerateObject())
                {
                    var val = prop.Value.ToString();
                    if (!string.IsNullOrWhiteSpace(val))
                        values[prop.Name] = val;
                }
            }
        }
        else
        {
            throw new FormatException("unrecognised JSON format");
        }

        if (values.Count == 0)
            throw new FormatException("JSON had no Netflix cookies");

        return values;
    }

    private static void ExtractCookieArray(JsonElement arr, Dictionary<string, string> values)
    {
        foreach (var item in arr.EnumerateArray())
        {
            if (item.ValueKind != JsonValueKind.Object)
                continue;

            if (!item.TryGetProperty("name", out var nameProp))
                continue;

            var name = nameProp.GetString()?.Trim() ?? string.Empty;
            var domain = item.TryGetProperty("domain", out var domProp) ? (domProp.GetString() ?? string.Empty) : string.Empty;
            if (string.IsNullOrEmpty(name))
                continue;

            if (!string.IsNullOrEmpty(domain) && !domain.Contains("netflix", StringComparison.OrdinalIgnoreCase))
                continue;

            var val = item.TryGetProperty("value", out var valProp) ? valProp.ToString() : string.Empty;
            if (!string.IsNullOrWhiteSpace(val))
                values[name] = val;
        }
    }

    private static Dictionary<string, string> ParseNetscape(string text)
    {
        var values = new Dictionary<string, string>(StringComparer.Ordinal);
        foreach (var rawLine in text.Split('\n'))
        {
            var line = rawLine.TrimEnd('\r');
            if (string.IsNullOrWhiteSpace(line))
                continue;

            if (line.StartsWith("#HttpOnly_", StringComparison.Ordinal))
                line = line["#HttpOnly_".Length..];
            else if (line.StartsWith('#'))
                continue;

            var fields = line.Split('\t');
            if (fields.Length < 7)
                continue;

            var domain = fields[0].Trim().ToLowerInvariant();
            if (!string.IsNullOrEmpty(domain) && !domain.Contains("netflix", StringComparison.Ordinal))
                continue;

            var name = fields[5].Trim();
            var val = string.Join("\t", fields.Skip(6)).Trim();
            if (!string.IsNullOrEmpty(name) && !string.IsNullOrEmpty(val))
                values[name] = val;
        }

        if (values.Count == 0)
            throw new FormatException("netscape block had no Netflix cookies");

        return values;
    }

    private static Dictionary<string, string> ParseRaw(string text)
    {
        var values = new Dictionary<string, string>(StringComparer.Ordinal);

        var nid = NetflixIdRegex.Match(text);
        var snid = SecureNetflixIdRegex.Match(text);
        if (nid.Success)
            values["NetflixId"] = nid.Groups[1].Value;
        if (snid.Success)
            values["SecureNetflixId"] = snid.Groups[1].Value;

        var nfvdid = NfvdidRegex.Match(text);
        if (nfvdid.Success)
            values["nfvdid"] = nfvdid.Groups[1].Value;

        if (values.Count > 0)
            return values;

        // Fallback generic key=value; parsing
        var s = text.Trim();
        if (s.StartsWith("cookie:", StringComparison.OrdinalIgnoreCase))
            s = s["cookie:".Length..].Trim();

        foreach (var part in s.Split(';'))
        {
            var trimmed = part.Trim();
            var eqIdx = trimmed.IndexOf('=');
            if (eqIdx <= 0)
                continue;
            var k = trimmed[..eqIdx].Trim();
            var v = trimmed[(eqIdx + 1)..].Trim();
            if (!string.IsNullOrEmpty(k) && !string.IsNullOrEmpty(v))
                values[k] = v;
        }

        if (values.Count == 0)
            throw new FormatException("no key=value pairs");

        return values;
    }

    private static void RequireNetflixKeys(Dictionary<string, string> values)
    {
        var hasNid = values.TryGetValue("NetflixId", out var nid) && !string.IsNullOrWhiteSpace(nid);
        var hasSnid = values.TryGetValue("SecureNetflixId", out var snid) && !string.IsNullOrWhiteSpace(snid);
        if (!hasNid || !hasSnid)
            throw new FormatException("missing required Netflix auth cookies (NetflixId + SecureNetflixId)");
    }
}
