# -*- coding: utf-8 -*-
"""
Doki Doki Club dei Meme 67! — Launcher Ufficiale in Stile Doki Doki!
Supporta DDLC Plus! (Ren'Py 8 — 1080p) e DDLC Normale (Ren'Py 6.99 — 720p).
Palette autentica DDLC (bianco, rosa pastello, wave sidebar, pulsanti scelta e dialogue box).
"""

import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
import urllib.request
import webbrowser
import zipfile
from tkinter import filedialog, messagebox, ttk

try:
    import winsound
except ImportError:
    winsound = None

try:
    from PIL import Image, ImageDraw, ImageFont, ImageTk
except ImportError:
    Image = None
    ImageTk = None

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MOD_FILES_DIR = os.path.join(BASE_DIR, "mod_files")
MANIFEST_NAME = ".meme_mod_manifest.json"
CONFIG_NAME = "meme_mod_config.json"
STASH_DIR_NAME = ".meme_mod_disabled"

APP_VERSION = "1.1.0"
GITHUB_REPO = "OnlyG4BB0/ddlc-club-dei-meme-67"
GITHUB_LATEST_API = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
PATCH_ITA_URL = "https://alliceteam.altervista.org/doki-doki-literature-club-patch-ita/"
ITA_MARKER_NAME = ".meme_ita_patch_installed"


def _parse_version_tuple(tag):
    clean = str(tag or "").strip().lstrip("vV")
    nums = []
    for part in clean.split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        nums.append(int(digits) if digits else 0)
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums[:3])


def _cleanup_old_exe():
    if getattr(sys, "frozen", False):
        old_exe = sys.executable + ".old"
        if os.path.exists(old_exe):
            try:
                os.remove(old_exe)
            except Exception:
                pass


def fetch_latest_release_info(timeout=8):
    req = urllib.request.Request(
        GITHUB_LATEST_API,
        headers={
            "User-Agent": f"DDLC-ClubDeiMeme67-Launcher/{APP_VERSION}",
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8", "replace"))
    tag = data.get("tag_name", "")
    zip_url = None
    zip_size = 0
    for asset in data.get("assets", []):
        name = (asset.get("name") or "").lower()
        if name.endswith(".zip"):
            zip_url = asset.get("browser_download_url")
            zip_size = int(asset.get("size") or 0)
            break
    return {
        "tag": tag,
        "version": tag.lstrip("vV"),
        "title": data.get("name") or tag,
        "notes": data.get("body") or "",
        "html_url": data.get("html_url") or f"https://github.com/{GITHUB_REPO}/releases/latest",
        "zip_url": zip_url,
        "zip_size": zip_size,
    }


def apply_downloaded_update_zip(zip_path, progress_fn=None):
    """Estrae lo ZIP della nuova release in BASE_DIR e auto-aggiorna anche il Launcher .exe!"""
    updated_files = 0
    exe_updated = False
    is_frozen = getattr(sys, "frozen", False)
    cur_exe = os.path.abspath(sys.executable) if is_frozen else None

    with zipfile.ZipFile(zip_path, "r") as zf:
        members = [m for m in zf.infolist() if not m.is_dir()]
        total = max(1, len(members))
        for idx, info in enumerate(members, 1):
            parts = info.filename.replace("\\", "/").split("/")
            # Rimuove la cartella radice DDLC_ClubDeiMeme67_Modpack/ se presente
            if len(parts) > 1 and parts[0].lower().startswith("ddlc_clubdeimeme67"):
                rel = "/".join(parts[1:])
            else:
                rel = "/".join(parts)
            if not rel or ".." in rel.split("/"):
                continue

            dst = os.path.abspath(os.path.join(BASE_DIR, rel.replace("/", os.sep)))
            if not dst.startswith(os.path.abspath(BASE_DIR)):
                continue
            os.makedirs(os.path.dirname(dst), exist_ok=True)

            if is_frozen and os.path.normcase(dst) == os.path.normcase(cur_exe):
                old_exe = cur_exe + ".old"
                try:
                    if os.path.exists(old_exe):
                        os.remove(old_exe)
                    os.rename(cur_exe, old_exe)
                    with zf.open(info, "r") as src_f, open(cur_exe, "wb") as dst_f:
                        shutil.copyfileobj(src_f, dst_f)
                    exe_updated = True
                    updated_files += 1
                except Exception:
                    # Fallback: salva come _new.exe se bloccato
                    alt = cur_exe.replace(".exe", "_new.exe")
                    with zf.open(info, "r") as src_f, open(alt, "wb") as dst_f:
                        shutil.copyfileobj(src_f, dst_f)
                    updated_files += 1
            else:
                with zf.open(info, "r") as src_f, open(dst, "wb") as dst_f:
                    shutil.copyfileobj(src_f, dst_f)
                updated_files += 1

            if progress_fn and (idx % 8 == 0 or idx == total):
                progress_fn(idx, total)

    return updated_files, exe_updated


def install_italian_patch_zip(target_folder, patch_zip_path, log_fn):
    """Installa automaticamente un archivio ZIP della Patch Italiana dentro DDLC Standard."""
    edition, desc = detect_ddlc_edition(target_folder)
    if edition is None:
        raise RuntimeError(desc)
    game_dir = os.path.join(target_folder, "game")
    copied = 0
    with zipfile.ZipFile(patch_zip_path, "r") as zf:
        members = [m for m in zf.infolist() if not m.is_dir()]
        if not members:
            raise RuntimeError("L'archivio ZIP selezionato è vuoto.")
        for info in members:
            norm = info.filename.replace("\\", "/")
            parts = [p for p in norm.split("/") if p]
            if not parts or ".." in parts:
                continue
            lower_parts = [p.lower() for p in parts]
            # Ignora file leggimi/istruzioni fuori da game/
            if "game" in lower_parts:
                g_idx = lower_parts.index("game")
                sub_parts = parts[g_idx + 1:]
            elif any(p.endswith((".rpy", ".rpyc", ".rpa", ".ttf", ".otf")) for p in lower_parts) or "tl" in lower_parts:
                sub_parts = parts
            else:
                continue
            if not sub_parts:
                continue
            # Non sovrascrivere mai il nostro script della mod!
            if sub_parts[-1].lower() in ("zz_custom_names.rpy", "zz_custom_names.rpyc"):
                continue
            dst = os.path.abspath(os.path.join(game_dir, *sub_parts))
            if not dst.startswith(os.path.abspath(game_dir)):
                continue
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with zf.open(info, "r") as src_f, open(dst, "wb") as dst_f:
                shutil.copyfileobj(src_f, dst_f)
            copied += 1
    if copied == 0:
        raise RuntimeError("Nessun file di traduzione trovato nello ZIP (cerca una cartella 'game/' o file .rpy/.rpyc/.rpa).")
    try:
        with open(os.path.join(game_dir, ITA_MARKER_NAME), "w", encoding="utf-8") as mf:
            mf.write(os.path.basename(patch_zip_path))
    except Exception:
        pass
    log_fn(f"Patch Italiana installata ({copied} file in game/)! Ora clicca AVVIA MODDATA~ ♥")
    return copied


def find_patch_ita_zip_in_downloads(since_mtime=0.0):
    dl_dir = os.path.join(os.path.expanduser("~"), "Downloads")
    if not os.path.isdir(dl_dir):
        return None
    best = None
    best_mt = 0.0
    for fn in os.listdir(dl_dir):
        low = fn.lower()
        if not low.endswith(".zip"):
            continue
        if ("patch" in low and "ita" in low) or ("doki" in low and "ita" in low) or ("ddlc" in low and "ita" in low):
            fp = os.path.join(dl_dir, fn)
            try:
                mt = os.path.getmtime(fp)
                sz = os.path.getsize(fp)
            except Exception:
                continue
            if sz > 1024 and mt >= since_mtime and mt > best_mt:
                # Verifica che non sia un file ancora bloccato/incompleto
                try:
                    with zipfile.ZipFile(fp, "r") as zf:
                        if zf.namelist():
                            best = fp
                            best_mt = mt
                except Exception:
                    continue
    return best


def has_italian_patch_installed(target_folder):
    if not target_folder:
        return False
    game_dir = os.path.join(target_folder, "game")
    if os.path.exists(os.path.join(game_dir, ITA_MARKER_NAME)):
        return True
    if os.path.isdir(os.path.join(game_dir, "tl", "italian")):
        return True
    for marker in ("italiano.rpa", "italian.rpa", "script-ch0.rpyc", "script-ch0.rpy"):
        if os.path.exists(os.path.join(game_dir, marker)):
            return True
    return False

WIN_W = 1000
WIN_H = 640

# Palette autentica Doki Doki Literature Club!
DDLC_BG = "#fff4fa"
DDLC_WHITE = "#ffffff"
DDLC_BLUSH = "#ffe6f4"
DDLC_BLUSH_HOVER = "#ffcce8"
DDLC_PINK = "#ff66b2"
DDLC_PINK_HOVER = "#ff85c2"
DDLC_PINK_BORDER = "#ff99cc"
DDLC_PINK_DARK = "#bb3377"
DDLC_TEXT = "#5c2448"
DDLC_TEXT_MUTED = "#8c4a73"


def detect_ddlc_edition(folder):
    if not folder or not os.path.isdir(folder):
        return None, "Cartella non valida"
    game_dir = os.path.join(folder, "game")
    if not os.path.isdir(game_dir):
        return None, "Cartella 'game/' non trovata"

    is_plus = (
        os.path.exists(os.path.join(game_dir, "epic_eos.rpe"))
        or os.path.isdir(os.path.join(game_dir, "ddlcp_py_saveparser"))
        or os.path.isdir(os.path.join(folder, "lib", "py3-windows-x86_64"))
        or "plus" in os.path.basename(folder).lower()
    )
    if is_plus:
        return "plus", "DDLC Plus! (Ren'Py 8 — 1080p)"

    if os.path.exists(os.path.join(game_dir, "scripts.rpa")) or os.path.exists(os.path.join(folder, "DDLC.exe")):
        return "classic", "DDLC Normale (Ren'Py 6.99 — 720p)"

    return None, "Non sembra una cartella di DDLC"


def get_mod_state(folder):
    if not folder or not os.path.isdir(os.path.join(folder, "game")):
        return "invalid"
    game_dir = os.path.join(folder, "game")
    stash_dir = os.path.join(folder, STASH_DIR_NAME)
    if os.path.exists(os.path.join(game_dir, "zz_custom_names.rpy")):
        return "modded"
    if os.path.exists(os.path.join(stash_dir, "zz_custom_names.rpy")):
        return "vanilla_paused"
    return "vanilla_uninstalled"


def auto_find_installations():
    candidates = [
        r"C:\DokiDokiLitClubPlus",
        r"C:\Program Files (x86)\Steam\steamapps\common\Doki Doki Literature Club",
        r"C:\Program Files (x86)\Steam\steamapps\common\Doki Doki Literature Club Plus",
        r"C:\Program Files\Steam\steamapps\common\Doki Doki Literature Club",
        r"C:\Program Files\Steam\steamapps\common\Doki Doki Literature Club Plus",
        r"D:\SteamLibrary\steamapps\common\Doki Doki Literature Club",
        r"D:\SteamLibrary\steamapps\common\Doki Doki Literature Club Plus",
        r"C:\Program Files\Epic Games\DokiDokiLitClubPlus",
        os.path.join(os.path.expanduser("~"), "Desktop", "DDLC-1.1.1-pc"),
        os.path.join(os.path.expanduser("~"), "Downloads", "DDLC-1.1.1-pc"),
    ]
    found = []
    seen = set()
    for path in candidates:
        norm = os.path.normpath(path)
        if norm.lower() in seen:
            continue
        ed, _ = detect_ddlc_edition(norm)
        if ed is not None:
            seen.add(norm.lower())
            found.append(norm)
    return found


def set_launch_mode(target_folder, mode, log_fn, options=None):
    edition, desc = detect_ddlc_edition(target_folder)
    if edition is None:
        raise RuntimeError(desc)

    game_dir = os.path.join(target_folder, "game")
    stash_dir = os.path.join(target_folder, STASH_DIR_NAME)

    if mode == "vanilla":
        os.makedirs(stash_dir, exist_ok=True)
        moved = 0
        for fname in ("zz_custom_names.rpy", "zz_custom_names.rpyc"):
            src = os.path.join(game_dir, fname)
            dst = os.path.join(stash_dir, fname)
            if os.path.exists(src):
                if os.path.exists(dst):
                    os.remove(dst)
                shutil.move(src, dst)
                moved += 1

        _stash_folders = (
            (os.path.join("images", "bg"), "images_bg"),
            (os.path.join("images", "cg"), "images_cg"),
            (os.path.join("images", "gallery_images"), "images_gallery_images"),
            (os.path.join("images", "gallery_thumbnails"), "images_gallery_thumbnails"),
            (os.path.join("gui", "poemgame"), "gui_poemgame"),
            (os.path.join("gui", "virtual_desktop"), "gui_virtual_desktop"),
        )
        for rel_src, stash_name in _stash_folders:
            f_src = os.path.join(game_dir, rel_src)
            f_dst = os.path.join(stash_dir, stash_name)
            if os.path.isdir(f_src):
                if os.path.isdir(f_dst):
                    shutil.rmtree(f_dst)
                shutil.move(f_src, f_dst)
                moved += 1

        if moved > 0:
            log_fn("Modalità Vanilla attivata! Ho messo in pausa la mod senza cancellarla~")
        else:
            log_fn("Il gioco è già in modalità Vanilla originale!")
        return "vanilla"

    if mode == "modded":
        def _sync_latest_mod_script():
            changed = False
            src_rpy = os.path.join(MOD_FILES_DIR, "zz_custom_names.rpy")
            dst_rpy = os.path.join(game_dir, "zz_custom_names.rpy")
            if os.path.exists(src_rpy):
                try:
                    need_update = (not os.path.exists(dst_rpy)) or (
                        open(src_rpy, "rb").read() != open(dst_rpy, "rb").read()
                    )
                except Exception:
                    need_update = True
                if need_update:
                    shutil.copy2(src_rpy, dst_rpy)
                    old_rpyc = os.path.join(game_dir, "zz_custom_names.rpyc")
                    if os.path.exists(old_rpyc):
                        os.remove(old_rpyc)
                    changed = True

            def _sync_file(sf, df):
                nonlocal changed
                if not os.path.isfile(sf):
                    return
                need = (
                    (not os.path.exists(df))
                    or (os.path.getsize(sf) != os.path.getsize(df))
                    or (int(os.path.getmtime(sf)) > int(os.path.getmtime(df)) + 1)
                )
                if need:
                    os.makedirs(os.path.dirname(df), exist_ok=True)
                    shutil.copy2(sf, df)
                    changed = True

            def _sync_tree(src_root, dst_root):
                if not os.path.isdir(src_root):
                    return
                for r, _, files in os.walk(src_root):
                    for fn in files:
                        sf = os.path.join(r, fn)
                        rel = os.path.relpath(sf, src_root)
                        _sync_file(sf, os.path.join(dst_root, rel))

            for rel_f in (
                "meme_sprites/sayori.png",
                "meme_sprites/monika.png",
                "meme_sprites/natsuki.png",
                "meme_sprites/yuri.png",
                "meme_sprites/menu_bg.png",
                "meme_sprites/menu_music.mp3",
                "meme_sprites/sega_intro.webm",
            ):
                _sync_file(
                    os.path.join(MOD_FILES_DIR, rel_f.replace("/", os.sep)),
                    os.path.join(game_dir, rel_f.replace("/", os.sep)),
                )

            sync_dirs = [
                ("meme_sprites/sayori_poses", "meme_sprites/sayori_poses"),
                ("meme_sprites/monika_poses", "meme_sprites/monika_poses"),
                ("meme_sprites/natsuki_poses", "meme_sprites/natsuki_poses"),
                ("meme_sprites/yuri_poses", "meme_sprites/yuri_poses"),
                ("meme_sprites/fx", "meme_sprites/fx"),
                ("meme_sprites/cg", "meme_sprites/cg"),
                ("meme_sprites/bgm", "meme_sprites/bgm"),
                ("meme_sprites/sfx", "meme_sprites/sfx"),
                ("gui/poemgame", "gui/poemgame"),
                ("images/cg", "images/cg"),
                ("images_classic/bg" if edition == "classic" else "images/bg", "images/bg"),
            ]
            if edition == "plus":
                sync_dirs.extend([
                    ("images/gallery_images", "images/gallery_images"),
                    ("images/gallery_thumbnails", "images/gallery_thumbnails"),
                    ("gui/virtual_desktop", "gui/virtual_desktop"),
                ])
            for src_rel, dst_rel in sync_dirs:
                _sync_tree(
                    os.path.join(MOD_FILES_DIR, src_rel.replace("/", os.sep)),
                    os.path.join(game_dir, dst_rel.replace("/", os.sep)),
                )

            # Rimuove eventuali vecchi CG .png obsoleti sostituiti dai .jpg v1.1.0
            cg_dst = os.path.join(game_dir, "meme_sprites", "cg")
            if os.path.isdir(cg_dst):
                for fn in os.listdir(cg_dst):
                    if fn.lower().endswith(".png"):
                        jpg_twin = os.path.join(cg_dst, os.path.splitext(fn)[0] + ".jpg")
                        if os.path.exists(jpg_twin):
                            try:
                                os.remove(os.path.join(cg_dst, fn))
                                changed = True
                            except Exception:
                                pass
            return changed

        state = get_mod_state(target_folder)
        if state == "vanilla_paused":
            for fname in ("zz_custom_names.rpy", "zz_custom_names.rpyc"):
                src = os.path.join(stash_dir, fname)
                dst = os.path.join(game_dir, fname)
                if os.path.exists(src):
                    if os.path.exists(dst):
                        os.remove(dst)
                    shutil.move(src, dst)

            _restore_folders = (
                ("images_bg", os.path.join("images", "bg")),
                ("images_cg", os.path.join("images", "cg")),
                ("images_gallery_images", os.path.join("images", "gallery_images")),
                ("images_gallery_thumbnails", os.path.join("images", "gallery_thumbnails")),
                ("gui_poemgame", os.path.join("gui", "poemgame")),
                ("gui_virtual_desktop", os.path.join("gui", "virtual_desktop")),
            )
            for stash_name, rel_dst in _restore_folders:
                f_src = os.path.join(stash_dir, stash_name)
                f_dst = os.path.join(game_dir, rel_dst)
                if os.path.isdir(f_src):
                    os.makedirs(os.path.dirname(f_dst), exist_ok=True)
                    if os.path.isdir(f_dst):
                        shutil.rmtree(f_dst)
                    shutil.move(f_src, f_dst)

            try:
                if os.path.isdir(stash_dir) and not os.listdir(stash_dir):
                    os.rmdir(stash_dir)
            except Exception:
                pass
            _sync_latest_mod_script()
            log_fn("Modalità Moddata riattivata e aggiornata! Pronti per il Club dei Meme 67! ♥")
            return "modded"

        if state == "vanilla_uninstalled":
            log_fn("Prima installazione in corso... preparo tutto per il Club dei Meme 67! ♥")
            install_modpack(
                target_folder,
                options or {"sprites": True, "dialogues": True, "backgrounds": True, "audio": True},
                log_fn,
            )
            return "modded"

        if _sync_latest_mod_script():
            log_fn("Script della mod aggiornato automaticamente all'ultima versione! Si vola bro~ ♥")
        else:
            log_fn("Modalità Moddata già attiva e pronta! Si vola bro~ ♥")
        return "modded"

    raise ValueError(f"Modalità sconosciuta: {mode}")


def install_modpack(target_folder, options, log_fn):
    edition, desc = detect_ddlc_edition(target_folder)
    if edition is None:
        raise RuntimeError(desc)

    stash_dir = os.path.join(target_folder, STASH_DIR_NAME)
    if os.path.isdir(stash_dir):
        shutil.rmtree(stash_dir, ignore_errors=True)

    game_dir = os.path.join(target_folder, "game")
    installed_files = []
    installed_dirs = []

    log_fn(f"Installazione su {desc} in corso...")

    def copy_file(src, rel_dst):
        dst = os.path.join(game_dir, rel_dst.replace("/", os.sep))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        installed_files.append(rel_dst.replace("\\", "/"))

    def copy_tree_rel(src_root, rel_prefix):
        for root, _, files in os.walk(src_root):
            for fn in files:
                full_src = os.path.join(root, fn)
                sub = os.path.relpath(full_src, src_root)
                copy_file(full_src, os.path.join(rel_prefix, sub))
        installed_dirs.append(rel_prefix.replace("\\", "/"))

    if options["sprites"]:
        ms_src = os.path.join(MOD_FILES_DIR, "meme_sprites")
        for fn in ("sayori.png", "monika.png", "natsuki.png", "yuri.png", "LEGGIMI.txt"):
            p = os.path.join(ms_src, fn)
            if os.path.exists(p):
                copy_file(p, f"meme_sprites/{fn}")
        for sub in ("sayori_poses", "monika_poses", "natsuki_poses", "yuri_poses", "fx", "cg"):
            sp = os.path.join(ms_src, sub)
            if os.path.isdir(sp):
                copy_tree_rel(sp, f"meme_sprites/{sub}")
        # Rimuove eventuali vecchi CG .png di versioni precedenti sostituiti dai .jpg
        cg_dst_dir = os.path.join(game_dir, "meme_sprites", "cg")
        if os.path.isdir(cg_dst_dir):
            for old_fn in os.listdir(cg_dst_dir):
                if old_fn.lower().endswith(".png"):
                    twin = os.path.join(cg_dst_dir, os.path.splitext(old_fn)[0] + ".jpg")
                    if os.path.exists(twin):
                        try:
                            os.remove(os.path.join(cg_dst_dir, old_fn))
                        except Exception:
                            pass
        pg_src = os.path.join(MOD_FILES_DIR, "gui", "poemgame")
        if os.path.isdir(pg_src):
            copy_tree_rel(pg_src, "gui/poemgame")
        cg_cred_src = os.path.join(MOD_FILES_DIR, "images", "cg")
        if os.path.isdir(cg_cred_src):
            copy_tree_rel(cg_cred_src, "images/cg")

    if options["backgrounds"]:
        menu_bg = os.path.join(MOD_FILES_DIR, "meme_sprites", "menu_bg.png")
        if os.path.exists(menu_bg):
            copy_file(menu_bg, "meme_sprites/menu_bg.png")
        sega_vid = os.path.join(MOD_FILES_DIR, "meme_sprites", "sega_intro.webm")
        if os.path.exists(sega_vid):
            copy_file(sega_vid, "meme_sprites/sega_intro.webm")
        bg_src = os.path.join(MOD_FILES_DIR, "images_classic" if edition == "classic" else "images", "bg")
        if os.path.isdir(bg_src):
            copy_tree_rel(bg_src, "images/bg")
        if edition == "plus":
            for rel_dir in ("images/gallery_images", "images/gallery_thumbnails", "gui/virtual_desktop"):
                vd_src = os.path.join(MOD_FILES_DIR, rel_dir.replace("/", os.sep))
                if os.path.isdir(vd_src):
                    copy_tree_rel(vd_src, rel_dir)

    if options["audio"]:
        mm = os.path.join(MOD_FILES_DIR, "meme_sprites", "menu_music.mp3")
        if os.path.exists(mm):
            copy_file(mm, "meme_sprites/menu_music.mp3")
        for sub in ("bgm", "sfx"):
            sp = os.path.join(MOD_FILES_DIR, "meme_sprites", sub)
            if os.path.isdir(sp):
                copy_tree_rel(sp, f"meme_sprites/{sub}")

    copy_file(os.path.join(MOD_FILES_DIR, "zz_custom_names.rpy"), "zz_custom_names.rpy")

    old_rpyc = os.path.join(game_dir, "zz_custom_names.rpyc")
    if os.path.exists(old_rpyc):
        os.remove(old_rpyc)

    cfg = {
        "enable_sprites": bool(options["sprites"]),
        "enable_dialogues": bool(options["dialogues"]),
        "enable_hud": bool(options["dialogues"]),
        "enable_audio": bool(options["audio"]),
        "enable_menu_bg": bool(options["backgrounds"]),
        "edition": edition,
    }
    cfg_dst = os.path.join(game_dir, CONFIG_NAME)
    with open(cfg_dst, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)
    installed_files.append(CONFIG_NAME)

    manifest = {
        "modpack": "Doki Doki Club dei Meme 67!",
        "edition": edition,
        "files": sorted(set(installed_files)),
        "dirs": sorted(set(installed_dirs)),
    }
    manifest_dst = os.path.join(game_dir, MANIFEST_NAME)
    with open(manifest_dst, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    log_fn(f"Fatto! Modpack installata ({len(manifest['files'])} file) — +1000 Aura! ♥")
    return len(manifest["files"])


def uninstall_modpack(target_folder, log_fn):
    game_dir = os.path.join(target_folder, "game")
    stash_dir = os.path.join(target_folder, STASH_DIR_NAME)
    manifest_path = os.path.join(game_dir, MANIFEST_NAME)
    removed = 0

    if os.path.isdir(stash_dir):
        shutil.rmtree(stash_dir, ignore_errors=True)
        removed += 1

    if os.path.exists(manifest_path):
        with open(manifest_path, "r", encoding="utf-8") as f:
            manifest = json.load(f)
        for rel in manifest.get("files", []):
            p = os.path.join(game_dir, rel.replace("/", os.sep))
            if os.path.exists(p):
                os.remove(p)
                removed += 1
        os.remove(manifest_path)

    for extra in ("zz_custom_names.rpy", "zz_custom_names.rpyc", CONFIG_NAME):
        ep = os.path.join(game_dir, extra)
        if os.path.exists(ep):
            os.remove(ep)
            removed += 1

    for drel in (
        "meme_sprites",
        os.path.join("images", "bg"),
        os.path.join("images", "cg"),
        os.path.join("images", "gallery_images"),
        os.path.join("images", "gallery_thumbnails"),
        os.path.join("gui", "poemgame"),
        os.path.join("gui", "virtual_desktop"),
    ):
        dp = os.path.join(game_dir, drel)
        if os.path.isdir(dp):
            shutil.rmtree(dp, ignore_errors=True)

    log_fn(f"Disinstallazione completata ({removed} elementi rimossi). DDLC è tornato originale~")
    return removed


def _load_pil_font(names, size):
    for n in names:
        p = os.path.join(r"C:\Windows\Fonts", n)
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def build_ddlc_backdrop_pil(width, height):
    """
    Crea lo sfondo autentico in stile Doki Doki Literature Club!:
    - Sfondo a pois rosa DDLC sull'intera finestra;
    - Tutti e 4 i personaggi di menu_bg.png visibili nella metà destra;
    - Sidebar sinistra bianca/rosa pastello con bordo ondulato stile main_menu di DDLC;
    - Titolo DDLC bianco con contorno rosa spesso in alto a sinistra!
    """
    if Image is None:
        return None

    # Base: classico sfondo a pois rosa DDLC sull'intera finestra
    img = Image.new("RGBA", (width, height), (255, 255, 255, 255))
    d_bg = ImageDraw.Draw(img)
    for y in range(24, height + 40, 70):
        for x in range(24, width + 40, 70):
            ox = 35 if ((y - 24) // 70) % 2 else 0
            d_bg.ellipse([x + ox - 18, y - 18, x + ox + 18, y + 18], fill=(255, 217, 238, 255))

    # Posiziona l'intera artwork di menu_bg.png nella zona destra (x: 395..width) così si vedono TUTTI E 4 i personaggi!
    bg_path = os.path.join(MOD_FILES_DIR, "meme_sprites", "menu_bg.png")
    if os.path.exists(bg_path):
        art = Image.open(bg_path).convert("RGBA")
        # Ritaglia leggermente il bordo sinistro vuoto del logo per centrare al massimo i 4 personaggi
        aw, ah = art.size
        art_crop = art.crop((int(aw * 0.14), 0, aw, ah))
        right_w = width - 385
        scale = min(right_w / float(art_crop.width), (height - 10) / float(art_crop.height))
        # Allarga leggermente per riempire bene la metà destra mantenendo i 4 personaggi interi
        scale = max(scale, right_w / float(art_crop.width))
        nw, nh = int(art_crop.width * scale), int(art_crop.height * scale)
        art_resized = art_crop.resize((nw, nh), Image.Resampling.LANCZOS)
        paste_x = width - nw
        paste_y = max(0, (height - nh) // 2)
        img.paste(art_resized, (paste_x, paste_y), art_resized)

    # Sidebar sinistra ondulata in stile ufficiale DDLC main_menu (opaca e pulita, senza buchi!)
    base_x = 398
    outer_pts = [(0, 0)]
    inner_pts = [(0, 0)]
    for y in range(0, height + 1, 4):
        wave = math.sin(y * 0.0135) * 12.0 + math.cos(y * 0.0055) * 7.0
        outer_pts.append((int(base_x + 12 + wave), y))
        inner_pts.append((int(base_x + wave), y))
    outer_pts.append((0, height))
    inner_pts.append((0, height))

    sidebar_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d_sb = ImageDraw.Draw(sidebar_layer)
    d_sb.polygon(outer_pts, fill=(255, 145, 200, 255))
    d_sb.polygon(inner_pts, fill=(255, 245, 251, 255))

    # Pois rosa delicati OPACHI sopra la sidebar (nessun buco trasparente!)
    for py in range(36, height, 68):
        for px in range(28, base_x - 24, 68):
            ox = 34 if ((py - 36) // 68) % 2 else 0
            if px + ox < base_x - 20:
                d_sb.ellipse([px + ox - 9, py - 9, px + ox + 9, py + 9], fill=(255, 232, 245, 255))

    # Titolo in vero stile DDLC (bianco con contorno rosa spesso #bb3377)
    f_title = _load_pil_font(["comicbd.ttf", "arialbd.ttf"], 31)
    f_sub = _load_pil_font(["comicbd.ttf", "segoeuib.ttf", "arialbd.ttf"], 13)

    title_txt = "Club dei Meme 67!"
    tx, ty = 28, 22
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            if dx * dx + dy * dy <= 18:
                d_sb.text((tx + dx, ty + dy), title_txt, font=f_title, fill=(187, 51, 119, 255))
    d_sb.text((tx, ty), title_txt, font=f_title, fill=(255, 255, 255, 255))

    sub_txt = "~ Doki Doki Universal Launcher ~"
    for dx in (-2, 0, 2):
        for dy in (-2, 0, 2):
            if dx or dy:
                d_sb.text((tx + 12 + dx, ty + 46 + dy), sub_txt, font=f_sub, fill=(255, 255, 255, 255))
    d_sb.text((tx + 12, ty + 46), sub_txt, font=f_sub, fill=(214, 51, 132, 255))

    # Linea divisoria rosa carina sotto il titolo
    d_sb.rounded_rectangle([22, 94, base_x - 24, 98], radius=2, fill=(255, 153, 204, 255))

    return Image.alpha_composite(img, sidebar_layer).convert("RGB")


def make_ddlc_button(
    parent,
    text,
    command,
    bg=DDLC_BLUSH,
    hover_bg=DDLC_BLUSH_HOVER,
    fg=DDLC_PINK_DARK,
    hover_fg="#8a1452",
    border=DDLC_PINK_BORDER,
    font=("Comic Sans MS", 10, "bold"),
    padx=12,
    pady=8,
):
    wrap = tk.Frame(parent, bg=border, padx=2, pady=2)
    btn = tk.Button(
        wrap,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=hover_bg,
        activeforeground=hover_fg,
        font=font,
        relief="flat",
        bd=0,
        cursor="hand2",
        padx=padx,
        pady=pady,
    )
    btn.pack(fill="both", expand=True)

    def _enter(_e):
        btn.configure(bg=hover_bg, fg=hover_fg)
        wrap.configure(bg=DDLC_PINK)

    def _leave(_e):
        btn.configure(bg=bg, fg=fg)
        wrap.configure(bg=border)

    btn.bind("<Enter>", _enter)
    btn.bind("<Leave>", _leave)
    return wrap


class ModpackLauncherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        _cleanup_old_exe()
        self.title(f"♥ Doki Doki Club dei Meme 67! — Launcher v{APP_VERSION} ♥")
        self.geometry(f"{WIN_W}x{WIN_H}")
        self.resizable(False, False)
        self.configure(bg=DDLC_BG)

        self.update_idletasks()
        sx = (self.winfo_screenwidth() - WIN_W) // 2
        sy = (self.winfo_screenheight() - WIN_H) // 2
        self.geometry(f"{WIN_W}x{WIN_H}+{sx}+{sy}")

        self.found_paths = auto_find_installations()
        self.path_var = tk.StringVar(value=self.found_paths[0] if self.found_paths else "")
        self.edition_var = tk.StringVar(value="♥ Seleziona cartella DDLC")
        self.state_var = tk.StringVar(value="★ Stato: --")
        self.dialogue_var = tk.StringVar(
            value=f"\"Benvenuto nel Club dei Meme 67 (v{APP_VERSION})! Scegli se avviare la versione Moddata o quella Vanilla originale~\""
        )
        self.latest_release = None
        self.updating = False
        self.watching_ita = False

        self.opt_sprites = tk.BooleanVar(value=True)
        self.opt_dialogues = tk.BooleanVar(value=True)
        self.opt_backgrounds = tk.BooleanVar(value=True)
        self.opt_audio = tk.BooleanVar(value=True)

        self._style_ttk()
        self._build_ui()
        self._refresh_edition()
        # Controlla aggiornamenti su GitHub in background senza rallentare l'avvio
        self.after(700, lambda: self._check_updates_async(silent=True))

    def _style_ttk(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(
            "DDLC.TCombobox",
            fieldbackground=DDLC_WHITE,
            background=DDLC_BLUSH,
            foreground=DDLC_TEXT,
            arrowcolor=DDLC_PINK_DARK,
            bordercolor=DDLC_PINK_BORDER,
            lightcolor=DDLC_PINK_BORDER,
            darkcolor=DDLC_PINK_BORDER,
        )

    def _build_ui(self):
        self.canvas = tk.Canvas(self, width=WIN_W, height=WIN_H, highlightthickness=0, bg=DDLC_BG)
        self.canvas.pack(fill="both", expand=True)

        backdrop_img = build_ddlc_backdrop_pil(WIN_W, WIN_H)
        self.bg_photo = ImageTk.PhotoImage(backdrop_img) if backdrop_img is not None else None
        if self.bg_photo is not None:
            self.canvas.create_image(0, 0, anchor="nw", image=self.bg_photo)

        # ---------------- SIDEBAR SINISTRA IN STILE DDLC ----------------
        left = tk.Frame(self, bg=DDLC_BG)
        self.canvas.create_window(18, 110, anchor="nw", window=left, width=364, height=WIN_H - 126)

        # Card 1: Cartella DDLC
        c1_outer = tk.Frame(left, bg=DDLC_PINK_BORDER, padx=2, pady=2)
        c1_outer.pack(fill="x", pady=(0, 10))
        c1 = tk.Frame(c1_outer, bg=DDLC_WHITE, padx=12, pady=10)
        c1.pack(fill="both", expand=True)

        tk.Label(
            c1,
            text="♥  Cartella di Doki Doki (Plus o Normale)",
            font=("Comic Sans MS", 9, "bold"),
            fg=DDLC_PINK_DARK,
            bg=DDLC_WHITE,
        ).pack(anchor="w", pady=(0, 5))

        self.combo = ttk.Combobox(c1, textvariable=self.path_var, values=self.found_paths, style="DDLC.TCombobox")
        self.combo.pack(fill="x", pady=(0, 7))
        self.combo.bind("<<ComboboxSelected>>", lambda _e: self._refresh_edition())
        self.path_var.trace_add("write", lambda *_: self._refresh_edition())

        pbtns = tk.Frame(c1, bg=DDLC_WHITE)
        pbtns.pack(fill="x")
        make_ddlc_button(
            pbtns, "Sfoglia...", self._browse_folder,
            bg=DDLC_BLUSH, hover_bg=DDLC_BLUSH_HOVER, fg=DDLC_TEXT,
            font=("Segoe UI", 8, "bold"), padx=8, pady=4,
        ).pack(side="left", fill="x", expand=True, padx=(0, 5))
        make_ddlc_button(
            pbtns, "Apri Cartella", self._open_folder,
            bg="#fff9fc", hover_bg=DDLC_BLUSH, fg=DDLC_TEXT,
            font=("Segoe UI", 8, "bold"), padx=8, pady=4,
        ).pack(side="left", fill="x", expand=True, padx=(5, 0))

        # Card 2: Moduli DDLC
        c2_outer = tk.Frame(left, bg=DDLC_PINK_BORDER, padx=2, pady=2)
        c2_outer.pack(fill="x", pady=(0, 10))
        c2 = tk.Frame(c2_outer, bg=DDLC_WHITE, padx=12, pady=10)
        c2.pack(fill="both", expand=True)

        tk.Label(
            c2,
            text="♡  Contenuti della Modpack",
            font=("Comic Sans MS", 9, "bold"),
            fg=DDLC_PINK_DARK,
            bg=DDLC_WHITE,
        ).pack(anchor="w", pady=(0, 4))

        checks = [
            (self.opt_sprites, "Sprite, 20 espressioni, 28 CG storia, 20 Crediti & Chibi"),
            (self.opt_dialogues, "Dialoghi Club 67 puliti, HUD Aura/STOP & Minigioco"),
            (self.opt_backgrounds, "Intro SEGA, Menu custom, Sfondi 67 & WAIFU OS 67"),
            (self.opt_audio, "Tarantella, 4 BGM, SFX & Soundboard (FLEX/SEGA/VANN)"),
        ]
        for var, label in checks:
            tk.Checkbutton(
                c2,
                text=label,
                variable=var,
                bg=DDLC_WHITE,
                fg=DDLC_TEXT,
                selectcolor=DDLC_BLUSH,
                activebackground=DDLC_WHITE,
                activeforeground=DDLC_PINK_DARK,
                font=("Segoe UI", 8),
                anchor="w",
            ).pack(fill="x", pady=2)

        # Card 3: Gestione + BOOM!
        c3_outer = tk.Frame(left, bg=DDLC_PINK_BORDER, padx=2, pady=2)
        c3_outer.pack(fill="x", pady=(0, 10))
        c3 = tk.Frame(c3_outer, bg=DDLC_WHITE, padx=10, pady=10)
        c3.pack(fill="both", expand=True)

        tk.Label(
            c3,
            text="★  Gestione Rapida",
            font=("Comic Sans MS", 9, "bold"),
            fg=DDLC_PINK_DARK,
            bg=DDLC_WHITE,
        ).pack(anchor="w", pady=(0, 6))

        r_act = tk.Frame(c3, bg=DDLC_WHITE)
        r_act.pack(fill="x")

        make_ddlc_button(
            r_act, "♡ Installa", self._on_install,
            bg="#ffe0f0", hover_bg="#ffb8de", fg="#9c185b",
            font=("Comic Sans MS", 8, "bold"), padx=6, pady=6,
        ).pack(side="left", fill="x", expand=True, padx=(0, 4))

        self.update_btn_wrap = make_ddlc_button(
            r_act, "↻ Aggiorna", lambda: self._on_update_click(),
            bg="#ecfdf5", hover_bg="#d1fae5", fg="#047857", border="#6ee7b7",
            font=("Comic Sans MS", 8, "bold"), padx=6, pady=6,
        )
        self.update_btn_wrap.pack(side="left", fill="x", expand=True, padx=(0, 4))
        self.update_btn = self.update_btn_wrap.winfo_children()[0]

        make_ddlc_button(
            r_act, "♪ BOOM", self._test_boom,
            bg="#fff3cc", hover_bg="#ffe28a", fg="#8c4800", border="#f5b841",
            font=("Comic Sans MS", 8, "bold"), padx=6, pady=6,
        ).pack(side="left")

        r_uninst = tk.Frame(c3, bg=DDLC_WHITE)
        r_uninst.pack(fill="x", pady=(6, 0))
        make_ddlc_button(
            r_uninst, "♥ Patch ITA Dialoghi (DDLC Standard)", self._open_ita_patch,
            bg="#e6f7ff", hover_bg="#cceeff", fg="#0b5394", border="#85c1e9",
            font=("Segoe UI", 8, "bold"), padx=8, pady=5,
        ).pack(fill="x", pady=(0, 5))
        make_ddlc_button(
            r_uninst, "✕ Disinstalla Modpack (Ripristina DDLC Originale)", self._on_uninstall,
            bg="#fff0f3", hover_bg="#ffd6df", fg="#a61e3e", border="#f29cb0",
            font=("Segoe UI", 8, "bold"), padx=8, pady=5,
        ).pack(fill="x")

        # Mini credito DDLC style in basso a sinistra
        tk.Label(
            left,
            text=f"♥ v{APP_VERSION} • DDLC Plus! (1080p) & DDLC Normale (720p) ♥",
            font=("Segoe UI", 8, "italic"),
            fg=DDLC_TEXT_MUTED,
            bg=DDLC_BG,
        ).pack(side="bottom", pady=(4, 0))

        # ---------------- AREA DESTRA: BADGE + SCELTE DDLC + DIALOGUE BOX ----------------
        # Badge di stato in alto a destra (stile targhetta bianca/rosa DDLC)
        badge_outer = tk.Frame(self, bg=DDLC_PINK, padx=2, pady=2)
        self.canvas.create_window(WIN_W - 18, 16, anchor="ne", window=badge_outer)
        badge = tk.Frame(badge_outer, bg=DDLC_WHITE, padx=14, pady=7)
        badge.pack()

        self.edition_lbl = tk.Label(
            badge,
            textvariable=self.edition_var,
            font=("Comic Sans MS", 9, "bold"),
            fg=DDLC_PINK_DARK,
            bg=DDLC_WHITE,
        )
        self.edition_lbl.pack(anchor="e")
        self.state_lbl = tk.Label(
            badge,
            textvariable=self.state_var,
            font=("Segoe UI", 9, "bold"),
            fg=DDLC_TEXT,
            bg=DDLC_WHITE,
        )
        self.state_lbl.pack(anchor="e")

        # Pulsanti scelta ufficiali in stile DDLC (sopra il dialogue box!)
        choices_frame = tk.Frame(self, bg="", bd=0)
        # Usiamo due finestre canvas separate per mantenere lo sfondo trasparente tra i pulsanti!
        btn_mod = make_ddlc_button(
            self,
            "♥   AVVIA MODDATA  (Club dei Meme 67!)   ♥",
            lambda: self._on_launch_mode("modded"),
            bg=DDLC_PINK,
            hover_bg=DDLC_PINK_HOVER,
            fg="#ffffff",
            hover_fg="#ffffff",
            border="#ffffff",
            font=("Comic Sans MS", 12, "bold"),
            padx=18,
            pady=9,
        )
        self.canvas.create_window(WIN_W - 22, WIN_H - 186, anchor="se", window=btn_mod, width=528)

        btn_van = make_ddlc_button(
            self,
            "♡   AVVIA VANILLA  (Gioco Originale)   ♡",
            lambda: self._on_launch_mode("vanilla"),
            bg="#fff6fb",
            hover_bg=DDLC_BLUSH_HOVER,
            fg=DDLC_PINK_DARK,
            hover_fg="#7a1147",
            border=DDLC_PINK_BORDER,
            font=("Comic Sans MS", 11, "bold"),
            padx=18,
            pady=7,
        )
        self.canvas.create_window(WIN_W - 22, WIN_H - 134, anchor="se", window=btn_van, width=528)

        # Vero Dialogue Box di Doki Doki in basso a destra!
        # 1) Box principale rosa pastello con doppio bordo rosa
        dlg_outer = tk.Frame(self, bg=DDLC_PINK_BORDER, padx=3, pady=3)
        self.canvas.create_window(WIN_W - 22, WIN_H - 16, anchor="se", window=dlg_outer, width=528, height=96)
        dlg_inner = tk.Frame(dlg_outer, bg="#fff2f8", padx=16, pady=12, highlightbackground="#ffffff", highlightthickness=2)
        dlg_inner.pack(fill="both", expand=True)

        tk.Label(
            dlg_inner,
            textvariable=self.dialogue_var,
            font=("Comic Sans MS", 10),
            fg=DDLC_TEXT,
            bg="#fff2f8",
            justify="left",
            wraplength=488,
            anchor="nw",
        ).pack(fill="both", expand=True)

        # 2) Namebox Tab ("♥ Club dei Meme") appoggiato sopra il dialogue box a sinistra!
        name_outer = tk.Frame(self, bg=DDLC_PINK_BORDER, padx=2, pady=2)
        self.canvas.create_window(WIN_W - 22 - 512, WIN_H - 110, anchor="sw", window=name_outer)
        name_inner = tk.Frame(name_outer, bg=DDLC_WHITE, padx=14, pady=3)
        name_inner.pack()
        tk.Label(
            name_inner,
            text="♥ Club dei Meme",
            font=("Comic Sans MS", 10, "bold"),
            fg=DDLC_PINK_DARK,
            bg=DDLC_WHITE,
        ).pack()

    def _say(self, msg):
        self.dialogue_var.set(f"\"{msg}\"")
        self.update_idletasks()

    def _browse_folder(self):
        chosen = filedialog.askdirectory(title="Seleziona la cartella principale di DDLC (dove c'è DDLC.exe)")
        if chosen:
            self.path_var.set(os.path.normpath(chosen))

    def _open_folder(self):
        target = self.path_var.get().strip()
        if target and os.path.isdir(target):
            os.startfile(target)
        else:
            messagebox.showwarning("Cartella non valida", "Seleziona prima una cartella esistente.")

    def _apply_patch_ita_from_zip(self, target, zpath):
        was_modded = get_mod_state(target) == "modded"
        count = install_italian_patch_zip(target, zpath, self._say)
        # Ri-applica subito la nostra modpack sopra così sprite, CG, sfondi e intro SEGA restano intatti!
        if was_modded:
            install_modpack(target, self._get_options(), self._say)
        self._refresh_edition()
        messagebox.showinfo(
            "Patch Italiana Installata! ♥",
            f"Patch ITA installata automaticamente ({count} file) da:\n{os.path.basename(zpath)}\n\n"
            "Ora tutti i dialoghi di DDLC Standard sono al 100% in italiano + tutti i nostri meme!\n"
            "Clicca 'AVVIA MODDATA' per giocare~ ♥",
        )

    def _open_ita_patch(self):
        target = self.path_var.get().strip()
        ed, desc = detect_ddlc_edition(target)
        if ed is None:
            messagebox.showwarning("Cartella DDLC non valida", f"Seleziona prima la cartella di DDLC:\n{desc}")
            return

        # 1. Controlla subito se la Patch ITA è già nella cartella Download!
        existing_zip = find_patch_ita_zip_in_downloads(0.0)
        if existing_zip:
            if messagebox.askyesno(
                "Patch ITA trovata nei Download! ♥",
                f"Ho trovato automaticamente nei tuoi Download:\n{os.path.basename(existing_zip)}\n\n"
                "Vuoi installarla subito dentro DDLC in 1 click?",
            ):
                try:
                    self._apply_patch_ita_from_zip(target, existing_zip)
                except Exception as e:
                    self._say(f"Errore Patch ITA: {e}")
                    messagebox.showerror("Errore installazione Patch ITA", str(e))
                return

        ans = messagebox.askyesnocancel(
            "Patch Italiana Dialoghi (DDLC Standard) ♥",
            "Per tradurre TUTTI gli 8.000+ dialoghi base di DDLC Standard serve la Patch ITA gratuita (All-Ice Team).\n\n"
            "• SÌ = Apro la pagina ufficiale nel browser e APPENA clicchi Download\n"
            "       la rilevo nei Download e la installo IO automaticamente!\n"
            "• NO = Seleziona manualmente uno .ZIP della Patch ITA già sul PC.\n"
            "• ANNULLA = Chiudi.",
        )
        if ans is None:
            return
        if ans is False:
            zpath = filedialog.askopenfilename(
                title="Seleziona il file .zip della Patch Italiana (All-Ice Team)",
                filetypes=[("Archivi ZIP", "*.zip"), ("Tutti i file", "*.*")],
            )
            if not zpath:
                return
            try:
                self._apply_patch_ita_from_zip(target, zpath)
            except Exception as e:
                self._say(f"Errore Patch ITA: {e}")
                messagebox.showerror("Errore installazione Patch ITA", str(e))
            return

        # Apre pagina ufficiale + monitora automaticamente Download per 4 minuti!
        import time as _t
        start_ts = _t.time() - 5.0
        try:
            webbrowser.open(PATCH_ITA_URL)
        except Exception:
            pass
        self._say(
            "Pagina Patch ITA aperta! Clicca 'DOWNLOAD PATCH ITA' sul sito: appena finisce il download la installo IO in automatico~ ♥"
        )
        if self.watching_ita:
            return
        self.watching_ita = True

        def _watch():
            deadline = _t.time() + 240.0
            found = None
            while _t.time() < deadline and self.watching_ita:
                found = find_patch_ita_zip_in_downloads(start_ts)
                if found:
                    break
                _t.sleep(1.5)
            self.watching_ita = False
            if found:
                def _finish():
                    try:
                        self._say(f"Scaricata {os.path.basename(found)}! Installazione automatica in corso...")
                        self._apply_patch_ita_from_zip(target, found)
                    except Exception as exc:
                        self._say(f"Errore Patch ITA: {exc}")
                        messagebox.showerror("Errore installazione Patch ITA", str(exc))
                self.after(0, _finish)

        threading.Thread(target=_watch, daemon=True).start()

    def _check_updates_async(self, silent=True):
        if self.updating:
            return
        def _worker():
            try:
                info = fetch_latest_release_info(timeout=7)
                self.after(0, lambda: self._on_update_check_done(info, silent, None))
            except Exception as exc:
                self.after(0, lambda: self._on_update_check_done(None, silent, exc))
        threading.Thread(target=_worker, daemon=True).start()

    def _on_update_check_done(self, info, silent, err):
        if err is not None or info is None:
            if not silent:
                self._say("Impossibile contattare GitHub per gli aggiornamenti (controlla la connessione).")
                messagebox.showwarning("Controllo Aggiornamenti", f"Connessione a GitHub non riuscita:\n{err}")
            return

        self.latest_release = info
        remote_v = _parse_version_tuple(info.get("tag"))
        local_v = _parse_version_tuple(APP_VERSION)
        has_new = remote_v > local_v

        if has_new:
            self.update_btn.configure(
                text=f"★ v{info['version']}!",
                bg="#fef08a",
                fg="#854d0e",
                activebackground="#fde047",
            )
            self.update_btn_wrap.configure(bg="#eab308")
            self._say(f"Nuovo aggiornamento disponibile: {info['tag']}! Clicca '★ v{info['version']}!' per scaricarlo automaticamente~ ♥")
            if not silent:
                self._prompt_and_download_update(info)
        else:
            if not silent:
                reinstall = messagebox.askyesno(
                    "Modpack Aggiornata ♥",
                    f"Hai già l'ultima versione ({info['tag']} / locale v{APP_VERSION})!\n\n"
                    "Vuoi comunque riscaricare e aggiornare i file della modpack da GitHub?",
                )
                if reinstall:
                    self._start_download_update(info)
                else:
                    self._say(f"Sei già all'ultima versione (v{APP_VERSION})! Tutto pronto bro~ ♥")

    def _on_update_click(self):
        if self.updating:
            self._say("Sto già scaricando l'aggiornamento, aspetta un secondo~")
            return
        if self.latest_release and _parse_version_tuple(self.latest_release.get("tag")) > _parse_version_tuple(APP_VERSION):
            self._prompt_and_download_update(self.latest_release)
        else:
            self._say("Controllo se ci sono nuovi aggiornamenti su GitHub...")
            self._check_updates_async(silent=False)

    def _prompt_and_download_update(self, info):
        mb = (info.get("zip_size") or 0) / (1024 * 1024)
        size_txt = f" (~{mb:.1f} MB)" if mb > 0 else ""
        notes = (info.get("notes") or "").strip()
        if len(notes) > 360:
            notes = notes[:357] + "..."
        msg = (
            f"È disponibile una nuova versione: {info['tag']}{size_txt}\n"
            f"(Versione attuale: v{APP_VERSION})\n\n"
            f"{notes}\n\n"
            "Vuoi scaricare e installare l'aggiornamento automaticamente adesso?"
        )
        if messagebox.askyesno("Aggiornamento Disponibile ♥", msg):
            self._start_download_update(info)

    def _start_download_update(self, info):
        zip_url = info.get("zip_url")
        if not zip_url:
            webbrowser.open(info.get("html_url") or f"https://github.com/{GITHUB_REPO}/releases/latest")
            return
        self.updating = True
        self.update_btn.configure(text="Download...", state="disabled")
        self._say(f"Avvio download di {info['tag']} da GitHub...")

        def _worker():
            tmp_zip = os.path.join(tempfile.gettempdir(), "ddlc_clubdeimeme67_update.zip")
            try:
                req = urllib.request.Request(
                    zip_url,
                    headers={"User-Agent": f"DDLC-ClubDeiMeme67-Launcher/{APP_VERSION}"},
                )
                with urllib.request.urlopen(req, timeout=60) as resp, open(tmp_zip, "wb") as out_f:
                    total = int(resp.headers.get("Content-Length") or info.get("zip_size") or 0)
                    done = 0
                    last_pct = -1
                    while True:
                        chunk = resp.read(131072)
                        if not chunk:
                            break
                        out_f.write(chunk)
                        done += len(chunk)
                        if total > 0:
                            pct = int(done * 100 / total)
                            if pct != last_pct and (pct % 2 == 0 or pct == 100):
                                last_pct = pct
                                mb_d = done / (1024 * 1024)
                                mb_t = total / (1024 * 1024)
                                self.after(0, lambda p=pct, d=mb_d, t=mb_t: self._say(
                                    f"Download {info['tag']} in corso... {p}% ({d:.1f} / {t:.1f} MB)"
                                ))
                        else:
                            mb_d = done / (1024 * 1024)
                            self.after(0, lambda d=mb_d: self._say(f"Download {info['tag']} in corso... {d:.1f} MB"))

                self.after(0, lambda: self._say(f"Estrazione e installazione {info['tag']} in corso..."))
                n_files, exe_updated = apply_downloaded_update_zip(
                    tmp_zip,
                    progress_fn=lambda i, t: self.after(0, lambda ii=i, tt=t: self._say(
                        f"Estrazione file aggiornati... {ii}/{tt}"
                    )),
                )
                try:
                    os.remove(tmp_zip)
                except Exception:
                    pass
                self.after(0, lambda: self._on_update_finished(info, n_files, exe_updated, None))
            except Exception as exc:
                self.after(0, lambda e=exc: self._on_update_finished(info, 0, False, e))

        threading.Thread(target=_worker, daemon=True).start()

    def _on_update_finished(self, info, n_files, exe_updated, err):
        self.updating = False
        self.update_btn.configure(state="normal")
        if err is not None:
            self.update_btn.configure(text="↻ Aggiorna")
            self._say(f"Errore durante l'aggiornamento: {err}")
            messagebox.showerror("Errore Aggiornamento", f"Impossibile completare l'aggiornamento:\n{err}")
            return

        # Se la mod è già installata nella cartella DDLC selezionata, la ri-sincronizza subito!
        target = self.path_var.get().strip()
        synced_game = False
        if target and get_mod_state(target) == "modded":
            try:
                install_modpack(target, self._get_options(), self._say)
                synced_game = True
            except Exception:
                pass

        self.update_btn.configure(text="✓ Aggiornato", bg="#dcfce7", fg="#166534")
        extra = "\nAnche i file dentro DDLC sono stati aggiornati automaticamente!" if synced_game else ""
        self._say(f"Aggiornamento {info['tag']} completato ({n_files} file)! +1000 AURA ♥")
        if exe_updated and getattr(sys, "frozen", False):
            if messagebox.askyesno(
                "Aggiornamento Completato! ♥",
                f"Modpack e Launcher aggiornati a {info['tag']} ({n_files} file)!{extra}\n\n"
                "Vuoi riavviare subito il nuovo Launcher aggiornato?",
            ):
                try:
                    subprocess.Popen([sys.executable], cwd=BASE_DIR)
                    self.destroy()
                    return
                except Exception:
                    pass
        else:
            messagebox.showinfo(
                "Aggiornamento Completato! ♥",
                f"Modpack aggiornata a {info['tag']} ({n_files} file)!{extra}",
            )

    def _test_boom(self):
        wav = os.path.join(MOD_FILES_DIR, "meme_sprites", "sfx", "sfx_vine_boom.wav")
        if winsound and os.path.exists(wav):
            winsound.PlaySound(wav, winsound.SND_FILENAME | winsound.SND_ASYNC)
            self._say("VINE BOOM! +67 AURA istantanei~ ♥")
        else:
            self._say("Non trovo sfx_vine_boom.wav in mod_files/meme_sprites/sfx/!")

    def _get_options(self):
        return {
            "sprites": self.opt_sprites.get(),
            "dialogues": self.opt_dialogues.get(),
            "backgrounds": self.opt_backgrounds.get(),
            "audio": self.opt_audio.get(),
        }

    def _refresh_edition(self):
        target = self.path_var.get().strip()
        ed, desc = detect_ddlc_edition(target)
        if ed == "plus":
            self.edition_var.set(f"♥ {desc}")
            self.edition_lbl.configure(fg=DDLC_PINK_DARK)
        elif ed == "classic":
            ita_badge = "Patch ITA: ✓" if has_italian_patch_installed(target) else "Patch ITA: non installata"
            self.edition_var.set(f"♡ DDLC Normale • {ita_badge}")
            self.edition_lbl.configure(fg="#047857" if has_italian_patch_installed(target) else "#a64b00")
        else:
            self.edition_var.set(f"! {desc}")
            self.edition_lbl.configure(fg="#c92a2a")
            self.state_var.set("★ Stato: seleziona cartella")
            return

        st = get_mod_state(target)
        if st == "modded":
            self.state_var.set("★ Stato: MODDATA (attiva)")
            self.state_lbl.configure(fg="#9c185b")
        elif st == "vanilla_paused":
            self.state_var.set("★ Stato: VANILLA (mod in pausa)")
            self.state_lbl.configure(fg="#0f766e")
        else:
            self.state_var.set("★ Stato: VANILLA (non installata)")
            self.state_lbl.configure(fg=DDLC_TEXT_MUTED)

    def _on_install(self):
        target = self.path_var.get().strip()
        try:
            count = install_modpack(target, self._get_options(), self._say)
            self._refresh_edition()
            messagebox.showinfo("Installazione completata ♥", f"Modpack installata ({count} file)!\nOra puoi avviare sia Moddata sia Vanilla.")
        except Exception as e:
            self._say(f"Errore: {e}")
            messagebox.showerror("Errore installazione", str(e))

    def _on_uninstall(self):
        target = self.path_var.get().strip()
        if not target or not os.path.isdir(os.path.join(target, "game")):
            messagebox.showwarning("Cartella non valida", "Seleziona prima una cartella valida di DDLC.")
            return
        if not messagebox.askyesno("Conferma disinstallazione", "Vuoi rimuovere definitivamente la modpack e ripristinare DDLC originale?"):
            return
        try:
            uninstall_modpack(target, self._say)
            self._refresh_edition()
            messagebox.showinfo("Disinstallazione completata", "Modpack rimossa completamente.")
        except Exception as e:
            self._say(f"Errore: {e}")
            messagebox.showerror("Errore", str(e))

    def _on_launch_mode(self, mode):
        target = self.path_var.get().strip()
        exe = os.path.join(target, "DDLC.exe")
        if not os.path.exists(exe):
            messagebox.showerror("DDLC.exe non trovato", f"Non ho trovato DDLC.exe in:\n{target}")
            return
        try:
            set_launch_mode(target, mode, self._say, self._get_options())
            self._refresh_edition()
            label = "MODDATA (Club dei Meme 67!)" if mode == "modded" else "VANILLA (Originale)"
            self._say(f"Avvio Doki Doki in modalità {label}! Buon divertimento~ ♥")
            subprocess.Popen([exe], cwd=target)
        except Exception as e:
            self._say(f"Errore avvio: {e}")
            messagebox.showerror("Errore avvio", str(e))


if __name__ == "__main__":
    app = ModpackLauncherApp()
    app.mainloop()
