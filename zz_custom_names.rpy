# -*- coding: utf-8 -*-
# DDLC Club dei Meme 67! — Universal Modpack Script (DDLC Plus! Ren'Py 8 + DDLC Normale Ren'Py 6.99)

init 999 python:
    import os
    import re
    import json
    import zlib
    from renpy.display import image as _renpy_image

    def _meme_file_exists(rel_path):
        return os.path.exists(os.path.join(config.gamedir, rel_path.replace("/", os.sep)))

    # Carica configurazione modulare dal launcher (se presente)
    _meme_cfg = {
        "enable_sprites": True,
        "enable_dialogues": True,
        "enable_hud": True,
        "enable_audio": True,
        "enable_menu_bg": True,
    }
    _cfg_path = os.path.join(config.gamedir, "meme_mod_config.json")
    if os.path.exists(_cfg_path):
        try:
            with open(_cfg_path, "r") as _f:
                _loaded = json.load(_f)
                if isinstance(_loaded, dict):
                    _meme_cfg.update(_loaded)
        except Exception:
            pass

    # 1. Riscritture dialoghi pulite + lore coerente del Club dei Meme (leggibili, zero "word-salad")
    _meme_full_line_rules = (
        (
            re.compile(r"Vedo in lontananza una ragazza (?:irritante|fastidiosa|seccante) che corre verso di me.*", re.IGNORECASE),
            "Vedo in lontananza qualcuno che corre verso di me sbracciandosi come se avesse appena perso una ranked.",
        ),
        (
            re.compile(r"Mi sono (?:di nuovo svegliata tardi|svegliata tardi di nuovo|riaddormentata di nuovo)!", re.IGNORECASE),
            "Mi sono svegliato tardi di nuovo... -500 aura già prima delle otto.",
        ),
        (
            re.compile(r"Stavolta ti ho (?:raggiunto|preso|beccato),?\s*però!", re.IGNORECASE),
            "Stavolta ti ho raggiunto però, motore 1.9 TDI in piena forma.",
        ),
        (
            re.compile(r"Già, ma solo perché ho deciso di fermarmi ad aspettare\.", re.IGNORECASE),
            "Già, ma solo perché mi ero fermato ad aspettarti sulle strisce.",
        ),
        (
            re.compile(r"Che cattivo sei,\s*([^\!\?]+)\!", re.IGNORECASE),
            r"Che cattiveria \1, così mi azzeri l'aura!",
        ),
        (
            re.compile(r"Te l'ho già detto, non (?:m'interessa|mi interessa) (?:molto )?entrare in (?:un|nessun) Club\.", re.IGNORECASE),
            "Te l'ho già detto, entrare in un Club non fa proprio per me.",
        ),
        (
            re.compile(r"Prontooo\?\s*C'è nessunooo\?", re.IGNORECASE),
            "Prontooo? C'è qualcuno o siete tutti AFK?",
        ),
        (
            re.compile(r"La giornata a scuola è uguale a tutte le altre, e finisce in men che non si dica\.", re.IGNORECASE),
            "La giornata a scuola scorre con 999ms di ping, finché finalmente suona la campanella.",
        ),
        (
            re.compile(r"Ti fidi di me, giusto\?", re.IGNORECASE),
            "Trusta il processo, ti fidi di me, giusto?",
        ),
        (
            re.compile(r"Però non ti prometto niente\.", re.IGNORECASE),
            "Però non ti prometto niente, dipende dal ping.",
        ),
        (
            re.compile(r"Benvenut[oa] nel Club (?:di|della) Letteratura!", re.IGNORECASE),
            "Benvenuto nel Club dei Meme 67!",
        ),
        # Riscritture battute iconiche inglesi (DDLC Standard senza patch ITA)
        (
            re.compile(r"I see an annoying girl running toward me from the distance.*", re.IGNORECASE),
            "Vedo in lontananza qualcuno che corre verso di me sbracciandosi come se avesse appena perso una ranked.",
        ),
        (
            re.compile(r"Heeeee+y+!+", re.IGNORECASE),
            "Ehi! Aspettami!",
        ),
        (
            re.compile(r"I overslept again!", re.IGNORECASE),
            "Mi sono svegliato tardi di nuovo... -500 aura già prima delle otto.",
        ),
        (
            re.compile(r"But I caught you this time!", re.IGNORECASE),
            "Stavolta ti ho raggiunto però, motore 1.9 TDI in piena forma.",
        ),
        (
            re.compile(r"Maybe, but only because I decided to stop and wait for you\.", re.IGNORECASE),
            "Già, ma solo perché mi ero fermato ad aspettarti sulle strisce.",
        ),
        (
            re.compile(r"I told you already, I'm really not interested in joining any clubs\.", re.IGNORECASE),
            "Te l'ho già detto, entrare in un Club non fa proprio per me.",
        ),
        (
            re.compile(r"The school day is as ordinary as ever, and it's over before I know it\.", re.IGNORECASE),
            "La giornata a scuola scorre con 999ms di ping, finché finalmente suona la campanella.",
        ),
        (
            re.compile(r"Welcome to the Literature Club!", re.IGNORECASE),
            "Benvenuto nel Club dei Meme 67!",
        ),
        (
            re.compile(r"This game is not suitable for children.*", re.IGNORECASE),
            "ATTENZIONE: questo modpack contiene 67, tarantella napoletana e panzerotti.",
        ),
    )

    # Sostituzioni mirate e grammaticalmente pulite (solo nomi e oggetti/concetti chiave del Club)
    _meme_text_rules = (
        # Nomi dei 4 personaggi (preserva sempre i file .chr)
        (re.compile(r"(?<![A-Za-z0-9_])Sayori(?!\.chr\b)(?![A-Za-z0-9_])", re.IGNORECASE), "Il pittore austriaco"),
        (re.compile(r"(?<![A-Za-z0-9_])Monika(?!\.chr\b)(?![A-Za-z0-9_])", re.IGNORECASE), "Stalin"),
        (re.compile(r"(?<![A-Za-z0-9_])Natsuki(?!\.chr\b)(?![A-Za-z0-9_])", re.IGNORECASE), "Mauzetung"),
        (re.compile(r"(?<![A-Za-z0-9_])Yuri(?!\.chr\b)(?![A-Za-z0-9_])", re.IGNORECASE), "BB Netanyahu"),

        # Lore coerente del Club (italiano, con accordo articoli singolare/plurale)
        (re.compile(r"\bClub\s+(?:di|della)\s+Letteratura\b", re.IGNORECASE), "Club dei Meme"),
        (re.compile(r"\bClub\s+(?:di|degli)\s+Anime\b", re.IGNORECASE), "Club dei Maranza"),
        (re.compile(r"\bletteratura\b", re.IGNORECASE), "cultura meme"),
        (re.compile(r"\bpoesia\b", re.IGNORECASE), "perla meme"),
        (re.compile(r"\bpoesie\b", re.IGNORECASE), "perle meme"),
        (re.compile(r"\b(un|il|quel|questo|lo|suo|mio|tuo|ogni|ultimo|primo|altro|nuovo|bel|piccolo|solo|del|al|nel|col)\s+cupcake\b", re.IGNORECASE), r"\1 panzerotto"),
        (re.compile(r"\b(a|one|this|that|my|your|the)\s+cupcake\b", re.IGNORECASE), r"\1 panzerotto"),
        (re.compile(r"\bcupcake(?:s)?\b", re.IGNORECASE), "panzerotti"),
        (re.compile(r"\bglassa\b", re.IGNORECASE), "crema magica di BB"),
        (re.compile(r"\b(un|il|quel|questo|lo|suo|mio|tuo|ogni|ultimo|primo|altro|nuovo|bel|piccolo|solo|del|al|nel|col)\s+manga\b", re.IGNORECASE), r"\1 fumetto di Topolino"),
        (re.compile(r"\bmanga\b", re.IGNORECASE), "fumetti di Topolino"),
        (re.compile(r"\bfestival\b", re.IGNORECASE), "Lucca Comics"),
        (re.compile(r"\bVicepresidente\b", re.IGNORECASE), "Admin"),
        (re.compile(r"\bPresidente\b", re.IGNORECASE), "Capo Supremo"),
        (re.compile(r"\bdi\s+tè\b", re.IGNORECASE), "di Red Bull scaduta"),
        (re.compile(r"\bIl\s+tè\b"), "La Red Bull scaduta"),
        (re.compile(r"\bil\s+tè\b"), "la Red Bull scaduta"),
        (re.compile(r"\bDel\s+tè\b"), "Della Red Bull scaduta"),
        (re.compile(r"\bdel\s+tè\b"), "della Red Bull scaduta"),
        (re.compile(r"\bUn\s+tè\b"), "Una Red Bull scaduta"),
        (re.compile(r"\bun\s+tè\b"), "una Red Bull scaduta"),
        (re.compile(r"\bAl\s+tè\b"), "Alla Red Bull scaduta"),
        (re.compile(r"\bal\s+tè\b"), "alla Red Bull scaduta"),
        (re.compile(r"\bNel\s+tè\b"), "Nella Red Bull scaduta"),
        (re.compile(r"\bnel\s+tè\b"), "nella Red Bull scaduta"),
        (re.compile(r"\bcoltello\b", re.IGNORECASE), "cucchiaio di plastica"),
        (re.compile(r"\bcoltelli\b", re.IGNORECASE), "cucchiai di plastica"),
        (re.compile(r"\bpenna\b", re.IGNORECASE), "bacchetta kebab"),
        (re.compile(r"\bpenne\b", re.IGNORECASE), "bacchette kebab"),
        (re.compile(r"\blibro\b", re.IGNORECASE), "manuale segreto del Kebab"),
        (re.compile(r"\blibri\b", re.IGNORECASE), "manuali segreti del Kebab"),
        (re.compile(r"\bcompiti\b", re.IGNORECASE), "tasse arretrate"),
        (re.compile(r"\bsoldi\b", re.IGNORECASE), "V-Bucks"),

        # Equivalenti essenziali per DDLC Standard in inglese (senza rompere le frasi)
        (re.compile(r"\bLiterature\s+Club\b", re.IGNORECASE), "Club dei Meme"),
        (re.compile(r"\bAnime\s+Club\b", re.IGNORECASE), "Club dei Maranza"),
        (re.compile(r"\bVice\s+President\b", re.IGNORECASE), "Admin"),
        (re.compile(r"\bPresident\b", re.IGNORECASE), "Capo Supremo"),
        (re.compile(r"\bliterature\b", re.IGNORECASE), "cultura meme"),
        (re.compile(r"\bpoetry\b", re.IGNORECASE), "cultura meme"),
        (re.compile(r"\bpoems\b", re.IGNORECASE), "perle meme"),
        (re.compile(r"\bpoem\b", re.IGNORECASE), "perla meme"),
        (re.compile(r"\bicing\b", re.IGNORECASE), "crema magica di BB"),
        (re.compile(r"\btea\b", re.IGNORECASE), "Red Bull scaduta"),
        (re.compile(r"\bknives\b", re.IGNORECASE), "cucchiai di plastica"),
        (re.compile(r"\bknife\b", re.IGNORECASE), "cucchiaio di plastica"),
        (re.compile(r"\bpens\b", re.IGNORECASE), "bacchette kebab"),
        (re.compile(r"\bpen\b", re.IGNORECASE), "bacchetta kebab"),
        (re.compile(r"\bhomework\b", re.IGNORECASE), "tasse arretrate"),
        (re.compile(r"\bmoney\b", re.IGNORECASE), "V-Bucks"),
        (re.compile(r"\bbooks\b", re.IGNORECASE), "manuali segreti del Kebab"),
        (re.compile(r"\bbook\b", re.IGNORECASE), "manuale segreto del Kebab"),
    )

    # Traduzione automatica UI e Menu in italiano per DDLC Standard (Ren'Py 6.99)
    _MEME_STD_UI_IT = {
        "New Game": "Nuova Partita",
        "Load Game": "Carica Partita",
        "Save Game": "Salva Partita",
        "Settings": "Impostazioni",
        "Help": "Aiuto",
        "Quit": "Esci",
        "History": "Cronologia",
        "Main Menu": "Menu Principale",
        "Return": "Indietro",
        "About": "Info",
        "Skip": "Salta",
        "Auto": "Auto",
        "Save": "Salva",
        "Load": "Carica",
        "Q.Save": "Salva V.",
        "Q.Load": "Carica V.",
        "Prefs": "Opzioni",
        "Display": "Schermo",
        "Window": "Finestra",
        "Fullscreen": "Schermo Intero",
        "Rollback Side": "Lato Riavvolgimento",
        "Disable": "Disattiva",
        "Left": "Sinistra",
        "Right": "Destra",
        "Unseen Text": "Testo Non Letto",
        "After Choices": "Dopo le Scelte",
        "Transitions": "Transizioni",
        "Text Speed": "Velocità Testo",
        "Auto-Forward Time": "Velocità Auto",
        "Music Volume": "Volume Musica",
        "Sound Volume": "Volume Effetti",
        "Voice Volume": "Volume Voce",
        "Mute All": "Muta Tutto",
        "Test": "Prova",
        "Yes": "Sì",
        "No": "No",
        "OK": "OK",
        "Cancel": "Annulla",
        "Are you sure?": "Sei sicuro bro?",
        "Are you sure you want to quit?": "Vuoi davvero uscire dal Club dei Meme 67?",
        "Are you sure you want to return to the main menu?\nThis will lose unsaved progress.": "Tornare al menu principale?\nI progressi non salvati andranno persi.",
        "Are you sure you want to overwrite your save?": "Vuoi sovrascrivere questo salvataggio?",
        "Loading will lose unsaved progress.\nAre you sure you want to do this?": "Caricare farà perdere i progressi non salvati.\nVuoi continuare?",
        "Are you sure you want to delete this save?": "Vuoi eliminare questo salvataggio?",
        "empty slot": "slot vuoto",
        "Automatic saves": "Salvataggi automatici",
        "Quick saves": "Salvataggi rapidi",
        "Skipping": "Avanzamento rapido",
        "Please enter your name.": "Inserisci il tuo nome (es. DUX):",
        "Please enter your name": "Inserisci il tuo nome (es. DUX)",
        "The dialogue history is empty.": "La cronologia dei dialoghi è vuota.",
        "I agree.": "Accetto (+67 Aura)",
        "By playing Doki Doki Literature Club, you agree that you are at least 13 years of age, and you consent to your exposure of highly disturbing content.": "Giocando al Club dei Meme 67 confermi di avere almeno 13 anni e di essere pronto a zero aura, tarantella napoletana e contenuti disturbanti.",
        "Keyboard": "Tastiera",
        "Mouse": "Mouse",
        "Gamepad": "Controller",
        "Enter": "Invio",
        "Space": "Spazio",
        "Escape": "Esc",
        "Ctrl": "Ctrl",
        "Tab": "Tab",
        "Page Up": "Pag Su",
        "Page Down": "Pag Giù",
        "Left Click": "Click Sinistro",
        "Middle Click": "Click Centrale",
        "Right Click": "Click Destro",
        "Mouse Wheel Up": "Rotella Su",
        "Mouse Wheel Down": "Rotella Giù",
        "Advances dialogue and activates the interface.": "Avanza i dialoghi e conferma le scelte.",
        "Advances dialogue without selecting choices.": "Avanza i dialoghi senza selezionare scelte.",
        "Accesses the game menu.": "Apre il menu di gioco.",
        "Skips dialogue while held down.": "Salta i dialoghi mentre è premuto.",
        "Toggles dialogue skipping.": "Attiva/disattiva il salto dialoghi.",
        "Rolls back to earlier dialogue.": "Torna ai dialoghi precedenti.",
        "Rolls forward to later dialogue.": "Avanza ai dialoghi successivi.",
        "Hides the user interface.": "Nasconde l'interfaccia di gioco.",
        "Takes a screenshot.": "Scatta uno screenshot.",
    }
    _is_ddlc_standard = not hasattr(store, "plus_persistent")
    if _is_ddlc_standard:
        # Se l'utente ha installato una patch italiana (game/tl/italian), la attiva automaticamente!
        try:
            _has_tl_it = os.path.isdir(os.path.join(config.gamedir, "tl", "italian"))
            if not _has_tl_it and hasattr(renpy, "known_languages"):
                _has_tl_it = "italian" in renpy.known_languages()
            if _has_tl_it and getattr(_preferences, "language", None) is None:
                config.language = "italian"
        except Exception:
            pass
        try:
            _std_tr = renpy.game.script.translator.strings[None].translations
            for _ek, _iv in _MEME_STD_UI_IT.items():
                if _ek not in _std_tr:
                    _std_tr[_ek] = _iv
        except Exception:
            pass

    # Chiose ironiche rare (~1 battuta su 10) invece di spammare su ogni frase
    _meme_tags = (
        " Nel dubbio, 67.",
        " Zero aura comunque.",
        " No cap.",
        " Trusta il processo.",
        " Skill issue.",
        " 67 su 10.",
        " Il Consiglio dei Piccioni approva.",
        " Mio cugino con la Panda 4x4 avrebbe fatto di meglio.",
        " Comunque il Wi-Fi non prende.",
        " Assolutamente cursed.",
    )

    _meme_sfx_last_text = [""]
    _orig_replace_text = config.replace_text

    _MEME_QUOTE_PAIRS = (
        (u'"', u'"'),
        (u"\u00ab", u"\u00bb"),
        (u"\u201c", u"\u201d"),
    )

    def _meme_replace_text(s):
        if _orig_replace_text is not None:
            s = _orig_replace_text(s)
        if not s:
            return s
        if _is_ddlc_standard and s in _MEME_STD_UI_IT:
            return _MEME_STD_UI_IT[s]
        orig_s = s
        for pattern, replacement in _meme_full_line_rules:
            s = pattern.sub(replacement, s)
        for pattern, replacement in _meme_text_rules:
            s = pattern.sub(replacement, s)
        st = s.strip()
        _close_q = None
        try:
            for _oq, _cq in _MEME_QUOTE_PAIRS:
                if st.startswith(_oq) and st.endswith(_cq):
                    _close_q = _cq
                    break
        except Exception:
            _close_q = u'"' if (st.startswith('"') and st.endswith('"')) else None
        if (
            _close_q is not None
            and len(st) >= 28
            and "aura" not in st.lower()
            and "no cap" not in st.lower()
            and "cursed" not in st.lower()
            and "67" not in st
        ):
            try:
                raw_b = orig_s.encode("utf-8", "ignore")
            except Exception:
                raw_b = b"67"
            h = zlib.crc32(raw_b) & 0xFFFFFFFF
            if (h % 10) == 0:
                tag = _meme_tags[(h // 10) % len(_meme_tags)]
                s = st[:-1] + tag + _close_q
        if _close_q is not None and len(st) >= 8:
            _meme_sfx_last_text[0] = s
        return s

    if _meme_cfg.get("enable_dialogues", True):
        config.replace_text = _meme_replace_text
        config.name = "Doki Doki Club dei Meme 67!"
        config.window_title = "Doki Doki Club dei Meme 67! - Edizione Zero Aura"

    # 2. Override universale sprite (compatibile con DDLC Plus 1080p e DDLC Normale 720p)
    if _meme_cfg.get("enable_sprites", True):
        _meme_sprite_files = {
            "sayori": "meme_sprites/sayori.png",
            "monika": "meme_sprites/monika.png",
            "natsuki": "meme_sprites/natsuki.png",
            "yuri": "meme_sprites/yuri.png",
        }

        _default_rr = (960.0 / 1440.0) if getattr(config, "screen_height", 720) <= 720 else (2.0 / 3.0)
        _rr = getattr(store, "res_ratio", _default_rr)
        _has_matrix = ("SaturationMatrix" in globals() and "BrightnessMatrix" in globals() and "TintMatrix" in globals())

        _EMO_HAPPY = set("abdrxyz")
        _EMO_ANGRY = set("efgw")
        _EMO_SAD = set("hijkltuv")
        _EMO_SHOCK = set("cm")
        _EMO_SWEAT = set("nopqs")

        _fx_map = {
            "happy": "meme_sprites/fx/fx_sparkle.png",
            "angry": "meme_sprites/fx/fx_anger.png",
            "shock": "meme_sprites/fx/fx_shock.png",
            "sweat": "meme_sprites/fx/fx_sweat.png",
        }

        def _parse_pose_and_expr(key):
            pose_num = "1"
            expr_letter = "a"
            joined = " ".join(key[1:]).lower()
            m = re.search(r"([1-5])([a-z])", joined)
            if m:
                pose_num, expr_letter = m.group(1), m.group(2)
            else:
                if any(w in joined for w in ("hap", "laug", "smi", "cheer")):
                    expr_letter = "r"
                elif any(w in joined for w in ("ang", "ann", "furi", "mad")):
                    expr_letter = "e"
                elif any(w in joined for w in ("sad", "cry", "wor", "dep", "dist")):
                    expr_letter = "u"
                elif any(w in joined for w in ("surp", "shoc", "pani")):
                    expr_letter = "m"
                elif any(w in joined for w in ("blus", "shy", "nerv", "flus")):
                    expr_letter = "n"
                if "lean" in joined or "close" in joined:
                    pose_num = "5"
                elif "cross" in joined or "tap" in joined:
                    pose_num = "4"
                elif "turn" in joined:
                    pose_num = "2"
            return pose_num, expr_letter

        def _build_pose_displayable(tag, pose_num, expr_letter):
            base_path = _meme_sprite_files[tag]
            emo = "neutral"
            if expr_letter in _EMO_HAPPY:
                emo = "happy"
            elif expr_letter in _EMO_ANGRY:
                emo = "angry"
            elif expr_letter in _EMO_SAD:
                emo = "sad"
            elif expr_letter in _EMO_SHOCK:
                emo = "shock"
            elif expr_letter in _EMO_SWEAT:
                emo = "sweat"

            emo_file_map = {
                "happy": "happy",
                "angry": "angry",
                "sad": "sad",
                "shock": "shock",
                "sweat": "blush",
            }
            if emo in emo_file_map:
                expr_path = "meme_sprites/%s_poses/%s_%s.png" % (tag, tag, emo_file_map[emo])
                if _meme_file_exists(expr_path):
                    base_path = expr_path

            use_fx = emo in _fx_map and _meme_file_exists(_fx_map[emo])
            if use_fx:
                layer = im.Composite((1440, 1440), (0, 0), base_path, (0, 0), _fx_map[emo])
            else:
                layer = base_path

            zoom_mul = 1.0
            yoff = 0
            rot = 0.0
            if pose_num == "2":
                rot = -1.8
            elif pose_num == "3":
                rot = 1.8
                zoom_mul = 1.03
            elif pose_num == "4":
                yoff = -18
                zoom_mul = 1.04
            elif pose_num == "5":
                zoom_mul = 1.12
                yoff = 22

            if emo == "sad":
                yoff += 18
            elif emo == "shock":
                zoom_mul *= 1.05
                yoff -= 12

            kwargs = {
                "zoom": _rr * zoom_mul,
                "yoffset": int(yoff * _rr),
                "rotate": rot,
                "rotate_pad": False,
            }
            if _has_matrix:
                if emo == "sad":
                    kwargs["matrixcolor"] = SaturationMatrix(0.72) * BrightnessMatrix(-0.07)
                elif emo == "angry":
                    kwargs["matrixcolor"] = TintMatrix("#ffdede")
                elif emo == "sweat":
                    kwargs["matrixcolor"] = TintMatrix("#ffeaf2")

            return Transform(layer, **kwargs)

        _available_tags = set(t for t, p in _meme_sprite_files.items() if _meme_file_exists(p))
        if _available_tags:
            _pose_cache = {}
            for _key in list(_renpy_image.images.keys()):
                if _key and _key[0] in _available_tags:
                    _tag = _key[0]
                    _pnum, _elet = _parse_pose_and_expr(_key)
                    _ckey = (_tag, _pnum, _elet)
                    if _ckey not in _pose_cache:
                        _pose_cache[_ckey] = _build_pose_displayable(_tag, _pnum, _elet)
                    _renpy_image.images[_key] = _pose_cache[_ckey]

        # 2B. Override completo di tutte le scene CG (Mauzetung, Il pittore austriaco, BB Netanyahu, Stalin)
        _cg_w = getattr(config, "screen_width", 1280)
        _cg_h = getattr(config, "screen_height", 720)
        _meme_cg_exact = {
            "n_cg1_bg": "meme_sprites/cg/cg_n1_base.jpg",
            "n_cg1_base": "meme_sprites/cg/cg_n1_base.jpg",
            "n_cg1_exp1": "meme_sprites/cg/cg_n1_happy.jpg",
            "n_cg1_exp2": "meme_sprites/cg/cg_n1_angry.jpg",
            "n_cg1_exp3": "meme_sprites/cg/cg_n1_blush.jpg",
            "n_cg1_exp4": "meme_sprites/cg/cg_n1_shock.jpg",
            "n_cg1_exp5": "meme_sprites/cg/cg_n1_sad.jpg",
            "n_cg1b": "meme_sprites/cg/cg_n1_shock.jpg",
            "n_cg2_bg": "meme_sprites/cg/cg_n2_base.jpg",
            "n_cg2_base": "meme_sprites/cg/cg_n2_base.jpg",
            "n_cg2_exp1": "meme_sprites/cg/cg_n2_happy.jpg",
            "n_cg2_exp2": "meme_sprites/cg/cg_n2_blush.jpg",
            "n_cg3_base": "meme_sprites/cg/cg_n3_base.jpg",
            "n_cg3_cake": None,
            "n_cg3_exp1": "meme_sprites/cg/cg_n3_happy.jpg",
            "n_cg3_exp2": "meme_sprites/cg/cg_n3_blush.jpg",
            "s_cg1": "meme_sprites/cg/cg_s1_base.jpg",
            "s_cg2_base1": "meme_sprites/cg/cg_s2_base.jpg",
            "s_cg2_base2": "meme_sprites/cg/cg_s2_base.jpg",
            "s_cg2_exp1": "meme_sprites/cg/cg_s2_happy.jpg",
            "s_cg2_exp2": "meme_sprites/cg/cg_s2_shock.jpg",
            "s_cg2_exp3": "meme_sprites/cg/cg_s2_sad.jpg",
            "s_cg3": "meme_sprites/cg/cg_s3_base.jpg",
            "y_cg1_base": "meme_sprites/cg/cg_y1_base.jpg",
            "y_cg1_exp1": "meme_sprites/cg/cg_y1_happy.jpg",
            "y_cg1_exp2": "meme_sprites/cg/cg_y1_blush.jpg",
            "y_cg1_exp3": "meme_sprites/cg/cg_y1_shock.jpg",
            "y_cg2": "meme_sprites/cg/cg_y2_base.jpg",
            "y_cg2_bg": "meme_sprites/cg/cg_y2_base.jpg",
            "y_cg2_base": "meme_sprites/cg/cg_y2_base.jpg",
            "y_cg2_nochoc": "meme_sprites/cg/cg_y2_base.jpg",
            "y_cg2_details": None,
            "y_cg2_dust1": None,
            "y_cg2_dust2": None,
            "y_cg2_dust3": None,
            "y_cg2_dust4": None,
            "y_cg2_exp2": "meme_sprites/cg/cg_y2_happy.jpg",
            "y_cg2_exp3": "meme_sprites/cg/cg_y2_blush.jpg",
            "y_cg3_base": "meme_sprites/cg/cg_y3_base.jpg",
            "y_cg3_exp1": "meme_sprites/cg/cg_y3_blush.jpg",
            "monika_bg": "meme_sprites/cg/cg_m1_base.jpg",
            "monika_bg_highlight": "meme_sprites/cg/cg_m1_base.jpg",
            "monika_room": "meme_sprites/cg/cg_m1_base.jpg",
            "monika_room_highlight": "meme_sprites/cg/cg_m1_base.jpg",
            "monika_scare": "meme_sprites/cg/cg_m1_base.jpg",
            "mask": None,
            "mask_2": None,
            "mask_3": None,
            "maskb": None,
            "mask_child": None,
        }
        _cg_disp_cache = {}
        def _get_cg_disp(p):
            if p is None:
                return Null()
            if p not in _cg_disp_cache:
                _cg_disp_cache[p] = im.Scale(p, _cg_w, _cg_h)
            return _cg_disp_cache[p]

        for _cg_name, _cg_path in _meme_cg_exact.items():
            if _cg_path is None or _meme_file_exists(_cg_path):
                _renpy_image.images[(_cg_name,)] = _get_cg_disp(_cg_path)
        for _key in list(_renpy_image.images.keys()):
            if _key and len(_key) > 1:
                _joined_cg = "_".join(_key)
                if _joined_cg in _meme_cg_exact:
                    _cp = _meme_cg_exact[_joined_cg]
                    if _cp is None or _meme_file_exists(_cp):
                        _renpy_image.images[_key] = _get_cg_disp(_cp)

    # 3. Musica del menu e delle scene
    if _meme_cfg.get("enable_audio", True):
        if _meme_file_exists("meme_sprites/menu_music.mp3"):
            audio.t1 = "meme_sprites/menu_music.mp3"
            config.main_menu_music = audio.t1

        _meme_bgm_map = {
            "meme_sprites/bgm/bgm_street.mp3": ("t2", "t8"),
            "meme_sprites/bgm/bgm_club.mp3": ("t3", "t5", "t5b", "t5c"),
            "meme_sprites/bgm/bgm_poem.mp3": ("t4", "t4g"),
            "meme_sprites/bgm/bgm_serious.mp3": ("t6", "t7", "t9", "t10"),
        }
        for _bgm_path, _track_names in _meme_bgm_map.items():
            if _meme_file_exists(_bgm_path):
                for _tn in _track_names:
                    setattr(audio, _tn, _bgm_path)

    # 4. Sfondo menu principale (im.Scale compatibile con Ren'Py 6.99 e 8)
    if _meme_cfg.get("enable_menu_bg", True) and _meme_file_exists("meme_sprites/menu_bg.png"):
        _menu_w = getattr(config, "screen_width", 1280)
        _menu_h = getattr(config, "screen_height", 720)
        _renpy_image.images[("menu_bg",)] = im.Scale("meme_sprites/menu_bg.png", _menu_w, _menu_h)
        for _menu_tag in (
            ("menu_art_s",),
            ("menu_art_m",),
            ("menu_art_n",),
            ("menu_art_y",),
            ("menu_art_s_ghost",),
            ("menu_art_m_ghost",),
            ("menu_art_m_ghost_single",),
            ("menu_art_n_ghost",),
            ("menu_art_y_ghost",),
            ("menu_art_s_glitch",),
            ("menu_art_s_break",),
            ("menu_logo",),
        ):
            if _menu_tag in _renpy_image.images:
                _renpy_image.images[_menu_tag] = Null()

    # 4B. Video intro SEGA (Sonic 1) all'apertura del gioco al posto dei titoli iniziali
    if _meme_cfg.get("enable_menu_bg", True) and _meme_file_exists("meme_sprites/sega_intro.webm"):
        try:
            _sega_w = getattr(config, "screen_width", 1280)
            _sega_h = getattr(config, "screen_height", 720)
            _renpy_image.images[("intro",)] = Movie(
                play="meme_sprites/sega_intro.webm",
                channel="movie",
                size=(_sega_w, _sega_h),
                start_image=Solid("#dfdfdf"),
            )
        except Exception:
            pass

    # 5. Effetti sonori automatici + HUD Aura live + banner animati
    _meme_sfx_counter = [0]
    # Pool audio automatici brevi (gli audio lunghi FLEX, SEGA, VANN restano pronti sulla soundboard da spammare!)
    _meme_sfx_random_pool = (
        "meme_sprites/sfx/sfx_vine_boom.wav",
        "meme_sprites/sfx/sfx_fart_reverb.wav",
        "meme_sprites/sfx/sfx_bruh_sub.wav",
        "meme_sprites/sfx/sfx_airhorn.wav",
        "meme_sprites/sfx/sfx_boing.wav",
        "meme_sprites/sfx/sfx_metal_pipe.wav",
        "meme_sprites/sfx/sfx_aura_ding.wav",
    )
    _meme_notifications = (
        "+67 AURA — Bro sta cucinando",
        "-1000 AURA — Skill issue rilevato",
        "ALLERTA 67 — Il router sta prendendo fuoco",
        "CONSIGLIO DEI PICCIONI — Approvato 67/67",
        "PING 9999ms — Connessione dal bunker",
        "+500 AURA — Crema magica di BB potenziata",
        "ZERO AURA — NPC moment clamoroso",
        "MOD 1.9 TDI — Turbo attivato",
        "AVVISO — Qualcuno ha acceso il flessibile in classe!",
        "AVVISO — Qualcuno ha acceso la motosega in classe!",
        "AVVISO — Jingle Bell! Vannacci ha preso la parola in classe!",
        "AVVISO — Troppi panzerotti nel sistema",
    )
    _meme_ping_pool = ("67ms", "420ms", "999ms", "1337ms", "9999ms")

    def _meme_update_hud(delta_aura, banner_msg=None, banner_col="#ffd84d"):
        if not _meme_cfg.get("enable_hud", True):
            return
        try:
            store.meme_aura = getattr(store, "meme_aura", 67) + delta_aura
            c = _meme_sfx_counter[0]
            store.meme_ping = _meme_ping_pool[c % len(_meme_ping_pool)]
            if banner_msg:
                renpy.show_screen("meme_flash_banner", msg=banner_msg, col=banner_col)
            renpy.restart_interaction()
        except Exception:
            pass

    def _meme_trigger_flex():
        try:
            if _meme_cfg.get("enable_audio", True) and _meme_file_exists("meme_sprites/sfx/sfx_angle_grinder.mp3"):
                renpy.sound.play("meme_sprites/sfx/sfx_angle_grinder.mp3", channel="sound")
            if _meme_cfg.get("enable_hud", True) and _meme_file_exists("meme_sprites/fx/fx_sparks.png"):
                renpy.show_screen("meme_sparks_fx")
            _meme_update_hud(67, "FLESSIBILE IN CLASSE! (+67 AURA)", "#ffae2b")
        except Exception:
            pass

    def _meme_trigger_sega():
        try:
            if _meme_cfg.get("enable_audio", True) and _meme_file_exists("meme_sprites/sfx/sfx_sega.mp3"):
                renpy.sound.play("meme_sprites/sfx/sfx_sega.mp3", channel="sound")
            _meme_update_hud(67, "SEGA ACCESA IN CLASSE! (+67 AURA)", "#ff6b35")
        except Exception:
            pass

    def _meme_trigger_vannacci():
        try:
            if _meme_cfg.get("enable_audio", True) and _meme_file_exists("meme_sprites/sfx/sfx_vannacci.mp3"):
                renpy.sound.play("meme_sprites/sfx/sfx_vannacci.mp3", channel="sound")
            _meme_update_hud(67, "JINGLE BELL! VANNACCI IN CLASSE! (+67 AURA)", "#38bdf8")
        except Exception:
            pass

    def _meme_trigger_siren67():
        try:
            if _meme_cfg.get("enable_audio", True) and _meme_file_exists("meme_sprites/sfx/sfx_siren_67.wav"):
                renpy.sound.play("meme_sprites/sfx/sfx_siren_67.wav", channel="sound")
            if _meme_cfg.get("enable_hud", True):
                renpy.show_screen("meme_67_flash")
            _meme_update_hud(67, "ALLERTA 67 ATTIVATA! (+67 AURA)", "#ffd84d")
        except Exception:
            pass

    def _meme_toggle_chaos():
        try:
            store.meme_chaos_enabled = not getattr(store, "meme_chaos_enabled", True)
            st = "ATTIVO" if store.meme_chaos_enabled else "SPENTO"
            _meme_update_hud(0, "MODO CAOS: " + st, "#c084fc")
        except Exception:
            pass

    def _meme_panic_boom():
        try:
            if _meme_cfg.get("enable_audio", True) and _meme_file_exists("meme_sprites/sfx/sfx_vine_boom.wav"):
                renpy.sound.play("meme_sprites/sfx/sfx_vine_boom.wav", channel="sound")
            _meme_update_hud(67, "+67 AURA! (BOOM)", "#ffd84d")
        except Exception:
            pass

    def _meme_stop_sfx():
        try:
            renpy.sound.stop(channel="sound")
            _meme_update_hud(0, "EFFETTI AUDIO FERMATI", "#94a3b8")
        except Exception:
            pass

    def _meme_toggle_hud():
        try:
            store.meme_hud_open = not getattr(store, "meme_hud_open", True)
            renpy.restart_interaction()
        except Exception:
            pass

    def _meme_dialogue_sfx_callback(event, interact=True, **kwargs):
        if not interact or event != "show":
            return
        try:
            _meme_sfx_counter[0] += 1
            c = _meme_sfx_counter[0]
            txt = (_meme_sfx_last_text[0] or "").lower()
            chaos_on = getattr(store, "meme_chaos_enabled", True) and _meme_cfg.get("enable_hud", True)
            sfx = None
            delta = 0
            banner = None
            bcol = "#ffd84d"

            if chaos_on and c % 25 == 0:
                _meme_trigger_siren67()
                return
            if chaos_on and c % 33 == 0:
                if _meme_cfg.get("enable_audio", True) and _meme_file_exists("meme_sprites/sfx/sfx_dialup_lag.wav"):
                    renpy.sound.play("meme_sprites/sfx/sfx_dialup_lag.wav", channel="sound")
                renpy.show_screen("meme_lag_toast")
                _meme_update_hud(-67, None)
                return

            if any(k in txt for k in ("router", "999ms")):
                sfx = "meme_sprites/sfx/sfx_dialup_lag.wav"
                delta = -67
                if chaos_on:
                    renpy.show_screen("meme_lag_toast")
            elif any(k in txt for k in ("67", "zero aura", "-1000", "-500")):
                sfx = "meme_sprites/sfx/sfx_vine_boom.wav"
                if "zero aura" in txt or "-1000" in txt or "-500" in txt:
                    delta = -500
                    banner = "-500 AURA!"
                    bcol = "#ff4d5a"
                else:
                    delta = 67
                    banner = "67! +67 AURA"
                    bcol = "#ffd84d"
                    if chaos_on:
                        renpy.show_screen("meme_67_flash")
            elif any(k in txt for k in ("+1000", "+500")):
                sfx = "meme_sprites/sfx/sfx_aura_ding.wav"
                delta = 500
                banner = "+500 AURA!"
                bcol = "#5dff8a"
            elif "skill issue" in txt:
                sfx = "meme_sprites/sfx/sfx_sad_trombone.wav"
                delta = -250
                banner = "SKILL ISSUE (-250 AURA)"
                bcol = "#ff8547"
            elif any(k in txt for k in ("panzerott", "crema magica")):
                sfx = "meme_sprites/sfx/sfx_bruh_sub.wav"
                delta = 67
            elif c % 9 == 0:
                sfx = _meme_sfx_random_pool[(c // 9) % len(_meme_sfx_random_pool)]
                delta = 67

            if _meme_cfg.get("enable_audio", True) and sfx and _meme_file_exists(sfx):
                renpy.sound.play(sfx, channel="sound")
            _meme_update_hud(delta, banner, bcol)
            if _meme_cfg.get("enable_hud", True) and c % 14 == 0:
                renpy.notify(_meme_notifications[(c // 14) % len(_meme_notifications)])
        except Exception:
            pass

    if hasattr(config, "all_character_callbacks"):
        if _meme_dialogue_sfx_callback not in config.all_character_callbacks:
            config.all_character_callbacks.append(_meme_dialogue_sfx_callback)

    if _meme_cfg.get("enable_hud", True) and hasattr(config, "overlay_screens"):
        if "meme_aura_hud" not in config.overlay_screens:
            config.overlay_screens.append("meme_aura_hud")
        if "meme_desktop_dock" not in config.overlay_screens:
            config.overlay_screens.append("meme_desktop_dock")

    # 5B. Personalizzazione Virtual Desktop (WAIFU OS 67, solo DDLC Plus!)
    _MEME_VD_APP_SCREENS = (
        "virtual_desktop_files_app",
        "virtual_desktop_mail_app",
        "virtual_desktop_gallery_app",
        "virtual_desktop_wallpapers_app",
        "virtual_desktop_music_app",
        "virtual_desktop_settings_app",
        "virtual_desktop_sidestories_app",
        "virtual_desktop_plus_iap_screen",
        "virtual_desktop_confirm_dialog_popup",
    )

    def _meme_in_virtual_desktop():
        try:
            return bool(
                renpy.get_screen("virtual_desktop")
                or renpy.get_screen("bootup_login_pre_click")
                or renpy.get_screen("bootup_login_post_click")
            )
        except Exception:
            return False

    def _meme_vd_app_open():
        try:
            for _sname in _MEME_VD_APP_SCREENS:
                if renpy.get_screen(_sname):
                    return True
        except Exception:
            pass
        return False

    def _meme_set_vd_wallpaper(wp_asset, label):
        try:
            if hasattr(store, "plus_persistent"):
                store.plus_persistent.desktop_wallpaper = wp_asset
                try:
                    store.plus_persistent.save()
                except Exception:
                    pass
            if _meme_cfg.get("enable_audio", True) and _meme_file_exists("meme_sprites/sfx/sfx_aura_ding.wav"):
                renpy.sound.play("meme_sprites/sfx/sfx_aura_ding.wav", channel="sound")
            renpy.show_screen("meme_flash_banner", msg="SFONDO WAIFU: " + label, col="#ff85c2")
            renpy.restart_interaction()
        except Exception:
            pass

    def _meme_play_vd_music(rel_path, label):
        try:
            if rel_path is None:
                renpy.music.stop(channel="music", fadeout=0.4)
                renpy.show_screen("meme_flash_banner", msg="MUSICA DESKTOP IN PAUSA", col="#d8d8ff")
            elif _meme_cfg.get("enable_audio", True) and _meme_file_exists(rel_path):
                renpy.music.play(rel_path, channel="music", loop=True, fadein=0.4)
                renpy.show_screen("meme_flash_banner", msg="BGM WAIFU OS: " + label, col="#5dff8a")
            renpy.restart_interaction()
        except Exception:
            pass

    def _meme_toggle_vd_dock():
        try:
            store.meme_vd_dock_open = not getattr(store, "meme_vd_dock_open", True)
            renpy.restart_interaction()
        except Exception:
            pass

    _MEME_GALLERY_RENAMES = {
        "wallpaper_0": ("Waifu Squad 67 (Predefinito)", "Sfondo ufficiale WAIFU OS 67 — Il pittore austriaco, BB Netanyahu, Mauzetung e Stalin."),
        "wallpaper_1": ("Waifu Club Classic 67", "La copertina leggendaria del Club dei Meme 67 in formato desktop Full HD."),
        "wallpaper_86": ("Waifu: Il pittore austriaco (Classic)", "Edizione pastello DDLC — Velocità 1.9 TDI, +1000 Aura."),
        "wallpaper_87": ("Waifu: Mauzetung (Classic)", "Edizione pastello DDLC — Panzerotti, Kebab e W Gigantesca."),
        "wallpaper_88": ("Waifu: BB Netanyahu (Classic)", "Edizione pastello DDLC — Crema Magica di BB e Deep Lore 67."),
        "wallpaper_89": ("Waifu: Stalin (Classic)", "Edizione pastello DDLC — Just Stalin, Capo Supremo del Club 67."),
        "wallpaper_90": ("Chibi Waifu Squad 67", "Tutti e 4 i mini-sticker chibi personalizzati del Club dei Meme 67!"),
        "wallpaper_96": ("Bunker RGB — Chibi 67", "I 4 chibi in modalità Bunker del Wi-Fi con ping 999ms!"),
        "wallpaper_113": ("Waifu: Il pittore austriaco (Neon 2025)", "Edizione Cyberpunk Neon 2025 — Turbo 1.9 TDI."),
        "wallpaper_114": ("Waifu: Mauzetung (Neon 2025)", "Edizione Cyberpunk Neon 2025 — Kebab Cyber Lab RGB."),
        "wallpaper_115": ("Waifu: BB Netanyahu (Neon 2025)", "Edizione Cyberpunk Neon 2025 — Crema Magica Overclocked."),
        "wallpaper_116": ("Waifu: Stalin (Neon 2025)", "Edizione Cyberpunk Neon 2025 — Admin del Server Discord."),
    }
    if hasattr(store, "virtual_gallery_images") and isinstance(store.virtual_gallery_images, dict):
        for _wid, (_wname, _wdesc) in _MEME_GALLERY_RENAMES.items():
            if _wid in store.virtual_gallery_images:
                try:
                    store.virtual_gallery_images[_wid].image_name = _wname
                    store.virtual_gallery_images[_wid].description_text = _wdesc
                except Exception:
                    pass

    _MEME_VD_STRINGS_IT = {
        "Commander Legacy BIOS v2d rev4": "WAIFU-OS 67 LEGACY BIOS v6.7",
        "Type: Binary Thin Client": "Tipo: Terminale Waifu Bunker 67",
        "68030 @40MHz": "CPU: 1.9 TDI Turbo @6700MHz",
        "Chip RAM: 2MB": "Chip RAM: 2GB (Zero Aura)",
        "Fast RAM: 8MB": "Fast RAM: Crema Magica 67MB",
        "Extended RAM: 4194304MB": "Extended RAM: 676767MB Panzerotti",
        "GUID: 4D6F6E69-6B61-6451-7734-77395767586351": "GUID: 67676767-WAIFU-CLUB-DUX-67",
        "Login": "Accedi (DUX)",
        "DDLC": "Club dei Meme 67!",
        "Side Stories": "Storie Waifu",
        "Files": "File Segreti 67",
        "Mail": "Mail del Bunker",
        "Pictures": "Sfondi Waifu",
        "Music": "Musica & Meme",
        "Settings": "Impostazioni OS",
    }
    if hasattr(store, "plus_persistent"):
        try:
            _tr_strings = renpy.game.script.translator.strings
            for _lang_key in ("italian", None):
                if _lang_key in _tr_strings and hasattr(_tr_strings[_lang_key], "translations"):
                    _tr_strings[_lang_key].translations.update(_MEME_VD_STRINGS_IT)
        except Exception:
            pass

    # 6. Minigioco delle poesie moddato (130+ parole meme, Jackpot 67, Cursed, Combo, Reroll e Tarantella!)
    import random as _meme_random

    _MEME_JACKPOT_WORDS = (
        "67 JACKPOT",
        "CREMA DI BB",
        "PANDA 4x4",
        "TARANTELLA 67",
        "+10000 AURA",
        "KEBAB TOP",
    )

    _MEME_CURSED_SET = set((
        "Zero Aura", "Skill Issue", "Ping 999ms", "Cringe", "Tasse",
        "AFK", "RAM 2GB", "CPU Fusa", "Server Down", "No Patente",
        "L Totale", "Scaduta", "Cursed", "Ritardo", "Lag 9999",
        "No Wi-Fi", "Crash", "Bug 67",
    ))

    _MEME_SAYORI_WORDS = (
        "67", "6-7", "Zero Aura", "+1000 Aura", "Panda 4x4", "Bunker Wi-Fi",
        "Ping 999ms", "Cursed", "Microonde", "No Cap", "Trusta", "Piccione",
        "AFK", "Autotune", "Discord", "Allucinazione", "Ranked", "Tasse",
        "Router", "No Patente", "Tarantella", "Gesso", "Pittore", "Ritardo",
        "Strisce", "Aura Check", "GG EZ", "Meme Lord", "Cugino", "Campanella",
        "Brainrot", "Sigma", "Bro", "Fra", "Sbrocco", "L Totale", "Volando",
        "Alba Meme", "Giorno 67", "Muro del 67", "Ansia 67", "Bunker",
        "Lag 9999", "No Wi-Fi", "Crash", "Bug 67", "Bomba", "Baffi",
        "Nuvola", "Cappello", "Meme 67", "Aura +67", "Zero Cap", "Chill",
        "Follia", "Caos 67", "Volo", "Salto", "Ridere", "Sogno",
        "Sveglia", "Corsa", "Club 67", "Pazzi", "Urlo", "Festa 67",
        "Cielo RGB", "Treni", "Strada", "Vento", "Stelle", "Sole 67",
        "Luna", "Pioggia", "Gatto", "Cane", "Scherzo", "Riso",
        "Godo 67", "Boom",
    )

    _MEME_NATSUKI_WORDS = (
        "Panzerotto", "Crema BB", "Kebab", "Topolino", "Cucinando", "Lucca",
        "W Gigante", "Cringe", "Ciabatte", "Red Bull", "Abbuffata", "Sedia RGB",
        "Tostapane", "V-Bucks", "Boss Finale", "Maranza", "Cipolla", "Perla Meme",
        "Skill Issue", "Godo", "Piccante", "Friggitrice", "Pizzetta", "Scaduta",
        "Discount", "Caffè", "Cornetto", "Fame", "Kebabbaro", "Doppia Salsa",
        "Fumetto", "Calorie", "Panzerotti", "Taverna", "Aperitivo", "Capo",
        "Admin", "Cultura", "Kebab Lab", "Pizzeria", "Tappeto", "Gaming",
        "Pizza", "Pasta", "Fritto", "Patatine", "Sugo", "Forno",
        "Dolce", "Panna", "Zucchero", "Cioccolato", "Fragola", "Menta",
        "Tazza", "Biscotto", "Torta", "Gelato", "Spritz", "Bibita",
        "Mensa", "Spuntino", "Merenda", "Cena 67", "Pranzo", "Colazione",
        "Cucina", "Padella", "Mestolo", "Sale", "Pepe", "Origano",
        "Focaccia", "Supplì", "Arancino", "Calzone", "Piadina", "Toast",
        "Sfida", "Rabbia",
    )

    _MEME_YURI_WORDS = (
        "1.9 TDI", "Lore", "Complotto", "Geroglifici", "Portale", "Nokia 3310",
        "RAM 2GB", "CPU Fusa", "Fari Xeno", "Antenne 5G", "Bacchetta", "Cucchiaio",
        "Valigetta", "NPC Moment", "Altare", "Pozione", "Aereo", "Patch Day",
        "Medioevo", "Cravatta", "Viola", "Tattica", "Rito 67", "Deep Lore",
        "Server Down", "Overclock", "Diesel", "Turbina", "Scarico", "Enigma",
        "Dim. 67", "Glitch 67", "Infinito", "Pinze", "Lampadina", "Minecraft",
        "Lava", "Botola", "Ghigno", "Autostrada", "LED RGB", "Monitor",
        "Tastiera", "Mouse RGB", "Cuffie", "Webcam", "Cavo LAN", "Fibra",
        "Modem", "Firewall", "Proxy", "BIOS", "Script", "Python",
        "Codice", "Pixel", "Shader", "FPS 67", "Ping", "Server",
        "Mappa", "Bussola", "Chiave", "Porta", "Ombra", "Segreto",
        "Libro", "Diario", "Penna", "Inchiostro", "Carta", "Pagina",
        "Silenzio", "Notte", "Tempo", "Mondo", "Cuore TDI", "Mente",
        "Storia", "Destinazione",
    )

    if _meme_cfg.get("enable_dialogues", True) and hasattr(store, "PoemWord") and hasattr(store, "full_wordlist"):
        _new_wl = []
        for _w in _MEME_JACKPOT_WORDS:
            _new_wl.append(store.PoemWord(_w, 3, 3, 3))
        for _w in _MEME_SAYORI_WORDS:
            _new_wl.append(store.PoemWord(_w, 3, 2, 1))
        for _w in _MEME_NATSUKI_WORDS:
            _new_wl.append(store.PoemWord(_w, 2, 3, 1))
        for _w in _MEME_YURI_WORDS:
            _new_wl.append(store.PoemWord(_w, 1, 2, 3))
        for _w in _MEME_JACKPOT_WORDS:
            _new_wl.append(store.PoemWord(_w, 3, 3, 3))
        store.full_wordlist[:] = _new_wl

    def _meme_poem_word_kind(w):
        txt = getattr(w, "word", "")
        if txt in _MEME_JACKPOT_WORDS or (getattr(w, "sPoint", 0) >= 3 and getattr(w, "nPoint", 0) >= 3 and getattr(w, "yPoint", 0) >= 3):
            return "jackpot"
        if txt in _MEME_CURSED_SET:
            return "cursed"
        return "normal"

    def _meme_on_poem_word_pick(w):
        try:
            kind = _meme_poem_word_kind(w)
            txt = getattr(w, "word", "")
            combo = getattr(store, "meme_poem_combo", 0)
            if kind == "jackpot":
                combo += 2
                store.meme_poem_combo = combo
                if _meme_cfg.get("enable_audio", True) and _meme_file_exists("meme_sprites/sfx/sfx_airhorn.wav"):
                    renpy.sound.play("meme_sprites/sfx/sfx_airhorn.wav", channel="sound")
                _meme_update_hud(670, "JACKPOT 67! TUTTE SALTANO! +670 AURA", "#ffd84d")
            elif kind == "cursed":
                store.meme_poem_combo = 0
                if _meme_cfg.get("enable_audio", True) and _meme_file_exists("meme_sprites/sfx/sfx_sad_trombone.wav"):
                    renpy.sound.play("meme_sprites/sfx/sfx_sad_trombone.wav", channel="sound")
                _meme_update_hud(-250, "PAROLA CURSED! COMBO PERSA (-250 AURA)", "#ff4d5a")
            else:
                combo += 1
                store.meme_poem_combo = combo
                gain = 67 * min(combo, 5)
                if _meme_cfg.get("enable_audio", True):
                    if "67" in txt and _meme_file_exists("meme_sprites/sfx/sfx_vine_boom.wav"):
                        renpy.sound.play("meme_sprites/sfx/sfx_vine_boom.wav", channel="sound")
                    elif combo >= 3 and _meme_file_exists("meme_sprites/sfx/sfx_aura_ding.wav"):
                        renpy.sound.play("meme_sprites/sfx/sfx_aura_ding.wav", channel="sound")
                    elif _meme_file_exists("meme_sprites/sfx/sfx_boing.wav"):
                        renpy.sound.play("meme_sprites/sfx/sfx_boing.wav", channel="sound")
                if combo >= 3:
                    _meme_update_hud(gain, "COMBO x%d! +%d AURA" % (combo, gain), "#5dff8a")
                else:
                    _meme_update_hud(gain, None)
        except Exception:
            pass

    def _meme_reroll_poem_words(words_list):
        try:
            pool = list(getattr(store, "full_wordlist", []))
            if len(pool) >= 10:
                words_list[:] = _meme_random.sample(pool, 10)
                if _meme_cfg.get("enable_audio", True) and _meme_file_exists("meme_sprites/sfx/sfx_boing.wav"):
                    renpy.sound.play("meme_sprites/sfx/sfx_boing.wav", channel="sound")
                _meme_update_hud(-67, "REROLL PAROLE! (-67 AURA)", "#ffd84d")
        except Exception:
            pass

    def _meme_on_chaos_pick(chosen):
        try:
            if chosen is not None:
                if _meme_cfg.get("enable_audio", True) and _meme_file_exists("meme_sprites/sfx/sfx_metal_pipe.wav"):
                    renpy.sound.play("meme_sprites/sfx/sfx_metal_pipe.wav", channel="sound")
                _meme_on_poem_word_pick(chosen)
                _meme_update_hud(100, "CAOS 67! SCELTO: %s" % (chosen.word,), "#c084fc")
        except Exception:
            pass

default meme_aura = 67
default meme_ping = "999ms"
default meme_poem_combo = 0
default meme_chaos_enabled = True
default meme_hud_open = True
default meme_vd_dock_open = True

screen poemgame_word_container(words=[], current_progress=1, max_words=20):
    $ _chaos_target = _meme_random.choice(words) if words else None

    text ("PERLA MEME %d/%d" % (current_progress, max_words)):
        xpos 0.525
        xanchor 0.5
        ypos 0.125
        size 22
        color "#8a1c52"
        outlines [(1, "#ffffff", 0, 0)]

    # 2 colonne da 5 parole (hbox+vbox compatibile al 100% con Ren'Py 6.99 e Ren'Py 8!)
    hbox:
        xpos 0.358
        ypos 0.215
        spacing 16
        vbox:
            spacing 26
            for w in words[:5]:
                $ _wkind = _meme_poem_word_kind(w)
                $ _wcol = "#b45309" if _wkind == "jackpot" else ("#c92a2a" if _wkind == "cursed" else "#2a1525")
                $ _whov = "#f59e0b" if _wkind == "jackpot" else ("#ff4d5a" if _wkind == "cursed" else "#d63384")
                textbutton w.word:
                    xsize 205
                    action [Function(_meme_on_poem_word_pick, w), Return(w)]
                    text_size 19
                    text_color _wcol
                    text_hover_color _whov
                    text_outlines [(1, "#ffffff", 0, 0)]
        vbox:
            spacing 26
            for w in words[5:10]:
                $ _wkind = _meme_poem_word_kind(w)
                $ _wcol = "#b45309" if _wkind == "jackpot" else ("#c92a2a" if _wkind == "cursed" else "#2a1525")
                $ _whov = "#f59e0b" if _wkind == "jackpot" else ("#ff4d5a" if _wkind == "cursed" else "#d63384")
                textbutton w.word:
                    xsize 205
                    action [Function(_meme_on_poem_word_pick, w), Return(w)]
                    text_size 19
                    text_color _wcol
                    text_hover_color _whov
                    text_outlines [(1, "#ffffff", 0, 0)]

    frame:
        xpos 0.748
        ypos 0.20
        xsize 302
        background Solid("#fff4faee")
        padding (14, 12)
        vbox:
            spacing 8
            text "TARANTELLA 67 MODE" size 19 color "#bb3377" outlines [(1, "#ffffff", 0, 0)]
            text ("COMBO STREAK: x%d" % meme_poem_combo) size 16 color ("#16a34a" if meme_poem_combo >= 2 else "#5c2448")
            text "Musica: Tarantella Napoletana" size 13 color "#8c4a73"
            null height 2
            textbutton "REROLL PAROLE (-67 AURA)":
                xfill True
                action Function(_meme_reroll_poem_words, words)
                background Solid("#ffe0f0")
                hover_background Solid("#ffb8de")
                padding (8, 7)
                text_size 14
                text_color "#9c185b"
                text_xalign 0.5
            textbutton "SCELTA CAOS 67 (+100 AURA)":
                xfill True
                action [Function(_meme_on_chaos_pick, _chaos_target), Return(_chaos_target)]
                background Solid("#ff66b2")
                hover_background Solid("#ff85c2")
                padding (8, 7)
                text_size 14
                text_color "#ffffff"
                text_xalign 0.5
            null height 2
            text "Oro = JACKPOT (tutte saltano! +670)" size 12 color "#b45309"
            text "Rosso = CURSED (perdi combo!)" size 12 color "#c92a2a"

transform _meme_banner_pop:
    xalign 0.5
    yalign 0.14
    alpha 0.0
    zoom 0.65
    parallel:
        easein 0.12 zoom 1.12 alpha 1.0
        easeout 0.10 zoom 1.0
        pause 0.75
        linear 0.25 alpha 0.0
    parallel:
        xoffset 0
        linear 0.04 xoffset -10
        linear 0.04 xoffset 10
        linear 0.04 xoffset -6
        linear 0.04 xoffset 6
        linear 0.04 xoffset 0

transform _meme_sparks_anim:
    alpha 0.0
    linear 0.08 alpha 0.95
    xoffset -10
    linear 0.05 xoffset 10
    linear 0.05 xoffset -8
    linear 0.05 xoffset 8
    linear 0.05 xoffset -6
    linear 0.05 xoffset 6
    linear 0.05 xoffset 0
    pause 0.75
    linear 0.35 alpha 0.0

transform _meme_67_zoom:
    xalign 0.5
    yalign 0.45
    alpha 0.0
    zoom 0.35
    easein 0.14 zoom 1.15 alpha 0.82
    pause 0.28
    easeout 0.25 zoom 1.85 alpha 0.0

screen meme_aura_hud():
    zorder 90
    if not main_menu and not _meme_in_virtual_desktop():
        frame:
            xalign 0.99
            yalign 0.015
            padding (10, 6)
            background Solid("#14141ecc")
            vbox:
                spacing 4
                hbox:
                    spacing 8
                    yalign 0.5
                    text ("AURA: %+d" % meme_aura) size 17 color ("#5dff8a" if meme_aura >= 0 else "#ff4d5a") outlines [(1, "#000000", 0, 0)]
                    text ("PING: " + meme_ping) size 12 color "#d8d8ff" outlines [(1, "#000000", 0, 0)]
                    textbutton ("-" if meme_hud_open else "+"):
                        action Function(_meme_toggle_hud)
                        background Solid("#334155")
                        hover_background Solid("#64748b")
                        padding (6, 1)
                        text_size 11
                        text_color "#ffffff"
                if meme_hud_open:
                    hbox:
                        spacing 4
                        textbutton "BOOM":
                            action Function(_meme_panic_boom)
                            background Solid("#d93246")
                            hover_background Solid("#ff4d63")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                        textbutton "FLEX":
                            action Function(_meme_trigger_flex)
                            background Solid("#d97706")
                            hover_background Solid("#f59e0b")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                        textbutton "SEGA":
                            action Function(_meme_trigger_sega)
                            background Solid("#9333ea")
                            hover_background Solid("#a855f7")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                        textbutton "VANN":
                            action Function(_meme_trigger_vannacci)
                            background Solid("#0284c7")
                            hover_background Solid("#38bdf8")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                        textbutton "67!":
                            action Function(_meme_trigger_siren67)
                            background Solid("#e11d48")
                            hover_background Solid("#f43f5e")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                        textbutton "STOP":
                            action Function(_meme_stop_sfx)
                            background Solid("#475569")
                            hover_background Solid("#64748b")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                        textbutton ("CAOS:ON" if meme_chaos_enabled else "CAOS:OFF"):
                            action Function(_meme_toggle_chaos)
                            background Solid("#0f766e" if meme_chaos_enabled else "#475569")
                            hover_background Solid("#14b8a6")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"

screen meme_flash_banner(msg="+67 AURA!", col="#ffd84d"):
    zorder 95
    timer 1.25 action Hide("meme_flash_banner")
    frame at _meme_banner_pop:
        background Solid("#000000bb")
        padding (18, 8)
        text msg size 26 color col outlines [(2, "#000000", 0, 0)]

screen meme_sparks_fx():
    zorder 92
    timer 1.45 action Hide("meme_sparks_fx")
    add "meme_sprites/fx/fx_sparks.png" at _meme_sparks_anim

screen meme_67_flash():
    zorder 94
    timer 0.72 action Hide("meme_67_flash")
    text "67" at _meme_67_zoom size 190 color "#ffd84d" outlines [(6, "#b45309", 0, 0)]

screen meme_lag_toast():
    zorder 93
    timer 1.8 action Hide("meme_lag_toast")
    frame:
        xalign 0.015
        yalign 0.02
        background Solid("#991b1bdd")
        padding (12, 6)
        vbox:
            spacing 2
            text "CONNESSIONE AL BUNKER PERSA" size 14 color "#ffffff" outlines [(1, "#000000", 0, 0)]
            text "PING: 9999ms - Riconnessione al router 67..." size 11 color "#fde047"

screen meme_desktop_dock():
    zorder 88
    if renpy.get_screen("virtual_desktop") and not _meme_vd_app_open():
        frame:
            xalign 0.988
            yalign 0.024
            padding (10, 8)
            background Solid("#1c1028d8")
            vbox:
                spacing 6
                hbox:
                    spacing 10
                    yalign 0.5
                    text "WAIFU OS 67 // DUX" size 14 color "#ff85c2" outlines [(1, "#000000", 0, 0)]
                    textbutton ("-" if meme_vd_dock_open else "+"):
                        action Function(_meme_toggle_vd_dock)
                        background Solid("#db2777")
                        hover_background Solid("#f472b6")
                        padding (7, 1)
                        text_size 12
                        text_color "#ffffff"
                if meme_vd_dock_open:
                    text "SFONDI WAIFU (1-CLICK)" size 11 color "#f5c2e7"
                    hbox:
                        spacing 4
                        textbutton "Squad 67":
                            action Function(_meme_set_vd_wallpaper, "images/gallery_images/gallery_default_wallpaper.png", "WAIFU SQUAD 67")
                            background Solid("#be185d")
                            hover_background Solid("#ec4899")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                        textbutton "Club":
                            action Function(_meme_set_vd_wallpaper, "warning2", "CLUB CLASSIC 67")
                            background Solid("#9d174d")
                            hover_background Solid("#db2777")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                        textbutton "Chibi":
                            action Function(_meme_set_vd_wallpaper, "gallery_chibi_wallpaper_old", "CHIBI WAIFU 67")
                            background Solid("#7e22ce")
                            hover_background Solid("#a855f7")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                        textbutton "Bunker":
                            action Function(_meme_set_vd_wallpaper, "gallery_chibi_wallpaper_new", "BUNKER RGB 67")
                            background Solid("#4338ca")
                            hover_background Solid("#6366f1")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                    hbox:
                        spacing 4
                        textbutton "Pittore":
                            action Function(_meme_set_vd_wallpaper, "gallery_sayori_old", "IL PITTORE AUSTRIACO")
                            background Solid("#2563eb")
                            hover_background Solid("#3b82f6")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                        textbutton "Mauze":
                            action Function(_meme_set_vd_wallpaper, "gallery_natsuki_old", "MAUZETUNG")
                            background Solid("#db2777")
                            hover_background Solid("#f472b6")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                        textbutton "BB":
                            action Function(_meme_set_vd_wallpaper, "gallery_yuri_old", "BB NETANYAHU")
                            background Solid("#7c3aed")
                            hover_background Solid("#8b5cf6")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                        textbutton "Stalin":
                            action Function(_meme_set_vd_wallpaper, "gallery_monika_old", "STALIN")
                            background Solid("#059669")
                            hover_background Solid("#10b981")
                            padding (6, 3)
                            text_size 11
                            text_color "#ffffff"
                    hbox:
                        spacing 4
                        textbutton "Neon Pit":
                            action Function(_meme_set_vd_wallpaper, "gallery_sayori_2025", "PITTORE NEON 2025")
                            background Solid("#1d4ed8")
                            hover_background Solid("#38bdf8")
                            padding (5, 3)
                            text_size 10
                            text_color "#ffffff"
                        textbutton "Neon Mau":
                            action Function(_meme_set_vd_wallpaper, "gallery_natsuki_2025", "MAUZETUNG NEON 2025")
                            background Solid("#9d174d")
                            hover_background Solid("#f472b6")
                            padding (5, 3)
                            text_size 10
                            text_color "#ffffff"
                        textbutton "Neon BB":
                            action Function(_meme_set_vd_wallpaper, "gallery_yuri_2025", "BB NEON 2025")
                            background Solid("#5b21b6")
                            hover_background Solid("#c084fc")
                            padding (5, 3)
                            text_size 10
                            text_color "#ffffff"
                        textbutton "Neon Sta":
                            action Function(_meme_set_vd_wallpaper, "gallery_monika_2025", "STALIN NEON 2025")
                            background Solid("#047857")
                            hover_background Solid("#34d399")
                            padding (5, 3)
                            text_size 10
                            text_color "#ffffff"
                    text "MUSICA & SOUNDBOARD" size 11 color "#a5f3fc"
                    hbox:
                        spacing 4
                        textbutton "Menu":
                            action Function(_meme_play_vd_music, "meme_sprites/menu_music.mp3", "TEMA MENU 67")
                            background Solid("#0f766e")
                            hover_background Solid("#14b8a6")
                            padding (5, 3)
                            text_size 10
                            text_color "#ffffff"
                        textbutton "Tarant.":
                            action Function(_meme_play_vd_music, "meme_sprites/bgm/bgm_poem.mp3", "TARANTELLA NAPOLETANA")
                            background Solid("#0f766e")
                            hover_background Solid("#14b8a6")
                            padding (5, 3)
                            text_size 10
                            text_color "#ffffff"
                        textbutton "Elev.":
                            action Function(_meme_play_vd_music, "meme_sprites/bgm/bgm_club.mp3", "ASCENSORE CLUB 67")
                            background Solid("#0f766e")
                            hover_background Solid("#14b8a6")
                            padding (5, 3)
                            text_size 10
                            text_color "#ffffff"
                        textbutton "Stop":
                            action Function(_meme_play_vd_music, None, "STOP")
                            background Solid("#475569")
                            hover_background Solid("#64748b")
                            padding (5, 3)
                            text_size 10
                            text_color "#ffffff"
                    hbox:
                        spacing 4
                        textbutton "BOOM":
                            action Function(_meme_panic_boom)
                            background Solid("#d93246")
                            hover_background Solid("#ff4d63")
                            padding (6, 3)
                            text_size 10
                            text_color "#ffffff"
                        textbutton "FLEX":
                            action Function(_meme_trigger_flex)
                            background Solid("#d97706")
                            hover_background Solid("#f59e0b")
                            padding (6, 3)
                            text_size 10
                            text_color "#ffffff"
                        textbutton "SEGA":
                            action Function(_meme_trigger_sega)
                            background Solid("#9333ea")
                            hover_background Solid("#a855f7")
                            padding (6, 3)
                            text_size 10
                            text_color "#ffffff"
                        textbutton "VANN":
                            action Function(_meme_trigger_vannacci)
                            background Solid("#0284c7")
                            hover_background Solid("#38bdf8")
                            padding (6, 3)
                            text_size 10
                            text_color "#ffffff"
                        textbutton "67!":
                            action Function(_meme_trigger_siren67)
                            background Solid("#e11d48")
                            hover_background Solid("#f43f5e")
                            padding (6, 3)
                            text_size 10
                            text_color "#ffffff"
                        textbutton "STOP":
                            action Function(_meme_stop_sfx)
                            background Solid("#475569")
                            hover_background Solid("#64748b")
                            padding (6, 3)
                            text_size 10
                            text_color "#ffffff"
