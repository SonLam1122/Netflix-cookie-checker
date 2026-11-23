# Module xu ly va trich xuat cookie tu nhieu dinh dang tep tin (JSON, TXT, Netscape)
import os
import json
import re

def extract_cookies_from_text(text: str, source_name: str = "") -> list:
    # Trich xuat cookies Netflix tu van ban nguon
    results = []
    if not text or not text.strip():
        return results

    # 1. Thu phan tich duoi dang JSON tieu chuan
    try:
        data = json.loads(text)
        if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict) and "name" in data[0] and "value" in data[0]:
            return [(source_name or "cookie.json", data)]
        elif isinstance(data, dict):
            if "cookies" in data and isinstance(data["cookies"], list):
                return [(source_name or "cookie.json", data["cookies"])]
            elif "NetflixId" in data:
                cookies = []
                for k in ["NetflixId", "SecureNetflixId", "nfvdid"]:
                    if k in data:
                        cookies.append({
                            "domain": ".netflix.com",
                            "name": k,
                            "value": str(data[k]),
                            "path": "/",
                            "secure": True
                        })
                if cookies:
                    return [(source_name or "cookie.json", cookies)]
    except Exception:
        # Khong phai JSON tieu chuan, tiep tuc phan tich dinh dang van ban
        pass

    # 2. Xu ly tep bao cao / hit log chia khoi (vi du PREMIUM.txt voi HIT # hoac duong phan cach)
    blocks = re.split(r'(?=(?:━{5,}|═{5,}|-{5,}|\*{5,}|HIT\s*#\d+))', text)
    if len(blocks) > 1:
        for b in blocks:
            nid = re.search(r'NetflixId\s*=\s*([^\s;\r\n"\'<>]+)', b, re.IGNORECASE)
            snid = re.search(r'SecureNetflixId\s*=\s*([^\s;\r\n"\'<>]+)', b, re.IGNORECASE)
            if nid and snid:
                cookies = [
                    {"domain": ".netflix.com", "name": "NetflixId", "value": nid.group(1), "path": "/", "secure": True},
                    {"domain": ".netflix.com", "name": "SecureNetflixId", "value": snid.group(1), "path": "/", "secure": True}
                ]
                nfvdid = re.search(r'nfvdid\s*=\s*([^\s;\r\n"\'<>]+)', b, re.IGNORECASE)
                if nfvdid:
                    cookies.append({"domain": ".netflix.com", "name": "nfvdid", "value": nfvdid.group(1), "path": "/", "secure": True})

                email_m = re.search(r'Email\s*:\s*([^\s\r\n]+)', b, re.IGNORECASE) or re.search(r'HIT\s*#\d+\s*·\s*([^\s\r\n]+)', b, re.IGNORECASE)
                hit_m = re.search(r'HIT\s*#(\d+)', b, re.IGNORECASE)
                email = email_m.group(1) if email_m else ""
                hit_num = hit_m.group(1) if hit_m else str(len(results) + 1)

                label = f"{source_name} - HIT #{hit_num}" if hit_m else f"{source_name} #{len(results) + 1}"
                if email:
                    label += f" ({email})"
                results.append((label, cookies))
        if results:
            return results

    # 3. Kiem tra dinh dang Netscape (7 cot phan cach bang tab)
    netscape_cookies = []
    for line in text.splitlines():
        fields = line.strip().split("\t")
        if len(fields) >= 7 and fields[0] and fields[5] and fields[6]:
            netscape_cookies.append({
                "domain": fields[0].replace("www", ""),
                "flag": fields[1],
                "path": fields[2],
                "secure": fields[3].upper() == "TRUE",
                "expiration": fields[4],
                "name": fields[5],
                "value": fields[6]
            })
    if netscape_cookies:
        return [(source_name or "netscape.txt", netscape_cookies)]

    # 4. Kiem tra tung dong (moi dong chua cap NetflixId va SecureNetflixId)
    line_num = 0
    line_results = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        line_num += 1
        nid = re.search(r'NetflixId\s*=\s*([^\s;\r\n"\'<>]+)', line, re.IGNORECASE)
        snid = re.search(r'SecureNetflixId\s*=\s*([^\s;\r\n"\'<>]+)', line, re.IGNORECASE)
        if nid and snid:
            cookies = [
                {"domain": ".netflix.com", "name": "NetflixId", "value": nid.group(1), "path": "/", "secure": True},
                {"domain": ".netflix.com", "name": "SecureNetflixId", "value": snid.group(1), "path": "/", "secure": True}
            ]
            line_results.append((f"{source_name} - Line {line_num}", cookies))

    if line_results:
        return line_results

    # 5. Kiem tra cac doan phan cach bang dong trong
    if len(re.findall(r'NetflixId\s*=', text, re.IGNORECASE)) > 1:
        paragraphs = re.split(r'\n\s*\n', text)
        for p in paragraphs:
            nid = re.search(r'NetflixId\s*=\s*([^\s;\r\n"\'<>]+)', p, re.IGNORECASE)
            snid = re.search(r'SecureNetflixId\s*=\s*([^\s;\r\n"\'<>]+)', p, re.IGNORECASE)
            if nid and snid:
                cookies = [
                    {"domain": ".netflix.com", "name": "NetflixId", "value": nid.group(1), "path": "/", "secure": True},
                    {"domain": ".netflix.com", "name": "SecureNetflixId", "value": snid.group(1), "path": "/", "secure": True}
                ]
                results.append((f"{source_name} #{len(results) + 1}", cookies))
        if results:
            return results

    # 6. Tim kiem cap cookie don le trong toan bo noi dung
    nid = re.search(r'NetflixId\s*=\s*([^\s;\r\n"\'<>]+)', text, re.IGNORECASE)
    snid = re.search(r'SecureNetflixId\s*=\s*([^\s;\r\n"\'<>]+)', text, re.IGNORECASE)
    if nid and snid:
        cookies = [
            {"domain": ".netflix.com", "name": "NetflixId", "value": nid.group(1), "path": "/", "secure": True},
            {"domain": ".netflix.com", "name": "SecureNetflixId", "value": snid.group(1), "path": "/", "secure": True}
        ]
        return [(source_name or "cookie.txt", cookies)]

    return []


def load_cookie_targets(source_path: str) -> list:
    # Tai tat ca cac muc tieu cookie tu duong dan (tep tin hoac thu muc)
    targets = []
    if not os.path.exists(source_path):
        return targets

    # Truong hop duong dan la tep don le
    if os.path.isfile(source_path):
        try:
            with open(source_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            filename = os.path.basename(source_path)
            extracted = extract_cookies_from_text(content, filename)
            targets.extend(extracted)
        except Exception:
            # Bo qua loi doc tep don le
            pass
        return targets

    # Truong hop duong dan la thu muc
    if os.path.isdir(source_path):
        for root, _, files in os.walk(source_path):
            for file in files:
                file_lower = file.lower()
                if not (file_lower.endswith(".json") or file_lower.endswith(".txt")):
                    continue
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                    extracted = extract_cookies_from_text(content, file)
                    targets.extend(extracted)
                except Exception:
                    # Bo qua loi doc tep trong thu muc
                    pass
    return targets


def get_plan_folder(plan_name: str) -> str:
    # Phan loai goi cuoc Netflix thanh 4 thu muc chinh: Mobile, Basic, Standard, Premium
    if not plan_name:
        return "Other"
    p = plan_name.lower()
    if "premium" in p:
        return "Premium"
    if "standard" in p or "estándar" in p or "padrão" in p:
        return "Standard"
    if "basic" in p or "básico" in p:
        return "Basic"
    if "mobile" in p or "móvil" in p or "di động" in p:
        return "Mobile"
    return "Other"


def decode_hex_escapes(s: str) -> str:
    # Giai ma cac chuoi escape dang \\xNN va \\uNNNN
    if not s:
        return s
    s = re.sub(r'\\x([0-9A-Fa-f]{2})', lambda m: chr(int(m.group(1), 16)), s)
    s = re.sub(r'\\u([0-9A-Fa-f]{4})', lambda m: chr(int(m.group(1), 16)), s)
    return s.strip()


def extract_account_info(response_text: str, soup=None) -> dict:
    # Trich xuat thong tin chi tiet tai khoan Netflix tu noi dung phan hoi
    res = {
        "plan": "Unknown",
        "email": "Unknown",
        "country": "Unknown",
        "next_bill": "Unknown",
        "payment": "Unknown",
        "phone": "Unknown"
    }
    if not response_text:
        return res

    # 1. Trich xuat localizedPlanName
    plan_m = re.search(
        r'"localizedPlanName"\s*:\s*\{\s*"fieldType"\s*:\s*"String"\s*,\s*"value"\s*:\s*"([^"]+)"',
        response_text
    ) or re.search(r'"localizedPlanName"\s*:\s*"([^"]+)"', response_text)
    if plan_m:
        raw_plan = decode_hex_escapes(plan_m.group(1))
        res["plan"] = raw_plan.replace("miembro\xa0extra", "(Shared Extra Member)")
    elif soup:
        page_text = soup.get_text()
        for candidate in ("Premium", "Standard", "Basic", "Mobile"):
            if candidate.lower() in page_text.lower():
                res["plan"] = candidate
                break

    # 2. Trich xuat emailAddress
    email_m = re.search(r'"emailAddress"\s*:\s*"([^"]+)"', response_text)
    if email_m:
        res["email"] = decode_hex_escapes(email_m.group(1))
    elif soup:
        el = soup.select_one(".account-section-email") or soup.select_one('[data-uia="account-email"]')
        if el and el.text.strip():
            res["email"] = el.text.strip()

    # 3. Trich xuat countryOfSignup
    country_m = re.search(r'"countryOfSignup"\s*:\s*"([^"]+)"', response_text)
    if country_m:
        res["country"] = decode_hex_escapes(country_m.group(1))

    # 4. Trich xuat Next Bill (Ngay gia han)
    bill_m = (
        re.search(r'"nextBillingDate"\s*:\s*\{\s*"fieldType"\s*:\s*"String"\s*,\s*"value"\s*:\s*"([^"]+)"', response_text)
        or re.search(r'"(?:nextBillingDate|formattedNextBillingDate|nextInvoiceDate|billingDate|nextBillingDateFormatted)"\s*:\s*"([^"]+)"', response_text)
    )
    if bill_m:
        res["next_bill"] = decode_hex_escapes(bill_m.group(1))
    elif soup:
        bill_el = (
            soup.select_one('[data-uia="nextBillingDate-item"]')
            or soup.select_one('[data-uia="next-billing-date"]')
            or soup.select_one('.account-section-next-billing-date')
        )
        if bill_el and bill_el.text.strip():
            res["next_bill"] = bill_el.text.strip()

    # 5. Trich xuat Payment (Phuong thuc thanh toan)
    logo_m = (
        re.search(r'"paymentOptionLogo"\s*:\s*"([^"]+)"', response_text)
        or re.search(r'paymentpicker/([A-Za-z0-9_-]+)\.', response_text)
    )
    mop_m = (
        re.search(r'"mopType"\s*:\s*\{\s*"fieldType"\s*:\s*"String"\s*,\s*"value"\s*:\s*"([^"]+)"', response_text)
        or re.search(r'"mopType"\s*:\s*"([^"]+)"', response_text)
        or re.search(r'"paymentMethod"\s*:\s*\{\s*"fieldType"\s*:\s*"String"\s*,\s*"value"\s*:\s*"([^"]+)"', response_text)
        or re.search(r'"paymentMethod"\s*:\s*"([^"]+)"', response_text)
        or re.search(r'"paymentMethod(?:Display|Description)"\s*:\s*"([^"]+)"', response_text)
    )
    last4_m = (
        re.search(r'"(?:cardLast4Digits|last4Digits|accountNumber)"\s*:\s*\{\s*"fieldType"\s*:\s*"String"\s*,\s*"value"\s*:\s*"([^"]+)"', response_text)
        or re.search(r'"(?:cardLast4Digits|last4Digits|accountNumber)"\s*:\s*"([^"]+)"', response_text)
    )

    logo_val = decode_hex_escapes(logo_m.group(1)).upper() if logo_m else ""
    mop_val = decode_hex_escapes(mop_m.group(1)) if mop_m else ""
    last4_val = decode_hex_escapes(last4_m.group(1)) if last4_m else ""

    # Uu tien ten thuong hieu thanh toan cu the (nhu SHOPEEPAY, VISA, MASTERCARD) neu mopType chung chung
    if logo_val and logo_val not in ("UNKNOWN", "NONE"):
        mop_val = logo_val

    if mop_val and last4_val:
        res["payment"] = f"{mop_val} ****{last4_val}"
    elif mop_val:
        res["payment"] = mop_val
    elif last4_val:
        res["payment"] = f"Card ****{last4_val}"
    elif soup:
        mop_el = (
            soup.select_one('.mopType')
            or soup.select_one('[data-uia="payment-details"]')
            or soup.select_one('[data-uia="payment-method"]')
            or soup.select_one('[data-uia="mop-item"]')
            or soup.select_one('.account-section-payment')
        )
        if mop_el and mop_el.text.strip():
            res["payment"] = mop_el.text.strip()

    # 6. Trich xuat Phone (neu co)
    phone_m = re.search(r'"phoneNumber"\s*:\s*"([^"]+)"', response_text)
    if phone_m:
        res["phone"] = decode_hex_escapes(phone_m.group(1))

    return res


def sanitize_filename_part(text: str) -> str:
    # Chuan hoa chuoi de su dung an toan trong ten tep tin tren Windows va Linux
    if not text:
        return "Unknown"
    # Thay the cac ky tu bi cam hoac gay loi tren Windows: * / \ : < > " | ?
    s = str(text).replace("*", "x").replace("/", "-").replace("\\", "-").replace(":", "-")
    s = re.sub(r'[<>\"|?]', '', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s or "Unknown"


def format_cookie_filename(
    country: str,
    email: str,
    plan: str,
    next_bill: str,
    payment: str,
    extra_members: bool = False
) -> str:
    # Dinh dang ten tep tin tai khoan bao gom quoc gia, email, goi, next bill va payment
    safe_country = sanitize_filename_part(country or "Unknown")
    safe_email = re.sub(r'[<>:"/\\|?*]', '_', email or "unknown").strip()
    safe_plan = sanitize_filename_part(plan or "Unknown")
    safe_bill = sanitize_filename_part(next_bill or "Unknown")
    safe_payment = sanitize_filename_part(payment or "Unknown")
    suffix = " - Extra Membership" if extra_members else ""
    return f"[{safe_country}] [{safe_email}] - {safe_plan} - [Bill {safe_bill}] - [Pay {safe_payment}]{suffix}.json"
