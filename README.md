# RP2040 Fact Calendar

Local Git-tracked workflow for developing CircuitPython firmware in VS Code and deploying cleanly to a connected `CIRCUITPY` board on Linux.

## Project Structure

```text
.
├── .vscode/
│   └── tasks.json          # Build task to sync code and install libraries
├── src/
│   ├── code.py             # Main CircuitPython entry point
│   └── settings.toml       # Local secrets/environment variables (gitignored)
├── .gitignore
├── README.md
└── requirements.txt        # CircuitPython library dependencies
```

## Prerequisites

1. **System Tools:** Ensure `rsync` and [`circup`](https://circuitpython.org) are installed on your machine:
   ```bash
   pipx install circup
   ```
2. **Linux Serial Permissions:** Make sure your user belongs to the `dialout` group so VS Code can access the serial REPL (requires a reboot after adding):
   ```bash
   sudo usermod -aG dialout \$USER
   ```

## VS Code Setup

1. **Install Extensions:**
   * **CircuitPython v2** (`joedevivo.vscode-circuitpython`)
   * **Python** (`ms-python.python`)

2. **Select Your Board:**
   * Connect your RP2040 or ESP32-S3 board via USB (use the native **USB** port on dual-port ESP32-S3 boards).
   * Open the Command Palette (`Ctrl+Shift+P`), run **CircuitPython: Choose CircuitPython Board**, and select your hardware to load board-specific pin autocomplete stubs.

3. **Configure Build Task (`.vscode/tasks.json`):**
   Create `.vscode/tasks.json` to mirror `./src/` to your mounted board and install dependencies from `requirements.txt`:
   ```json
   {
       "version": "2.0.0",
       "tasks": [
           {
               "label": "Deploy and Install Libraries",
               "type": "shell",
               "command": "rsync -av --delete --exclude='lib/' --exclude='boot_out.txt' ./src/ /run/media/\$USER/CIRCUITPY/ && circup install -r requirements.txt",
               "problemMatcher": [],
               "group": {
                   "kind": "build",
                   "isDefault": true
               }
           }
       ]
   }
   ```
   *(Adjust `/run/media/$USER/CIRCUITPY/` if your Linux distribution mounts USB drives under `/media/$USER/`).*

## Managing Libraries (`circup`)

Dependencies are tracked in `requirements.txt` rather than committing compiled `.mpy` files to Git.

* **Install libraries to the connected board:**
  ```bash
  circup install -r requirements.txt
  ```
* **Add a new library and update `requirements.txt`:**
  ```bash
  circup install <library_name>
  circup freeze -r > requirements.txt
  ```

## Building & Deploying

1. Edit your code inside `src/` (and add any Wi-Fi credentials or API keys to `src/settings.toml`).
2. Press **`Ctrl+Shift+B`** in VS Code to run the default build task.
3. `rsync` will mirror `src/` onto `CIRCUITPY`, `circup` will verify `requirements.txt`, and the board will automatically soft-reboot to run your updated `code.py`.

## Connecting to the REPL

1. Click the **Serial Monitor** (plug icon) in the bottom VS Code status bar.
2. Select your board's serial port (typically `/dev/ttyACM0`) and set the baud rate to **115200**.
3. Click inside the terminal panel:
   * Press **`Ctrl+C`** to interrupt running code and enter the interactive `>>>` REPL.
   * Press **`Ctrl+D`** to exit the REPL and trigger a soft-reboot.
