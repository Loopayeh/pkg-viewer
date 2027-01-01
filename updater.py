"""Self-update helper for the Hermes game tools (stdlib only, no deps).

Installed builds only (no portable mode):

Flow:
  1. check_in_background() reads GitHub releases in a thread. Stable releases
     only by default; include_prereleases=True also offers pre-releases and
     picks the newest version overall.
  2. The app compares the tag with its own APP_VERSION via is_newer().
  3. On "Download + Install", the installer is downloaded to a temp dir:
     Windows runs the Setup installer (silent) and exits;
     Linux installs the .deb via pkexec + apt, then relaunches.

Nothing here touches tkinter, so it is safe to use from any thread; the
app must marshal UI work back with root.after().
"""
import json as _json
import os as _os
import re as _re
import subprocess as _subprocess
import sys as _sys
import threading as _threading
import urllib.error as _urlerror  # noqa: F401 (kept for future retries)
import urllib.request as _ureq


def parse_version(s):
    """Version string -> comparable key.

    'v1.6.1' -> ((1, 6, 1), (1,))
    '1.19.4-pre2' -> ((1, 19, 4), (0, ((1, 'pre', 2),)))
    A final release sorts after its own pre-releases; numeric parts compare
    numerically (1.11 > 1.2).
    """
    s = (s or "").strip()
    if s[:1].lower() == "v":
        s = s[1:]
    main, _sep, pre = s.partition("-")
    parts = []
    for p in main.split("."):
        d = ""
        for ch in p:
            if ch.isdigit():
                d += ch
            else:
                break
        parts.append(int(d) if d else 0)
    nums = tuple(parts) or (0,)
    if not pre:
        return (nums, (1,))
    tokens = []
    for tok in _re.split(r"[.\-_+]", pre.lower()):
        if not tok:
            continue
        if tok.isdigit():
            tokens.append((0, int(tok), ""))
        else:
            m = _re.match(r"([a-z]+)(\d*)$", tok)
            if m and m.group(2):
                tokens.append((1, m.group(1), int(m.group(2))))
            else:
                tokens.append((1, tok, 0))
    return (nums, (0, tuple(tokens)))


def is_newer(latest_tag, current):
    """True if latest_tag is a strictly newer version than current."""
    la = parse_version(latest_tag)
    cu = parse_version(current)
    na, nb = la[0], cu[0]
    n = max(len(na), len(nb))
    na = na + (0,) * (n - len(na))
    nb = nb + (0,) * (n - len(nb))
    if na != nb:
        return na > nb
    return la[1] > cu[1]


def is_prerelease_tag(tag):
    """True when a version tag carries a pre-release suffix (-pre2, -rc1...)."""
    s = (tag or "").strip()
    if s[:1].lower() == "v":
        s = s[1:]
    _main, sep, pre = s.partition("-")
    return bool(sep and pre.strip())


def release_from_dict(data):
    """Normalize one GitHub release object; None when it is unusable."""
    if not isinstance(data, dict) or not data.get("tag_name"):
        return None
    if data.get("draft"):
        return None
    assets = []
    for a in data.get("assets") or []:
        if isinstance(a, dict) and a.get("browser_download_url"):
            assets.append({"name": a.get("name", ""),
                           "url": a["browser_download_url"],
                           "size": a.get("size", 0) or 0})
    tag = data.get("tag_name", "")
    return {"tag": tag,
            "name": data.get("name", "") or tag,
            "body": data.get("body", "") or "",
            "prerelease": bool(data.get("prerelease")) or is_prerelease_tag(tag),
            "assets": assets}


def select_release(releases, include_prereleases=False):
    """Pick the newest version from a GitHub release list."""
    best = None
    best_key = None
    for data in releases or []:
        rel = release_from_dict(data)
        if rel is None:
            continue
        pre = rel.pop("prerelease")
        if pre and not include_prereleases:
            continue
        key = parse_version(rel["tag"])
        if best is None or key > best_key:
            best, best_key = rel, key
    return best


def fetch_latest(repo, timeout=12, include_prereleases=False):
    """Return the newest GitHub release dict, or None (no release / private
    repo / no network). Never raises. Keys: tag, name, body,
    assets[{name,url,size}]. Stable releases only unless include_prereleases.
    """
    url = _os.environ.get("PKGVIEWER_UPDATE_API") or \
        "https://api.github.com/repos/%s/releases?per_page=100" % repo
    req = _ureq.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "%s updater" % repo,
        "X-GitHub-Api-Version": "2022-11-28",
    })
    try:
        with _ureq.urlopen(req, timeout=timeout) as r:
            data = _json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        return None
    return select_release(data, include_prereleases)


def check_in_background(repo, callback, include_prereleases=False):
    """Fetch the newest release in a daemon thread, then call
    callback(release_or_None). callback runs in the worker thread."""
    def _work():
        try:
            info = fetch_latest(repo, include_prereleases=include_prereleases)
        except Exception:
            info = None
        try:
            callback(info)
        except Exception:
            pass
    _threading.Thread(target=_work, daemon=True).start()


def pick_setup_asset(info):
    """Setup installer asset: PKGViewer-Setup-*.exe first, else first Setup*.exe."""
    assets = (info or {}).get("assets", []) or []
    for a in assets:
        n = (a.get("name", "") or "").lower()
        if n.startswith("pkgviewer-setup") and n.endswith(".exe") and a.get("url"):
            return a
    for a in assets:
        n = (a.get("name", "") or "").lower()
        if "setup" in n and n.endswith(".exe") and a.get("url"):
            return a
    return None


def pick_deb_asset(info):
    """System .deb asset: PKGViewer-*.deb first, else first .deb with a URL."""
    assets = (info or {}).get("assets", []) or []
    for a in assets:
        n = (a.get("name", "") or "").lower()
        if n.startswith("pkgviewer") and n.endswith(".deb") and a.get("url"):
            return a
    for a in assets:
        n = (a.get("name", "") or "").lower()
        if n.endswith(".deb") and a.get("url"):
            return a
    return None


def is_linux_deb():
    """True when running from the system .deb install (/usr/share/pkgviewer)."""
    if not _sys.platform.startswith("linux"):
        return False
    try:
        if _os.path.isfile("/usr/share/pkgviewer/pkgviewer.py"):
            return True
    except Exception:
        pass
    try:
        r = _subprocess.run(["dpkg-query", "-W", "-f=${Status}", "pkgviewer"],
                            capture_output=True, text=True, timeout=10)
        if "install ok installed" in (r.stdout or ""):
            return True
    except Exception:
        pass
    return False


def install_deb(deb_path, timeout=600):
    """Install a .deb via a GUI password prompt. Blocking. (ok, message).

    Uses pkexec + apt-get so postinst (mime/icons) runs. Caller must run
    this off the UI thread, then relaunch + exit on success.
    """
    import shutil as _shutil
    if not _shutil.which("pkexec"):
        return False, "no pkexec — install manually: sudo apt install %s" % deb_path
    try:
        r = _subprocess.run(["pkexec", "apt-get", "install", "-y", deb_path],
                            capture_output=True, text=True, timeout=timeout)
    except Exception as e:
        return False, str(e)
    if r.returncode == 0:
        return True, ""
    err = (r.stderr or r.stdout or "").strip().split("\n")
    return False, (err[-1] if err else "apt-get failed")[:160]


def relaunch_linux_app():
    """Relaunch the app after a .deb upgrade. Returns True if launched."""
    import shutil as _shutil
    cands = []
    if _shutil.which("pkgviewer"):
        cands.append(["pkgviewer"])
    if _os.path.isfile("/usr/bin/pkgviewer"):
        cands.append(["/usr/bin/pkgviewer"])
    cands.append([_sys.executable] + list(_sys.argv))
    for cmd in cands:
        try:
            _subprocess.Popen(cmd, stdin=_subprocess.DEVNULL,
                              stdout=_subprocess.DEVNULL,
                              stderr=_subprocess.DEVNULL, close_fds=True)
            return True
        except Exception:
            continue
    return False


def install_dir():
    """Install dir when running as installed exe, else None."""
    try:
        if not getattr(_sys, "frozen", False):
            return None
        d = _os.path.dirname(_os.path.abspath(_sys.executable))
        if _os.path.isfile(_os.path.join(d, "unins000.exe")):
            return d
    except Exception:
        pass
    return None


def is_installed():
    """True when running from an Inno-installed location."""
    return install_dir() is not None


def run_setup_and_exit(setup_path):
    """Launch Setup installer (silent, per-user) and return True.

    Caller must exit immediately so Setup can overwrite the running exe.
    """
    try:
        flags = getattr(_subprocess, "DETACHED_PROCESS", 0)
        _subprocess.Popen(
            [setup_path, "/SP-", "/SILENT", "/NORESTART",
             "/CLOSEAPPLICATIONS"],
            stdin=_subprocess.DEVNULL, stdout=_subprocess.DEVNULL,
            stderr=_subprocess.DEVNULL, creationflags=flags,
            close_fds=False)
        return True
    except Exception:
        return False


def download(url, dest, progress=None, timeout=120):
    """Download url to dest. progress(got_bytes, total_bytes) is optional."""
    req = _ureq.Request(url, headers={"User-Agent": "updater"})
    with _ureq.urlopen(req, timeout=timeout) as r, open(dest, "wb") as f:
        try:
            total = int(r.getheader("Content-Length") or 0)
        except Exception:
            total = 0
        got = 0
        while True:
            chunk = r.read(256 * 1024)
            if not chunk:
                break
            f.write(chunk)
            got += len(chunk)
            if progress:
                try:
                    progress(got, total)
                except Exception:
                    pass
