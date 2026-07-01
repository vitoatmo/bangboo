"""macOS integration — ganti ikon Dock/app-switcher saat runtime.

Saat dijalankan via `python3`, proses tampil sebagai app Python (ikon roket).
Fungsi ini menimpanya dengan wajah bangboo. Perlu pyobjc:
    pip3 install pyobjc-framework-Cocoa
Kalau pyobjc tidak ada, fungsi diam-diam dilewati (tidak error).
"""
import os


def project_icon():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(root, "assets", "icon.png")


def set_dock_icon(path=None):
    """Set ikon Dock ke `path` (default: assets/icon.png). Return True kalau sukses."""
    path = path or project_icon()
    if not os.path.exists(path):
        return False
    try:
        from AppKit import NSApplication, NSImage
        img = NSImage.alloc().initByReferencingFile_(path)
        if img is None:
            return False
        NSApplication.sharedApplication().setApplicationIconImage_(img)
        return True
    except Exception:
        return False
