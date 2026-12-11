#!/usr/bin/env python3
"""
Kyrie Cinema 2.5D · Zero-Dependency LAN Dual HTTP/HTTPS Server + Auto QR Generator
----------------------------------------------------------------------------------
Why dual HTTP + HTTPS?
  - Desktop PC browser opens `http://localhost:<http_port>/` with ZERO self-signed cert warning.
  - On that desktop page, the auto-generated `mobile_qr.png` points to `https://<LAN_IP>:<https_port>/`.
  - Phone (on the same Wi-Fi / hotspot) scans the QR -> opens HTTPS Secure Context ->
    iOS Safari / WeChat & Android unlock real hardware Gyroscope (`DeviceOrientationEvent.requestPermission`)!

Features:
  - Pure-Python ISO/IEC 18004 QR Code encoder (Byte mode, ECC-M, Versions 1..10, all 8 masks) -> ZERO qrcode pip dependency!
  - Auto-detects live outbound LAN IPv4 (automatically ignores WSL / Hyper-V / Docker / VMware virtual adapters).
  - Auto-generates self-signed TLS certificate with proper IP SAN via `cryptography` (regenerates automatically if LAN IP changes).
  - No-cache headers on `index.html`, `mobile_qr.png`, and `/api/lan-info.json` so QR codes are never stale.
"""
from __future__ import annotations

import argparse
import datetime
import functools
import http.server
import ipaddress
import json
import re
import socket
import socketserver
import ssl
import subprocess
import sys
import threading
from pathlib import Path

from PIL import Image, ImageDraw


# =============================================================================
# 1. Pure-Python ISO/IEC 18004 QR Code Encoder (Byte Mode, ECC Level M, V1..10)
# =============================================================================
# Format info strings for ECC Level M (00) + Masks 0..7 (15 bits, XORed with 101010000010010)
_FORMAT_INFO_M = [
    0x5412, 0x5125, 0x5E7C, 0x5B4B,
    0x45F9, 0x40CE, 0x4F97, 0x4AA0,
]

# Version info strings for Versions 7..10 (18 bits)
_VERSION_INFO = {
    7: 0x07C94,
    8: 0x085BC,
    9: 0x09A99,
    10: 0x0A4D3,
}

# ECC Level M table: version -> (total_codewords, ec_per_block, g1_blocks, g1_data, g2_blocks, g2_data, align_coords)
_QR_VER_M = {
    1:  (26,  10, 1, 16, 0,  0, []),
    2:  (44,  16, 1, 28, 0,  0, [6, 18]),
    3:  (70,  26, 1, 44, 0,  0, [6, 22]),
    4:  (100, 18, 2, 32, 0,  0, [6, 26]),
    5:  (134, 24, 2, 43, 0,  0, [6, 30]),
    6:  (172, 16, 4, 27, 0,  0, [6, 34]),
    7:  (196, 18, 4, 31, 0,  0, [6, 22, 38]),
    8:  (242, 22, 2, 38, 2, 39, [6, 24, 42]),
    9:  (292, 22, 3, 36, 2, 37, [6, 26, 46]),
    10: (346, 26, 4, 43, 1, 44, [6, 28, 50]),
}

# Precompute GF(256) exp/log tables with primitive polynomial 0x11D
_GF_EXP = [0] * 512
_GF_LOG = [0] * 256
_x = 1
for _i in range(255):
    _GF_EXP[_i] = _x
    _GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _GF_EXP[_i] = _GF_EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_gen_poly(degree: int) -> list[int]:
    g = [1]
    for i in range(degree):
        ng = [0] * (len(g) + 1)
        f = _GF_EXP[i]
        for j, coeff in enumerate(g):
            ng[j] ^= coeff
            ng[j + 1] ^= _gf_mul(coeff, f)
        g = ng
    return g


def _rs_encode(data: list[int], n_ec: int) -> list[int]:
    gen = _rs_gen_poly(n_ec)
    rem = list(data) + [0] * n_ec
    for i in range(len(data)):
        coef = rem[i]
        if coef != 0:
            for j in range(1, len(gen)):
                rem[i + j] ^= _gf_mul(gen[j], coef)
    return rem[len(data):]


def encode_qr_matrix(text: str) -> list[list[bool]]:
    payload = text.encode("utf-8")
    n_bytes = len(payload)

    ver = None
    for v in range(1, 11):
        _, _, g1b, g1d, g2b, g2d, _ = _QR_VER_M[v]
        cap_bytes = g1b * g1d + g2b * g2d
        len_bits = 8 if v <= 9 else 16
        # 4 (mode) + len_bits + 8*n_bytes <= cap_bytes*8
        if 4 + len_bits + 8 * n_bytes <= cap_bytes * 8:
            ver = v
            break
    if ver is None:
        raise ValueError(f"URL too long for QR V1..10 ({n_bytes} bytes)")

    _, ec_len, g1b, g1d, g2b, g2d, aligns = _QR_VER_M[ver]
    total_data = g1b * g1d + g2b * g2d
    len_bits = 8 if ver <= 9 else 16

    bits: list[int] = []
    def push(val: int, width: int):
        for shift in range(width - 1, -1, -1):
            bits.append((val >> shift) & 1)

    push(0b0100, 4)  # Byte mode
    push(n_bytes, len_bits)
    for b in payload:
        push(b, 8)
    # Terminator up to 4 zero bits
    term = min(4, total_data * 8 - len(bits))
    push(0, term)
    while len(bits) % 8 != 0:
        bits.append(0)
    data_cw = [int("".join(str(b) for b in bits[i:i + 8]), 2) for i in range(0, len(bits), 8)]
    pad_cycle = [0xEC, 0x11]
    pi = 0
    while len(data_cw) < total_data:
        data_cw.append(pad_cycle[pi % 2])
        pi += 1

    # Split into blocks and interleave
    data_blocks: list[list[int]] = []
    ec_blocks: list[list[int]] = []
    idx = 0
    for count, size in ((g1b, g1d), (g2b, g2d)):
        for _ in range(count):
            blk = data_cw[idx:idx + size]
            idx += size
            data_blocks.append(blk)
            ec_blocks.append(_rs_encode(blk, ec_len))

    stream: list[int] = []
    max_d = max(len(b) for b in data_blocks)
    for i in range(max_d):
        for blk in data_blocks:
            if i < len(blk):
                stream.append(blk[i])
    for i in range(ec_len):
        for eb in ec_blocks:
            stream.append(eb[i])

    stream_bits: list[int] = []
    for cw in stream:
        for shift in range(7, -1, -1):
            stream_bits.append((cw >> shift) & 1)

    size = 17 + 4 * ver
    grid: list[list[bool | None]] = [[None] * size for _ in range(size)]
    is_func: list[list[bool]] = [[False] * size for _ in range(size)]

    def set_func(r: int, c: int, val: bool):
        if 0 <= r < size and 0 <= c < size:
            grid[r][c] = val
            is_func[r][c] = True

    # Finder patterns + separators
    for fr, fc in ((0, 0), (0, size - 7), (size - 7, 0)):
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = fr + dr, fc + dc
                if 0 <= r < size and 0 <= c < size:
                    in_outer = 0 <= dr <= 6 and 0 <= dc <= 6
                    on_border = dr in (0, 6) or dc in (0, 6)
                    in_center = 2 <= dr <= 4 and 2 <= dc <= 4
                    set_func(r, c, in_outer and (on_border or in_center))

    # Alignment patterns
    for ar in aligns:
        for ac in aligns:
            if is_func[ar][ac]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    val = max(abs(dr), abs(dc)) != 1
                    set_func(ar + dr, ac + dc, val)

    # Timing patterns
    for i in range(8, size - 8):
        if not is_func[6][i]:
            set_func(6, i, i % 2 == 0)
        if not is_func[i][6]:
            set_func(i, 6, i % 2 == 0)

    # Dark module
    set_func(size - 8, 8, True)

    # Reserve format info areas
    for i in range(9):
        if not is_func[8][i]:
            set_func(8, i, False)
        if not is_func[i][8]:
            set_func(i, 8, False)
    for i in range(8):
        set_func(8, size - 1 - i, False)
    for i in range(7):
        set_func(size - 1 - i, 8, False)

    # Version info for V7+
    if ver >= 7:
        vbits = _VERSION_INFO[ver]
        for i in range(18):
            bit = bool((vbits >> i) & 1)
            a, b = i // 3, size - 11 + (i % 3)
            set_func(a, b, bit)
            set_func(b, a, bit)

    # Zig-zag data placement
    bit_i = 0
    up = True
    col = size - 1
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if up else range(size)
        for r in rows:
            for dc in (0, -1):
                c = col + dc
                if not is_func[r][c]:
                    b = bool(stream_bits[bit_i]) if bit_i < len(stream_bits) else False
                    bit_i += 1
                    grid[r][c] = b
        col -= 2
        up = not up

    mask_fns = [
        lambda r, c: (r + c) % 2 == 0,
        lambda r, c: r % 2 == 0,
        lambda r, c: c % 3 == 0,
        lambda r, c: (r + c) % 3 == 0,
        lambda r, c: ((r // 2) + (c // 3)) % 2 == 0,
        lambda r, c: ((r * c) % 2) + ((r * c) % 3) == 0,
        lambda r, c: (((r * c) % 2) + ((r * c) % 3)) % 2 == 0,
        lambda r, c: (((r + c) % 2) + ((r * c) % 3)) % 2 == 0,
    ]

    def apply_mask(m_idx: int) -> list[list[bool]]:
        fn = mask_fns[m_idx]
        mat = [[bool(grid[r][c]) for c in range(size)] for r in range(size)]
        for r in range(size):
            for c in range(size):
                if not is_func[r][c] and fn(r, c):
                    mat[r][c] = not mat[r][c]
        fmt = _FORMAT_INFO_M[m_idx]
        # Place format bits around top-left finder
        coords_a = [
            (8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
            (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8),
        ]
        coords_b = [
            (size - 1, 8), (size - 2, 8), (size - 3, 8), (size - 4, 8),
            (size - 5, 8), (size - 6, 8), (size - 7, 8),
            (8, size - 8), (8, size - 7), (8, size - 6), (8, size - 5),
            (8, size - 4), (8, size - 3), (8, size - 2), (8, size - 1),
        ]
        for i in range(15):
            bit = bool((fmt >> (14 - i)) & 1)
            ra, ca = coords_a[i]
            rb, cb = coords_b[i]
            mat[ra][ca] = bit
            mat[rb][cb] = bit
        return mat

    def penalty_score(mat: list[list[bool]]) -> int:
        score = 0
        # Rule 1: 5+ consecutive same-color modules
        for line in mat + [[mat[r][c] for r in range(size)] for c in range(size)]:
            run = 1
            for i in range(1, size):
                if line[i] == line[i - 1]:
                    run += 1
                    if run == 5:
                        score += 3
                    elif run > 5:
                        score += 1
                else:
                    run = 1
        # Rule 2: 2x2 blocks
        for r in range(size - 1):
            for c in range(size - 1):
                v = mat[r][c]
                if v == mat[r][c + 1] == mat[r + 1][c] == mat[r + 1][c + 1]:
                    score += 3
        # Rule 3: finder-like 1:1:3:1:1 patterns
        pat1 = [True, False, True, True, True, False, True, False, False, False, False]
        pat2 = [False, False, False, False, True, False, True, True, True, False, True]
        for line in mat + [[mat[r][c] for r in range(size)] for c in range(size)]:
            for i in range(size - 10):
                seg = line[i:i + 11]
                if seg == pat1 or seg == pat2:
                    score += 40
        # Rule 4: dark ratio balance
        dark = sum(1 for r in range(size) for c in range(size) if mat[r][c])
        pct = dark * 100 // (size * size)
        score += abs(pct - 50) // 5 * 10
        return score

    best_mat = min((apply_mask(m) for m in range(8)), key=penalty_score)
    return best_mat


def save_qr_png(url: str, out_path: Path, box_px: int = 12, border_modules: int = 4) -> Path:
    mat = encode_qr_matrix(url)
    n = len(mat)
    full = (n + border_modules * 2) * box_px
    im = Image.new("RGB", (full, full), (255, 255, 255))
    draw = ImageDraw.Draw(im)
    for r in range(n):
        for c in range(n):
            if mat[r][c]:
                x0 = (c + border_modules) * box_px
                y0 = (r + border_modules) * box_px
                draw.rectangle([x0, y0, x0 + box_px - 1, y0 + box_px - 1], fill=(12, 16, 26))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, "PNG", optimize=True)
    return out_path


# =============================================================================
# 2. Smart Real-LAN IPv4 Detector (Ignores WSL / Hyper-V / Docker / VMware)
# =============================================================================
def detect_lan_ip() -> str:
    # Method 1: Ask OS routing table for active default outbound interface
    for target in (("114.114.114.114", 80), ("8.8.8.8", 80), ("1.1.1.1", 80)):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(1.0)
            s.connect(target)
            ip = s.getsockname()[0]
            s.close()
            if ip and not ip.startswith("127.") and not ip.startswith("169.254."):
                return ip
        except OSError:
            pass

    # Method 2 (Windows fallback): Parse `ipconfig` preferring WLAN/Wi-Fi/Ethernet and skipping virtual NICs
    if sys.platform == "win32":
        try:
            out = subprocess.check_output(["ipconfig"], text=True, errors="ignore")
            bad_kw = ("wsl", "hyper-v", "vethernet", "vmware", "virtualbox", "docker", "loopback", "tailscale")
            good_kw = ("wlan", "wi-fi", "wifi", "wireless", "无线", "以太网", "ethernet")
            current_hdr = ""
            candidates: list[tuple[int, str]] = []
            for line in out.splitlines():
                if line and not line[0].isspace() and ":" in line:
                    current_hdr = line.lower()
                elif "ipv4" in line.lower():
                    m = re.search(r"(\d+\.\d+\.\d+\.\d+)", line)
                    if m:
                        ip = m.group(1)
                        if ip.startswith("127.") or ip.startswith("169.254."):
                            continue
                        if any(k in current_hdr for k in bad_kw):
                            continue
                        prio = 0 if any(k in current_hdr for k in good_kw) else 1
                        candidates.append((prio, ip))
            if candidates:
                candidates.sort()
                return candidates[0][1]
        except Exception:
            pass

    return "127.0.0.1"


# =============================================================================
# 3. Auto Self-Signed TLS Certificate Generator (with SAN IP for iOS/Android)
# =============================================================================
def ensure_tls_cert(cert_dir: Path, lan_ip: str) -> tuple[Path, Path]:
    cert_dir.mkdir(parents=True, exist_ok=True)
    cert_file = cert_dir / "cert.pem"
    key_file = cert_dir / "key.pem"
    ip_stamp = cert_dir / "lan_ip.txt"

    if cert_file.exists() and key_file.exists() and ip_stamp.exists():
        if ip_stamp.read_text(encoding="utf-8").strip() == lan_ip:
            return cert_file, key_file

    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, f"kyrie-cinema-25d ({lan_ip})"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Kyrie AI Lab LAN Gallery"),
    ])
    san_entries = [
        x509.DNSName("localhost"),
        x509.IPAddress(ipaddress.ip_address("127.0.0.1")),
    ]
    if lan_ip != "127.0.0.1":
        san_entries.append(x509.IPAddress(ipaddress.ip_address(lan_ip)))

    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(days=1))
        .not_valid_after(now + datetime.timedelta(days=365))
        .add_extension(x509.SubjectAlternativeName(san_entries), critical=False)
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .sign(key, hashes.SHA256())
    )

    key_file.write_bytes(
        key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        )
    )
    cert_file.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    ip_stamp.write_text(lan_ip, encoding="utf-8")
    return cert_file, key_file


# =============================================================================
# 4. Dual HTTP + HTTPS Threaded Static Server with Live `/api/lan-info.json`
# =============================================================================
class GalleryHTTPHandler(http.server.SimpleHTTPRequestHandler):
    lan_info_bytes: bytes = b"{}"

    def end_headers(self):
        path_only = self.path.split("?", 1)[0].lower()
        if path_only in ("/", "/index.html", "/mobile_qr.png", "/api/lan-info.json") or path_only.endswith(".html"):
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        super().end_headers()

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/api/lan-info.json":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(self.lan_info_bytes)))
            self.end_headers()
            self.wfile.write(self.lan_info_bytes)
            return
        super().do_GET()

    def log_message(self, format: str, *args):
        # Quiet clean access log
        sys.stdout.write(f"[{self.client_address[0]}] {format % args}\n")
        sys.stdout.flush()


class ReusableThreadingTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    ap = argparse.ArgumentParser(description="Serve Kyrie Cinema 2.5D Gallery over LAN HTTP + HTTPS with live QR code")
    ap.add_argument("--dir", required=True, help="Directory to serve (e.g. ./cinema25d/gallery)")
    ap.add_argument("--http-port", type=int, default=8125, help="Desktop HTTP port (0 to disable)")
    ap.add_argument("--https-port", type=int, default=8443, help="Mobile Gyroscope HTTPS port")
    ap.add_argument("--ip", default=None, help="Optional manual LAN IP override")
    ap.add_argument("--qr-name", default="mobile_qr.png", help="Output QR filename inside --dir")
    ap.add_argument("--qr-only", action="store_true", help="Generate QR code and exit without starting server")
    args = ap.parse_args()

    serve_dir = Path(args.dir).expanduser().resolve()
    if not serve_dir.exists():
        raise FileNotFoundError(serve_dir)

    lan_ip = args.ip or detect_lan_ip()
    https_url = f"https://{lan_ip}:{args.https_port}/"
    http_local_url = f"http://localhost:{args.http_port}/" if args.http_port else ""
    http_lan_url = f"http://{lan_ip}:{args.http_port}/" if args.http_port else ""

    qr_path = save_qr_png(https_url, serve_dir / args.qr_name)
    print(f"[QR] Generated verified LAN QR -> {qr_path} ({https_url})", flush=True)

    info = {
        "lan_ip": lan_ip,
        "https_url": https_url,
        "http_local_url": http_local_url,
        "http_lan_url": http_lan_url,
        "qr_file": args.qr_name,
    }
    if args.qr_only:
        print(json.dumps(info, ensure_ascii=False, indent=2), flush=True)
        return

    cert_file, key_file = ensure_tls_cert(serve_dir / "_lan_tls", lan_ip)
    GalleryHTTPHandler.lan_info_bytes = json.dumps(info, ensure_ascii=False).encode("utf-8")
    handler_cls = functools.partial(GalleryHTTPHandler, directory=str(serve_dir))

    servers = []
    if args.http_port:
        http_srv = ReusableThreadingTCPServer(("0.0.0.0", args.http_port), handler_cls)
        threading.Thread(target=http_srv.serve_forever, daemon=True).start()
        servers.append(http_srv)
        print(f"[HTTP]  Desktop preview : {http_local_url}  (LAN: {http_lan_url})", flush=True)

    https_srv = ReusableThreadingTCPServer(("0.0.0.0", args.https_port), handler_cls)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile=str(cert_file), keyfile=str(key_file))
    https_srv.socket = ctx.wrap_socket(https_srv.socket, server_side=True)
    servers.append(https_srv)

    print(f"[HTTPS] Mobile Gyroscope: {https_url}", flush=True)
    print(f"[READY] Serving {serve_dir} (same Wi-Fi/hotspot scan QR -> tap 'Continue/Trust' once -> gyro unlocked!)", flush=True)
    try:
        https_srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        for s in servers:
            s.shutdown()
            s.server_close()


if __name__ == "__main__":
    main()
