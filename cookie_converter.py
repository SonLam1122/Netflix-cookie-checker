import json
import os
import shutil
import sys
from colorama import init, Fore
from cookie_parser import extract_cookies_from_text

init()


def identify_file(file_name):
    try:
        with open(file_name, "r") as file_content:
            json.load(file_content)
            return "json"
    except json.JSONDecodeError:
        return "netscape"
    except Exception as e:
        print(f"An error occurred while processing {file_name}: {str(e)}")
        return "error"


def convert_netscape_cookie_to_json(cookie_file_content):
    cookies = []
    for line in cookie_file_content.splitlines():
        fields = line.strip().split("\t")
        if len(fields) >= 7:
            cookie = {
                "domain": fields[0].replace("www", ""),
                "flag": fields[1],
                "path": fields[2],
                "secure": fields[3] == "TRUE",
                "expiration": fields[4],
                "name": fields[5],
                "value": fields[6],
            }
            cookies.append(cookie)

    json_content = json.dumps(cookies, indent=4)
    return json_content


def append_json_files(existing_file, data):
    with open(existing_file, "r", encoding="utf-8") as m:
        existing_data = json.load(m)
    existing_data.extend(data)
    with open(existing_file, "w", encoding="utf-8") as m:
        json.dump(existing_data, m, indent=4)


no_of_cookies = 0

try:
    if os.name == "posix":
        folder_path = "cookies"
    else:
        while True:
            import tkinter
            from tkinter import filedialog

            print(
                Fore.YELLOW
                + "\n<<< Select Netscape cookies folder >>>\n\n"
                + Fore.RESET
            )
            tkinter.Tk().withdraw()
            folder_path = filedialog.askdirectory()
            if folder_path == "":
                if os.path.isdir("cookies"):
                    folder_path = "cookies"
                    print(
                        Fore.YELLOW
                        + "Trying to use default folder 'cookies'\n"
                        + Fore.RESET
                    )
                    break
                else:
                    print(
                        Fore.RED
                        + "[⚠️] No folder selected or default 'cookies' folder not found, Exiting..."
                        + Fore.RESET
                    )
                    sys.exit()

            else:
                break

    path = "json_cookies"
    try:
        os.mkdir(path)
        print(Fore.RED + f"Folder {path} created!\n" + Fore.RESET)
    except FileExistsError:
        if (
            input(
                Fore.YELLOW
                + "Do you want to remove old cookies folder? (y/n)\n [y] Recommended \n [n] New cookies will be appended > : "
                + Fore.RESET
            )
            == "y"
        ):
            shutil.rmtree(path)
            os.mkdir(path)
        else:
            print(
                Fore.YELLOW
                + "Appending to existing 'json_cookies' folder\n"
                + Fore.RESET
            )

    for filename in os.listdir(folder_path):
        filepath = os.path.join(folder_path, filename)
        if os.path.isfile(filepath):
            try:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as file:
                    content = file.read()
                extracted = extract_cookies_from_text(content, filename)
                if not extracted:
                    print(Fore.RED + f"[!] {filename} - No valid cookies found!" + Fore.RESET)
                    continue

                base = os.path.splitext(filename)[0]
                if len(extracted) == 1 and filename.endswith(".json"):
                    destination_path = os.path.join(path, filename)
                    with open(destination_path, "w", encoding="utf-8") as f:
                        json.dump(extracted[0][1], f, indent=4)
                    no_of_cookies += 1
                    print(Fore.GREEN + f"[+] {filename} - DONE!" + Fore.RESET)
                else:
                    for idx, (label, cookies) in enumerate(extracted, 1):
                        out_name = f"{base}_hit_{idx}.json" if len(extracted) > 1 else f"{base}.json"
                        destination_path = os.path.join(path, out_name)
                        with open(destination_path, "w", encoding="utf-8") as f:
                            json.dump(cookies, f, indent=4)
                        no_of_cookies += 1
                    print(Fore.GREEN + f"[+] {filename} - Extracted {len(extracted)} cookies!" + Fore.RESET)
            except Exception as e:
                print(Fore.RED + f"[!] {filename} - Error: {e}" + Fore.RESET)

    print(
        Fore.YELLOW
        + f"\nConverted {no_of_cookies} cookies to JSON format\n"
        + Fore.RESET
    )
except KeyboardInterrupt:
    print(Fore.RED + "\n\nProgram Interrupted by user" + Fore.RESET)
    sys.exit()
