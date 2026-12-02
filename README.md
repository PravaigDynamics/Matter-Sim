# Matter-Sim

A web interface (Streamlit) for running atomistic simulations with **MatterSim**, Microsoft's machine-learning force field. You can load or build a structure, compute energy, forces and stress, relax the structure, and run molecular dynamics from the browser without writing code.

## Repository layout

```
Matter-Sim/
├── mattersim/            # MatterSim library source (from microsoft/mattersim), installed in editable mode
│   ├── src/mattersim/    # Force-field code
│   └── pretrained_models/  # Put model checkpoints here (.pth files are NOT committed, see "Models")
├── mattersim-app/        # Streamlit web app
│   ├── app.py            # Entry point
│   ├── utils/            # calculator.py, structure_builder.py, visualizer.py
│   ├── examples/         # water.xyz, methane.xyz, graphene.xyz, silicon.cif
│   ├── outputs/          # Exported results
│   ├── requirements.txt      # GPU / default install
│   └── requirements-cpu.txt  # CPU-only install
├── deployment/           # Linux server setup: systemd service, nginx, Streamlit config
├── deploy.sh / deploy.ps1 / *.bat   # Helper scripts for deploying to a server
└── DEPLOYMENT-GUIDE.md   # Full server deployment walkthrough
```

## Requirements

- Python 3.10 or newer (3.10 recommended)
- Git
- About 3 GB free disk space for PyTorch and dependencies
- Optional: an NVIDIA GPU with CUDA for faster calculations

## Running it locally

### 1. Clone

```bash
git clone https://github.com/PravaigDynamics/Matter-Sim.git
cd Matter-Sim
```

### 2. Create a virtual environment

```bash
# venv
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# or conda
conda create -n mattersim python=3.10 -y
conda activate mattersim
```

### 3. Install PyTorch

Pick one:

```bash
# CPU only
pip install torch --index-url https://download.pytorch.org/whl/cpu

# NVIDIA GPU (CUDA 12.1 example; see pytorch.org for other versions)
pip install torch --index-url https://download.pytorch.org/whl/cu121
```

### 4. Install MatterSim and the app

Run this from inside `mattersim-app/`, because the requirements file installs the library from `../mattersim`:

```bash
cd mattersim-app
pip install -r requirements.txt        # GPU / default
# or
pip install -r requirements-cpu.txt    # CPU-only
```

### 5. Add the models

See the [Models](#models) section below.

### 6. Start the app

```bash
streamlit run app.py
```

Open http://localhost:8501 in your browser.

To make it reachable from other machines on your network:

```bash
streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

## Models

The checkpoints are not stored in this repository because of their size (about 105 MB in total).

| Model | File | Size | Notes |
|---|---|---|---|
| MatterSim v1.0.0 1M | `mattersim-v1.0.0-1M.pth` | ~18 MB | Default. Fast, good for most uses |
| MatterSim v1.0.0 5M | `mattersim-v1.0.0-5M.pth` | ~87 MB | More accurate, slower, needs more memory |

**Option A: automatic download (simplest).** The first time a calculation runs, MatterSim downloads the default checkpoint and caches it in `~/.local/mattersim/pretrained_models/`. You need internet access the first time.

**Option B: manual download** (servers without internet, or to pick a model). Download the files from the official MatterSim repository:

- https://github.com/microsoft/mattersim/tree/main/pretrained_models

Then put them in `mattersim/pretrained_models/` in this repo, or in `~/.local/mattersim/pretrained_models/`:

```bash
mkdir -p mattersim/pretrained_models
# copy mattersim-v1.0.0-1M.pth and/or mattersim-v1.0.0-5M.pth here
```

To load a model from Python yourself:

```python
from mattersim.forcefield import MatterSimCalculator
calc = MatterSimCalculator(load_path="mattersim-v1-1M.pth", device="cpu")   # or "cuda"
# or a local file:
calc = MatterSimCalculator(load_path="mattersim/pretrained_models/mattersim-v1.0.0-5M.pth", device="cuda")
```

## Using the app

1. **Load a structure** from the sidebar:
   - Upload a file (XYZ, CIF, POSCAR, PDB, TRAJ)
   - Build one: bulk crystal (FCC, BCC, diamond and others), molecule, surface slab, or nanotube
   - Load an example from `examples/`
2. **Choose a device**: CPU or CUDA.
3. **Choose a calculation**:
   - **Single point**: total and per-atom energy, forces, and stress (periodic systems)
   - **Optimization**: BFGS or FIRE, with a force threshold (`fmax`) and maximum steps
   - **Molecular dynamics**: temperature (K), timestep (fs), number of steps
4. **View the results** in the tabs:
   - Structure: 3D view, with optional force vectors
   - Results: energy, force plots, stress heatmap, convergence and MD plots
   - Details: coordinates, forces, calculation history
   - Export: download structures and results as JSON

## Deploying to a Linux server

`deployment/` and `DEPLOYMENT-GUIDE.md` cover running the app as a systemd service behind nginx. Short version, on an Ubuntu server:

```bash
git clone https://github.com/PravaigDynamics/Matter-Sim.git ~/mattersim-deployment
cd ~/mattersim-deployment
bash deployment/server-setup.sh          # installs system packages, venv, dependencies
sudo cp deployment/mattersim.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now mattersim
sudo ufw allow 8501/tcp
```

The app is then available at `http://<server-ip>:8501`.

> **Credentials:** the helper scripts (`deploy*.sh/.ps1/.bat`, `start-service.bat`, `deployment/server-setup-auto.sh` and others) contain the placeholder `<YOUR_SERVER_PASSWORD>`. Replace it locally and do not commit real passwords. Setting up SSH key authentication is better.

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: mattersim` | Run `pip install -e ../mattersim` from inside `mattersim-app/` |
| Model download fails | Download the `.pth` file by hand (see Models) |
| `CUDA out of memory` | Switch to CPU, use the 1M model, or use a smaller structure |
| Port 8501 is already in use | `streamlit run app.py --server.port 8502` |
| `openbabel-wheel` fails to install | Remove it from requirements; it is only needed for some file formats |

## Credits and license

- MatterSim: Microsoft Research, MIT License (see `mattersim/LICENSE.txt`). Paper: *MatterSim: A Deep Learning Atomistic Model Across Elements, Temperatures and Pressures* (arXiv:2405.04967).
- Web interface and deployment tooling: Pravaig Dynamics.
