# ShellSmith

**Craft your command line.** ShellSmith is a terminal UI for ethical hacking and pentesting that saves you from memorizing commands. Press a shortcut in zsh, pick a command, and it lands on your prompt with your current target already filled in.

![ShellSmith demo](docs/demo.gif)

## Features

- Browse commands per tool (nmap, ffuf, and any tool you add)
- Search across all tools by tool, name, description or command
- Commands are populated automatically with the domain and IP from the last line of `/etc/hosts`
- Preview panel with description, populated command and requirements
- zsh integration: the selected command is inserted into your command line, not executed, so you can review and edit it first

## Requirements

- Python 3.9+
- zsh (the default shell on Kali)
- A target on the **last line** of `/etc/hosts` (see [Target and hosts file](#target-and-hosts-file))
- [Textual](https://github.com/Textualize/textual) (installed from `layout/requirements.txt`)

## Project structure

```
shellsmith/
├── main.py                  # entry point: reads hosts, starts the GUI
├── zsh_cfg/
│   └── shellsmith.plugin.zsh
└── layout/
    ├── controller/          # TargetController: fills in placeholders
    ├── model/               # CommandTemplate, TargetModel, command groups
    ├── services/            # hosts file reading and filtering
    ├── view/                # Textual GUI and test_window.tcss
    ├── requirements.txt     # Python dependencies (textual)
    └── venv/                # virtual environment (created during install)
```

## Installation

### 1. Get the code

```bash
git clone https://github.com/Attaqr/shellsmith.git ~/Desktop/shellsmith
cd ~/Desktop/shellsmith
```

### 2. Create the virtual environment and install dependencies

```bash
python3 -m venv layout/venv
layout/venv/bin/pip install -r layout/requirements.txt
```

Always use the venv's own pip (`layout/venv/bin/pip`), so packages are installed into the venv and not into your system Python.

### 3. Add your target as the last line of `/etc/hosts`

ShellSmith fills in `{domain}` and `{target}` from your hosts file. It only reads the **last line**, so make sure your target is the final entry:

```bash
echo "10.10.10.5 target.htb" | sudo tee -a /etc/hosts
```

If the target has no domain, add just the IP as the last line:

```bash
echo "10.10.10.5" | sudo tee -a /etc/hosts
```

### 4. Test it without zsh

```bash
layout/venv/bin/python main.py
```

Search or browse, then press `Enter` on a command. It is printed to the terminal when the app exits. Press `Ctrl+Q` to quit without selecting.

## Target and hosts file

ShellSmith currently has a deliberately simple target model:

- **Only the last line** of `/etc/hosts` is used. Earlier entries are ignored.
- **Only a single domain** is supported. If the last line lists several hostnames, only the first one is used.
- **A domain is optional.** If the target has no domain, put a single IP as the last line and ShellSmith works with just the IP.

| Last line of `/etc/hosts` | `{target}` | `{domain}` |
|---|---|---|
| `10.10.10.5 target.htb` | `10.10.10.5` | `target.htb` |
| `10.10.10.5` | `10.10.10.5` | stays as the literal text `{domain}` |

When there is no domain, commands that use `{domain}` (for example the ffuf commands) are shown with the literal `{domain}` placeholder, so you can see what is missing and fill it in by hand. Commands that only use `{target}` (such as the nmap commands) work normally.

To switch targets, add the new target as the last line of `/etc/hosts` and start ShellSmith again. The hosts file is read fresh on every start.

## zsh plugin

### 1. Load the plugin

Add it to the end of your `~/.zshrc`:

```bash
echo 'source ~/Desktop/shellsmith/zsh_cfg/shellsmith.plugin.zsh' >> ~/.zshrc
```

Keep the `source` line at the end of the file, so other plugins can't rebind the key afterwards.

### 2. Reload and verify

```bash
source ~/.zshrc
bindkey '^@'
```

The second command should print:

```
"^@" shellsmith-widget
```

### 3. Use it

Press **Ctrl+Space** at any prompt. Pick a command with `Enter` and it is inserted at your cursor. It is not executed, so you can edit it first.

### How the plugin works

The plugin starts `main.py` with a temporary file as argument. The TUI writes the selected command to that file, and the widget inserts it into your command line. A temp file is used because Textual draws on stdout, so the result can't be captured with `$(...)`.

### Configuration

The plugin reads three variables. If your project is not in `~/Desktop/shellsmith`, set them in `~/.zshrc` **before** the `source` line:

```zsh
export SHELLSMITH_DIR="$HOME/tools/shellsmith"
export SHELLSMITH_PYTHON="$SHELLSMITH_DIR/layout/venv/bin/python"
export SHELLSMITH_MAIN="$SHELLSMITH_DIR/main.py"
source "$SHELLSMITH_DIR/zsh_cfg/shellsmith.plugin.zsh"
```

| Variable | Default |
|---|---|
| `SHELLSMITH_DIR` | `/home/kali/Desktop/shellsmith` |
| `SHELLSMITH_PYTHON` | `$SHELLSMITH_DIR/layout/venv/bin/python` |
| `SHELLSMITH_MAIN` | `$SHELLSMITH_DIR/main.py` |

### Changing the shortcut

Edit the two `bindkey` lines at the bottom of `zsh_cfg/shellsmith.plugin.zsh`:

```zsh
bindkey -M emacs '^@' shellsmith-widget   # Ctrl+Space
bindkey -M viins '^@' shellsmith-widget
```

`'^O'` (Ctrl+O) is a good alternative if Ctrl+Space is taken by your terminal or input method. Check whether a key is free before you bind it:

```bash
bindkey | grep '\^O'
```

## Keybindings

| Key | Action |
|---|---|
| `Ctrl+Space` | Open ShellSmith (zsh) |
| Type | Search all tools live |
| `Enter` (in search) | Jump to the results |
| `↑` `↓` | Move through commands |
| `←` `→` | Switch tool (when the table has focus) |
| `Ctrl+←` `Ctrl+→` / `Ctrl+N` `Ctrl+P` | Switch tool (works in the search bar too) |
| `Enter` (in table) | Select the command and exit |
| `/` | Focus the search bar |
| `Esc` | Clear the search |
| `Ctrl+Q` | Quit without selecting |

## Adding commands

Commands are defined in `layout/model/commandTemplates.py` as `CommandTemplate` objects:

```python
gobuster_commands = [
    CommandTemplate(
        name="directory scan",
        description="Scan for directories using gobuster",
        command="gobuster dir -u http://{domain} -w /usr/share/seclists/Discovery/Web-Content/common.txt",
        requires=["gobuster", "seclists"],
    ),
]
```

Then register the group in `get_command_groups()`:

```python
commands['gobuster'] = gobuster_commands
```

The GUI picks up the new tool automatically.

### Placeholders

| Placeholder | Replaced with |
|---|---|
| `{domain}` | The domain on the last line of `/etc/hosts` (stays `{domain}` if there is none) |
| `{target}` | The IP address on the last line of `/etc/hosts` |

`str.format` is used, so a literal brace must be doubled (`{{` and `}}`), and any other placeholder name will raise a `KeyError`.

## How it works

1. `main.py` reads the last line of `/etc/hosts` and builds a `TargetModel` (domain and IP).
2. `TargetController` (in `layout/controller/`) returns every command group as populated `CommandTemplate` copies, using `dataclasses.replace`.
3. `ShellSmithWindow` (in `layout/view/`) receives those groups and only handles display, search and selection.
4. On Enter, the app exits with the selected command string, and `main.py` writes it to the file given as first argument.

## Troubleshooting

**Commands show the wrong target or a leftover `{domain}`.** ShellSmith only reads the last line of `/etc/hosts`. Check what it sees:

```bash
tail -n 1 /etc/hosts
```

If that is not your target, add it as the last line. If it is an IP without a domain, `{domain}` stays as a placeholder by design.

**Nothing happens on Ctrl+Space.** Check the binding:

```bash
bindkey '^@'
```

If it does not print `"^@" shellsmith-widget`, the plugin isn't loaded or another plugin rebinds the key.

**The key never reaches the terminal.** Run `cat -v`, press Ctrl+Space, and look for `^@`. IBus or Fcitx can grab this shortcut.

**The widget fails silently.** Run the exact command by hand to see the traceback:

```bash
cd ~/Desktop/shellsmith
layout/venv/bin/python main.py /tmp/out.txt
cat /tmp/out.txt
```

**`ModuleNotFoundError: textual`.** The venv is missing the dependencies:

```bash
layout/venv/bin/pip install -r layout/requirements.txt
```

**`ModuleNotFoundError: layout...`.** Check that the import paths match the real folder names (`layout.controller`, `layout.model`, `layout.services`, `layout.view`) and that you start `main.py` from the project root.

**The venv won't start after moving or renaming the folder.** A venv has absolute paths baked in, so recreate it:

```bash
rm -rf layout/venv
python3 -m venv layout/venv
layout/venv/bin/pip install -r layout/requirements.txt
```

**Nothing is inserted.** `main.py` must write the selected command to `sys.argv[1]`.

## Limitations

- Only the last line of `/etc/hosts` is used as the target.
- Only one domain is supported per target.
- There is no target selector in the GUI yet.

## Disclaimer

ShellSmith is intended for authorized security testing, CTFs and learning. Only run commands against systems you own or have explicit written permission to test.