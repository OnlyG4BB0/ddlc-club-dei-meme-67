# Doki Doki Club dei Meme 67! — Modpack & Launcher

![Doki Doki Club dei Meme 67!](assets/menu_bg.png)

Modpack italiana completa (parodia/meme) per **Doki Doki Literature Club Plus!** e **Doki Doki Literature Club! (Classico)**, completa di **Launcher `.exe` in stile Doki Doki** con switch istantaneo tra **Versione Moddata** e **Versione Vanilla (originale)**.

## Download Rapido (Consigliato)

Scarica il pacchetto completo pronto all'uso dalla sezione **Releases**:

- **Download diretto ZIP (ottimizzato ~139 MB):** [DDLC_ClubDeiMeme67_Modpack.zip](https://github.com/OnlyG4BB0/ddlc-club-dei-meme-67/releases/latest/download/DDLC_ClubDeiMeme67_Modpack.zip)
- **Pagina Releases:** [Tutte le release](https://github.com/OnlyG4BB0/ddlc-club-dei-meme-67/releases/latest)

## Compatibilità

- **Doki Doki Literature Club Plus!** (Ren'Py 8 — 1080p, Epic Games / Steam)
- **Doki Doki Literature Club! Normale** (Ren'Py 6.99 — 720p, Steam / ddlc.moe)

*(La mod è 100% reversibile: non modifica mai gli archivi `.rpa` originali né i file di salvataggio.)*

## Contenuti della Modpack

- **Launcher `.exe` in stile Doki Doki** (`DDLC_ClubDeiMeme67_Launcher.exe`, senza bisogno di Python):
  - **Auto-Updater integrato da GitHub**: controlla automaticamente all'avvio se esiste una nuova Release e scarica/installa gli aggiornamenti (incluso il Launcher `.exe`) in 1 click!
  - Rilevamento automatico della cartella di DDLC / DDLC Plus!
  - Switch in 1 click tra **AVVIA MODDATA (Club dei Meme 67!)** e **AVVIA VANILLA (Originale)**
  - **Installatore Patch ITA 1-click** (da file `.zip`) per chi gioca da DDLC Standard
  - Disinstallazione pulita in 1 click
- **Dialoghi & Lore Italiana pulita e leggibile**: riscritture coerenti del Club dei Meme con accordo articoli singolare/plurale e supporto a tutte le virgolette (`"..."`, `«...»`, `“...”`).
- **Personaggi, 20 Espressioni rifinite, 28 Scene CG, 20 Titoli di Coda & 10 Mini-Sticker Chibi personalizzati** (copertura completa dall'Atto 1 fino ai titoli di coda finali, incluso il menu fantasma dell'Atto 2).
- **Intro di apertura SEGA (Sonic 1)** con video + audio al posto dei titoli iniziali standard.
- **Minigioco delle Poesie "Tarantella 67 Mode"**:
  - 252 parole meme italiane, parole **JACKPOT** (tutte saltano +670 Aura), parole **CURSED**, Combo Streak, **Reroll Parole** e **Scelta Caos 67**
  - Musica **Tarantella Napoletana** di sottofondo
- **HUD Live + Soundboard In-Game**: contatore `AURA`, `PING`, tasto **`-`/`+`** per ridurre a icona, tasto **`STOP`** per silenziare subito gli effetti lunghi e pulsanti rapidi (`BOOM`, `FLEX`, `SEGA`, `VANN`, `67!`, `CAOS:ON/OFF`).
- **Virtual Desktop "WAIFU OS 67" (DDLC Plus!)**:
  - 12 sfondi desktop Waifu Full HD (Classic, Neon 2025, Chibi, Bunker RGB) + miniature nella Galleria
  - 14 card Side Story personalizzate (attive e bloccate) + banner `iap_plus_monika.png`
  - Reskin completo di Login, Avatar `DUX`, BIOS, Taskbar, Menu Start e loghi delle app
  - **Dock Live sul Desktop** per cambiare sfondo Waifu, musica ed effetti sonori in 1 click (incluso `STOP`)
- **Ambientazioni e Musiche custom** per menu, aula, strada, bunker RGB e laboratorio kebab.

### Anteprima Virtual Desktop (WAIFU OS 67)

![Virtual Desktop WAIFU OS 67](assets/desktop_waifu_os_67.png)

## Come Installare e Giocare

1. Scarica [DDLC_ClubDeiMeme67_Modpack.zip](https://github.com/OnlyG4BB0/ddlc-club-dei-meme-67/releases/latest/download/DDLC_ClubDeiMeme67_Modpack.zip).
2. **Estrai tutta la cartella dello ZIP** sul tuo PC (non avviare il `.exe` da dentro lo ZIP chiuso).
3. Apri `DDLC_ClubDeiMeme67_Launcher.exe`.
   - *Nota Windows SmartScreen:* essendo un eseguibile compilato con PyInstaller senza firma commerciale, Windows potrebbe mostrare l'avviso *"PC protetto da Windows"*. Clicca **Ulteriori informazioni → Esegui comunque**. Il codice sorgente completo del launcher è visibile in questo repository (`Launcher_Modpack.py`).
4. Verifica o seleziona la cartella principale del tuo DDLC (dove si trova `DDLC.exe`).
5. Clicca **AVVIA MODDATA** per giocare con la mod oppure **AVVIA VANILLA** per tornare subito al gioco originale.

## DDLC Standard in Italiano

Su **DDLC Standard (1.1.1)** il gioco base è in inglese, ma questa modpack include già:
- **Menu, impostazioni, interfaccia, HUD, minigioco delle poesie e meme automaticamente in italiano**, più sostituzioni meme anche sulle battute inglesi.
- **Vuoi tradurre in italiano anche tutti gli 8.000+ dialoghi base di DDLC Standard?**
  1. Clicca **`♥ Patch ITA Dialoghi (DDLC Standard)`** nel nostro Launcher e premi **SÌ**: si apre la pagina ufficiale gratuita di *All-Ice Team* (https://alliceteam.altervista.org/doki-doki-literature-club-patch-ita/).
  2. Clicca **DOWNLOAD PATCH ITA** sul sito: appena il browser termina il download, **il Launcher la rileva automaticamente nella cartella Download e la installa da solo dentro DDLC** (riapplicando subito la modpack sopra)!
  3. Clicca **AVVIA MODDATA**: tutto DDLC Standard sarà al 100% in italiano con tutti i nostri meme!

## Come Disinstallare

Apri `DDLC_ClubDeiMeme67_Launcher.exe`, seleziona la cartella del gioco e clicca **DISINSTALLA**. Tutti i file aggiunti dalla mod verranno rimossi senza toccare i tuoi salvataggi.

## Codice Sorgente

Questo repository contiene il codice sorgente ispezionabile del launcher (`Launcher_Modpack.py`) e dello script Ren'Py (`zz_custom_names.rpy`). Gli asset multimediali e il launcher `.exe` precompilato sono distribuiti nell'archivio ZIP della [Release ufficiale](https://github.com/OnlyG4BB0/ddlc-club-dei-meme-67/releases/latest).
