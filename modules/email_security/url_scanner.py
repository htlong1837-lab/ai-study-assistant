"""WP-06 — Quét an toàn URL offline bằng luật Heuristic (plan_module_d.md § WP-06 & § 6.2).

Không gọi mạng, phân tích dựa trên cấu trúc URL và tên miền:
1. Trỏ trực tiếp đến IP (IPv4 / IPv6) -> SUSPICIOUS (URL_IP_DIRECT).
2. Dịch vụ rút gọn link -> SUSPICIOUS (URL_SHORTENER).
3. Nhái cấu trúc domain trường trong whitelist (lồng domain thật, biến thể gạch ngang,
   sai 1 ký tự, "<tên>-edu-...") hoặc từ khóa lừa đảo + TLD rủi ro -> MALICIOUS (URL_SPOOFING).
4. Chỉ trùng tên viết tắt trường (fpt, neu, uet...) mà không nhái cấu trúc -> tối đa
   SUSPICIOUS (URL_SCHOOL_TOKEN), để người dùng còn duyệt được thư thật.
5. Domain punycode (xn--) -> SUSPICIOUS (URL_PUNYCODE).
6. Domain không thuộc whitelist nhưng sạch -> SAFE kèm lý do NOT_WHITELISTED (chỉ để thông tin).
"""

from __future__ import annotations

import ipaddress
import re
from urllib.parse import urlparse

from core.contracts import SafetyStatus
from .models import Reason, UrlFinding
from .urls import defang_url

# Các tên miền trường đại học chính thức được công nhận (an toàn)
GENUINE_UNIVERSITY_DOMAINS: list[str] = [
    "hust.edu.vn",
    "vnu.edu.vn",
    "uet.vnu.edu.vn",
    "ptit.edu.vn",
    "fpt.edu.vn",
    "neu.edu.vn",
    "uni.edu.vn",  # domain mẫu của hệ thống
]

# Danh sách dịch vụ rút gọn link phổ biến
SHORTENER_DOMAINS: set[str] = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "gg.gg",
    "cutt.ly",
    "shorturl.at",
    "goo.gl",
    "ow.ly",
    "short.io",
    "rb.gy",
    "is.gd",
    "v.gd",
    "tiny.cc",
}

# Các TLD rủi ro cao thường dùng trong chiến dịch phishing
RISKY_TLDS: set[str] = {
    ".xyz",
    ".top",
    ".tk",
    ".ml",
    ".ga",
    ".cf",
    ".gq",
    ".pw",
    ".cc",
    ".click",
    ".buzz",
    ".cam",
    ".rest",
    ".online",
    ".site",
}

# Các từ khoá / token trường đại học dễ bị giả mạo
UNIVERSITY_TOKENS: set[str] = {
    "hust",
    "vnu",
    "uet",
    "ptit",
    "fpt",
    "neu",
    "eduvn",
    "edu-vn",
    "uni-edu",
    "uni-edu-vn",
}

# Từ khóa lừa đảo nhạy cảm liên quan đến tài khoản / sinh viên
SENSITIVE_PHISHING_KEYWORDS: list[str] = [
    "login",
    "verify",
    "xac-nhan",
    "xacnhan",
    "mat-khau",
    "matkhau",
    "password",
    "tai-khoan",
    "taikhoan",
    "account",
    "banking",
    "hoc-bong",
    "hocbong",
    "trung-thuong",
    "trungthuong",
    "sinhvien",
    "sinh-vien",
    "portal",
    "daotao",
    "dao-tao",
    "bqtac",
    "upgrade",
]


def _whitelist(extra_whitelist: list[str] | None) -> list[str]:
    """Danh sách tin cậy = danh sách cứng GỘP với danh sách người dùng khai báo (F1).

    Gộp chứ không thay thế: ``EMAIL_DOMAIN_WHITELIST`` mặc định rỗng, nếu thay thì
    ``hust.edu.vn.evil.com`` sẽ không còn bị bắt.
    """
    merged = list(GENUINE_UNIVERSITY_DOMAINS)
    for d in extra_whitelist or []:
        d = (d or "").strip().lower().lstrip(".")
        if d and d not in merged:
            merged.append(d)
    return merged


def _is_genuine_university(hostname: str, whitelist: list[str] | None = None) -> bool:
    """Kiểm tra hostname có thuộc danh sách tên miền trường học hợp lệ hay không."""
    for domain in whitelist or GENUINE_UNIVERSITY_DOMAINS:
        if hostname == domain or hostname.endswith("." + domain):
            return True
    return False


def _edit_distance_at_most_one(a: str, b: str) -> bool:
    """True nếu a và b khác nhau đúng 1 ký tự (thay/thêm/bớt)."""
    if a == b:
        return False
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    short, long_ = (a, b) if len(a) < len(b) else (b, a)
    for i in range(len(long_)):
        if long_[:i] + long_[i + 1 :] == short:
            return True
    return False


def _lookalike_of(hostname: str, whitelist: list[str]) -> str | None:
    """Trả domain whitelist mà hostname đang nhái, hoặc None.

    Chỉ tính khi hostname KHÔNG thuộc whitelist (caller đã loại). Bốn dấu hiệu nhái cấu trúc:
      a. domain whitelist nằm trọn vẹn ở nhãn con, theo sau còn nhãn khác
         (``hust.edu.vn.evil.com``);
      b. biến thể gạch ngang của cả domain (``uni-edu-vn.top``) hoặc ``edu-vn`` / ``eduvn``;
      c. ``<tên trường>-edu-...`` (``hust-edu-login.com``);
      d. cách domain whitelist đúng 1 ký tự (``hust.edu.vm``).
    Khớp token đơn lẻ (``fpt``, ``neu``...) KHÔNG đủ để coi là nhái.
    """
    labels = hostname.split(".")
    for d in whitelist:
        # a. domain thật nằm ở ranh giới nhãn, không phải đuôi
        if ("." + d + ".") in ("." + hostname + ".") and not hostname.endswith("." + d):
            return d
        # b. biến thể gạch ngang của cả domain
        if d.replace(".", "-") in hostname:
            return d
        # c. "<nhãn đầu của domain trường>-edu-"
        first = d.split(".")[0]
        if re.search(rf"(?:^|[.\-]){re.escape(first)}-edu-", hostname):
            return d
        # d. sai đúng 1 ký tự so với cả domain, hoặc so với đuôi cùng số nhãn
        k = len(d.split("."))
        tail = ".".join(labels[-k:]) if len(labels) >= k else hostname
        if _edit_distance_at_most_one(hostname, d) or _edit_distance_at_most_one(tail, d):
            return d
    if "edu-vn" in hostname or "eduvn" in hostname:
        return "edu.vn"
    return None


def _extract_hostname(url: str) -> tuple[str, str | None]:
    """Trích xuất hostname và username/userinfo từ URL. Trả về (hostname, userinfo)."""
    raw = url.strip()
    try:
        p = urlparse(raw)
        if not p.scheme and not raw.startswith("//"):
            p = urlparse("//" + raw)

        host = (p.hostname or "").strip().lower()
        userinfo = p.username
        return host, userinfo
    except Exception:
        return "", None


def scan_url(url: str, extra_whitelist: list[str] | None = None) -> UrlFinding:
    """Quét và đánh giá mức độ an toàn của một URL theo luật Heuristic offline.

    Args:
        url: Chuỗi URL cần quét.
        extra_whitelist: Domain tin cậy do người dùng khai báo, GỘP với danh sách cứng.

    Returns:
        UrlFinding với kết quả status (SAFE, SUSPICIOUS, MALICIOUS) và danh sách lý do.
    """
    clean_url = (url or "").strip()
    defanged = defang_url(clean_url)

    def _finding(status: SafetyStatus, reasons: list[Reason]) -> UrlFinding:
        return UrlFinding(url=clean_url, defanged=defanged, status=status, reasons=reasons)

    if not clean_url:
        return _finding(SafetyStatus.SAFE, [])

    hostname, userinfo = _extract_hostname(clean_url)
    if not hostname:
        return _finding(SafetyStatus.SAFE, [])

    whitelist = _whitelist(extra_whitelist)
    reasons: list[Reason] = []
    status = SafetyStatus.SAFE

    # 1. Kiểm tra nếu là tên miền trường học chính thức -> SAFE ngay
    if _is_genuine_university(hostname, whitelist):
        return _finding(SafetyStatus.SAFE, [])

    # 2. Giả mạo bằng userinfo (@): vd https://hust.edu.vn@evil.com
    if userinfo:
        userinfo_lower = userinfo.lower()
        is_userinfo_spoof = (
            any(d in userinfo_lower for d in whitelist)
            or any(t in userinfo_lower for t in UNIVERSITY_TOKENS)
            or "edu" in userinfo_lower
        )
        if is_userinfo_spoof:
            reasons.append(
                Reason(
                    code="URL_SPOOFING",
                    message=(
                        "URL sử dụng ký tự @ để lừa đảo hiển thị tên miền trường học "
                        f"(đích đến thực sự là {hostname})."
                    ),
                )
            )
            return _finding(SafetyStatus.MALICIOUS, reasons)

    # 3. Trỏ trực tiếp đến địa chỉ IP (IPv4 / IPv6) -> SUSPICIOUS (URL_IP_DIRECT)
    try:
        ipaddress.ip_address(hostname)
        reasons.append(
            Reason(
                code="URL_IP_DIRECT",
                message="URL trỏ trực tiếp đến địa chỉ IP thay vì tên miền hợp lệ.",
            )
        )
        status = SafetyStatus.SUSPICIOUS
    except ValueError:
        pass

    # 4. Dịch vụ rút gọn link -> SUSPICIOUS (URL_SHORTENER)
    is_shortener = hostname in SHORTENER_DOMAINS or any(
        hostname.endswith("." + s) for s in SHORTENER_DOMAINS
    )
    if is_shortener:
        reasons.append(
            Reason(
                code="URL_SHORTENER",
                message="Dịch vụ rút gọn link che giấu địa chỉ đích thực sự.",
            )
        )
        status = SafetyStatus.SUSPICIOUS

    # 5. Punycode (xn--) -> SUSPICIOUS: dễ dùng ký tự Unicode giống chữ Latin (A7)
    if any(label.startswith("xn--") for label in hostname.split(".")):
        reasons.append(
            Reason(
                code="URL_PUNYCODE",
                message=(
                    f"Tên miền '{hostname}' dùng mã punycode (xn--), có thể che giấu "
                    "ký tự Unicode giống chữ Latin."
                ),
            )
        )
        status = SafetyStatus.SUSPICIOUS

    # 6. Nhái cấu trúc domain trường trong whitelist -> MALICIOUS (URL_SPOOFING)
    mimicked = _lookalike_of(hostname, whitelist)
    if mimicked:
        reasons.append(
            Reason(
                code="URL_SPOOFING",
                message=(
                    f"Tên miền '{hostname}' nhái tên miền trường '{mimicked}' "
                    "nhưng không thuộc hệ thống tên miền chính thức."
                ),
            )
        )
        return _finding(SafetyStatus.MALICIOUS, reasons)

    # 7. Từ khóa lừa đảo nhạy cảm đi kèm TLD rủi ro -> MALICIOUS (URL_SPOOFING)
    h_no_hyphen = hostname.replace("-", "")
    has_risky_tld = any(hostname.endswith(tld) for tld in RISKY_TLDS)
    has_phishing_keyword = any(
        kw in hostname or kw.replace("-", "") in h_no_hyphen
        for kw in SENSITIVE_PHISHING_KEYWORDS
    )
    if has_risky_tld and has_phishing_keyword:
        reasons.append(
            Reason(
                code="URL_SPOOFING",
                message=(
                    f"Tên miền '{hostname}' chứa từ khóa nhạy cảm và sử dụng đuôi tên miền rủi ro cao."
                ),
            )
        )
        return _finding(SafetyStatus.MALICIOUS, reasons)

    # 8. Chỉ trùng tên viết tắt trường (không nhái cấu trúc) -> tối đa SUSPICIOUS.
    #    Không chặn cứng: fpt.com, neu.edu, phenikaa-uni.edu.vn... có thể là thư thật.
    tokens = set(re.split(r"[^a-z0-9]+", hostname))
    school_tokens = tokens & UNIVERSITY_TOKENS
    if school_tokens or "uni-edu" in hostname:
        reasons.append(
            Reason(
                code="URL_SCHOOL_TOKEN",
                message=(
                    f"Tên miền '{hostname}' chứa tên viết tắt trường "
                    f"({', '.join(sorted(school_tokens)) or 'uni-edu'}) nhưng không nằm trong "
                    "danh sách tên miền chính thức — hãy kiểm tra trước khi mở."
                ),
            )
        )
        status = SafetyStatus.SUSPICIOUS

    # 9. Domain lạ nhưng không có dấu hiệu xấu: SAFE kèm lý do để người dùng biết (A7)
    if not reasons:
        reasons.append(
            Reason(
                code="NOT_WHITELISTED",
                message=f"Tên miền '{hostname}' không nằm trong danh sách tên miền tin cậy.",
            )
        )

    return _finding(status, reasons)


def scan_urls(
    urls: list[str], extra_whitelist: list[str] | None = None
) -> list[UrlFinding]:
    """Quét toàn bộ danh sách URL trong email.

    Args:
        urls: Danh sách các URL cần quét.
        extra_whitelist: Domain tin cậy do người dùng khai báo (gộp với danh sách cứng).

    Returns:
        Danh sách UrlFinding tương ứng cho từng URL.
    """
    return [scan_url(u, extra_whitelist) for u in urls]
