# FluxGen

A local Windows desktop app for generating identity-consistent images using [ComfyUI](https://github.com/comfyanonymous/ComfyUI) and Flux-based workflows.

FluxGen provides a Streamlit UI where you create subject profiles, attach reference photos, choose scene presets, and generate images — all routed through your locally running ComfyUI instance.

---

## What FluxGen Does

- **Profile Management** — Create named profiles and upload up to 5 reference images per profile
- **Scene Generation** — Pick a scene preset, add custom clothing/mood/lighting/camera details, and generate images
- **Gallery** — Browse all previously generated outputs
- **Generation Jobs** — Review saved prompt tests and job history
- **System Settings** — Configure your ComfyUI URL, workflow path, and node IDs from inside the app

---

## Requirements

- Windows 10 or 11
- Python 3.8 or higher — [Download](https://www.python.org/) (check "Add Python to PATH" during install)
- A locally running [ComfyUI](https://github.com/comfyanonymous/ComfyUI) instance
- A Flux-compatible ComfyUI workflow exported as API-format JSON

---

## Installation

### 1. Clone the repo

```bat
git clone https://github.com/YOUR_USERNAME/FluxGen.git
cd FluxGen
```

### 2. Run setup

Double-click `setup_windows.bat` or run it from a terminal:

```bat
setup_windows.bat
```

This will:
- Create a `.venv` virtual environment
- Install all dependencies from `requirements.txt`
- Create the required folders: `profiles/`, `outputs/`, `workflows/`, `logs/`
- Create a default `config.json` if one doesn't exist

---

## Adding Your ComfyUI Workflow

1. Open ComfyUI in your browser
2. Load your Flux workflow
3. Click **Save (API Format)** to export it as JSON
4. Place the file here:

```
FluxGen/
└── workflows/
    └── your_workflow.json
```

5. Open `config.json` and set `workflow_path` to match:

```json
{
  "workflow_path": "workflows/your_workflow.json"
}
```

> **Note:** `workflows/*.json` files are excluded from Git. They stay local only.

---

## Starting ComfyUI

Before running FluxGen, make sure ComfyUI is running and listening on its API port:

```bat
python main.py --listen 0.0.0.0
```

By default FluxGen expects ComfyUI at `http://127.0.0.1:8188`. You can change this in `config.json` or in the app's System Settings page.

---

## Running the Diagnostics

After setup and before first use, run the diagnostics to confirm everything is wired up correctly:

```bat
check_setup.bat
```

This checks:
- Python version (3.8+)
- Required packages installed
- Required folders exist
- `config.json` is valid
- Workflow JSON file is found
- ComfyUI server is reachable
- Node IDs are configured

---

## Running the App

```bat
run_app.bat
```

The Streamlit app will open automatically in your browser at:

```
http://localhost:8501
```

To stop the app, press `Ctrl+C` in the terminal.

---

## Configuring Node IDs

FluxGen needs to know which nodes in your ComfyUI workflow handle the prompt, reference image, and output. You can find node IDs by opening your workflow in ComfyUI and inspecting each node.

Set them in one of two ways:

**Option A — In the app:**
Go to **System Settings** → enter the three node IDs → click **Save Configuration**

**Option B — In config.json directly:**

```json
{
  "comfy_url": "http://127.0.0.1:8188",
  "workflow_path": "workflows/your_workflow.json",
  "output_folder": "outputs",
  "batch_size": 1,
  "positive_prompt_node_id": "6",
  "reference_image_node_id": "4",
  "save_image_node_id": "8"
}
```

| Field | What it maps to in ComfyUI |
|---|---|
| `positive_prompt_node_id` | CLIPTextEncode (positive prompt) node |
| `reference_image_node_id` | LoadImage node (reference photo input) |
| `save_image_node_id` | SaveImage node (output) |

---

## Project Structure

```
FluxGen/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── config.json             # Local config (safe defaults; not committed if private)
├── config.example.json     # Example config for reference
├── check_setup.py          # Diagnostic script
├── setup_windows.bat       # One-click environment setup
├── run_app.bat             # One-click app launcher
├── check_setup.bat         # One-click diagnostics runner
├── modules/
│   ├── comfy_client.py     # ComfyUI API communication
│   ├── gallery.py          # Output gallery logic
│   ├── profiles.py         # Profile management
│   ├── prompts.py          # Scene presets and prompt builder
│   └── storage.py          # Config and job persistence
├── profiles/               # User profiles and reference images (git ignored)
├── outputs/                # Generated images (git ignored)
├── workflows/              # ComfyUI workflow JSON files (git ignored)
└── logs/                   # Log files (git ignored)
```

---

## What Git Ignores

The following are excluded from version control:

| Path | Reason |
|---|---|
| `.venv/` | Virtual environment |
| `__pycache__/` | Python bytecode |
| `profiles/` | User reference photos and profile data |
| `outputs/` | Generated images |
| `logs/` | Runtime logs |
| `workflows/*.json` | Your personal ComfyUI workflow files |

---

## Dependencies

- [Streamlit](https://streamlit.io/) — UI framework
- [Pillow](https://python-pillow.org/) — Image handling
- [Requests](https://requests.readthedocs.io/) — ComfyUI API calls
