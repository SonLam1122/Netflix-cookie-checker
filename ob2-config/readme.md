# Netflix Cookie Checker (.opk)

Scans a folder (or single file) of `.txt` / `.json` Netflix cookies in any format, checks them via `/YourAccount` and `/browse`, and sorts each file into `output/live`, `output/die`, or `output/invalid`.

## Requirements
- Install the **NetflixCookieParser** plugin (`NetflixCookieParser.zip`) in OpenBullet 2 (**Plugins -> Add**).

## Usage
- Paste the **folder path** containing your `.txt` / `.json` Netflix cookie files directly into the **CookieFolder** custom input — no wordlist required.
- Supports any filename and all 3 cookie formats (**Raw** `NetflixId=...; SecureNetflixId=...`, **Netscape TSV**, and **JSON**).

## Output
- Creates `<CookieFolder>/output/live`, `<CookieFolder>/output/die`, and `<CookieFolder>/output/invalid` and copies each checked file into the matching folder.
- `Result` capture format: `LIVE|filename|email | plan | country`, `DIE|filename|reason`, or `INVALID FORMAT|filename|reason`.
