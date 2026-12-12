# GL Player

A viewer for DOS **GRASP `.GL` animations**, the self-contained slideshow and animation
archives made with GRASP (GRAphical System for Presentation) in the late 1980s and
early 1990s. GL Player reads the archive, runs its script and draws it in a window on
a modern desktop. You don't need DOS, DOSBox or the original GRASP runtime.

| The menu | Playing an animation |
|----------|----------------------|
| ![GL Player menu listing the .GL files in a folder](screenshots/menu.png) | ![GL Player playing ALLTOONS.GL, an old GRASP 1.x animation](screenshots/playing.png) |

## Requirements

* **Python 3** (3.8 or newer)
* **Tk** for Python (`tkinter`)

There is nothing else to install: no pip packages and no build step. It is a single
script file.

Tk is already included in most Python installs. If `python3 -c "import tkinter"` fails,
install it:

| System            | Command                              |
|-------------------|--------------------------------------|
| Arch / Omarchy    | `sudo pacman -S tk`                  |
| Debian / Ubuntu   | `sudo apt install python3-tk`        |
| Fedora            | `sudo dnf install python3-tkinter`   |
| macOS / Windows   | Included with the python.org installer |

## Getting it

```sh
git clone https://github.com/4RCH4N63L-1111/GL-Player.git
chmod +x GL-Player/glplayer.py
```

## Finding animations

GL Player does not come with any animations. Many original GRASP `.GL` files are
collected here:

**<https://www.freedos.link/Applications/5/ASCII/1/index.htm>**

Download the `.GL` files you want (unzip them if they are archived) and put them in a
folder.

## Usage

Run the player from the folder that holds your `.GL` files:

```sh
cd /folder/with/gl/files
/path/to/GL-Player/glplayer.py
```

Or give the folder as an argument:

```sh
python3 glplayer.py /folder/with/gl/files
```

A menu lists every `.GL` file in that folder.

### Keys

**Menu**

| Key                         | Action                    |
|-----------------------------|---------------------------|
| Up / Down, PgUp / PgDn, Home / End | Select an animation |
| Enter                       | Play the selected animation |
| Esc                         | Quit                      |

**While playing**

| Key        | Action                                                      |
|------------|-------------------------------------------------------------|
| Any key    | Continue when the animation waits for a key press (WAITKEY) |
| Esc        | Stop and go back to the menu                                |

**Display emulation** (in the menu or while playing)

| Key  | Display                                         |
|------|-------------------------------------------------|
| Tab  | Cycle through the display modes below           |
| F1   | VGA (full colour)                               |
| F2   | EGA (16 colours)                                |
| F3   | CGA (4 colours: cyan / magenta / white)         |
| F4   | Monochrome (green phosphor)                     |

## What is supported

* **Images:** Pictor / PC Paint `.PIC` (CGA, EGA and VGA, RLE-compressed and BSAVE),
  `.CLP` clippings and GIF
* **Fonts:** GRASP bitmap fonts
* **Video modes:** the GRASP/Pictor mode letters from 320×200 up to 1024×768, in 2,
  4, 16 or 256 colours, and 40×25 / 80×25 text modes
* **Script commands:** the common ones, including VIDEO, PLOAD, PFADE, PALETTE,
  CLOAD, PUTUP, CFADE, FLY, FLOAT, TEXT, WAITKEY, GOTO / GOSUB, MARK / LOOP,
  WHEN / IFKEY and LINK

* **Old GRASP 1.x ("Ancient") animations**, the ones that otherwise need the obsolete
  OLDGRASP viewer. All eight on the collection page play: ALLTOONS, CITYLIFE, GRAFX,
  MTV2, PCL, PITCH, SPACEY and TURKEY. The GRASP 1.x behaviour comes from the original
  1986 interpreter: space-separated arguments, `FADE`, `WAIT`, `MODE` (CGA palettes),
  `PAN`, `FSTYLE` text shadows, proportional fonts, text-mode screens (`VIDEO 0`–`2`)
  and `CLEARSCR` filling with the current colour

The player skips any command it does not recognise, so animations that use rarer
features still play, but parts of them may be missing.
