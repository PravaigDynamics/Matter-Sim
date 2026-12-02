# MatterSim Web Interface

A user-friendly web application for running atomistic simulations using the **MatterSim** machine learning force field. Built with Streamlit, this interface provides an accessible way to perform molecular dynamics, structure optimization, and property calculations without writing code.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-green.svg)

## Features

- **Interactive 3D Visualization**: View and manipulate atomic structures in your browser
- **Multiple Input Methods**: Upload files, build structures, or load examples
- **Comprehensive Calculations**:
  - Single-point energy and force calculations
  - Structure optimization (BFGS, FIRE)
  - Molecular dynamics simulations
- **Real-time Results**: Interactive plots and analysis
- **Export Functionality**: Save structures and results in various formats
- **GPU Support**: Accelerate calculations with CUDA-enabled GPUs

## Quick Start

### Prerequisites

- Python 3.10 or higher
- pip package manager
- (Optional) CUDA-capable GPU with 8GB+ VRAM

### Installation

1. **Clone this repository** (if not already done):
   ```bash
   cd mattersim-app
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   # Using venv
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate

   # OR using conda
   conda create -n mattersim python=3.10 -y
   conda activate mattersim
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

   This will install:
   - MatterSim force field
   - Streamlit web framework
   - ASE (Atomic Simulation Environment)
   - Visualization libraries (Plotly, py3Dmol)
   - Scientific computing tools (NumPy, SciPy)

### Running the Application

1. **Start the Streamlit server**:
   ```bash
   streamlit run app.py
   ```

2. **Open your browser** and navigate to:
   ```
   http://localhost:8501
   ```

3. **Start simulating!** Load a structure and run your first calculation.

## Usage Guide

### 1. Loading Structures

#### Upload a File
- Supported formats: XYZ, CIF, POSCAR, PDB, TRAJ
- Click "Browse files" in the sidebar
- Select your structure file

#### Build a Structure
- **Bulk Crystal**: Create common crystal structures (FCC, BCC, Diamond, etc.)
  - Choose element and crystal type
  - Specify lattice constant (optional)
  - Set supercell size

- **Molecule**: Build from ASE's molecular database
  - Select from common molecules (H2O, CH4, benzene, etc.)

- **Surface**: Generate surface slabs
  - Choose element, Miller indices, and number of layers

- **Nanotube**: Create carbon nanotubes
  - Specify chiral indices (n, m)

#### Load Examples
- Pre-built example structures in the `examples/` directory
- Includes water, silicon, graphene, and methane

### 2. Configuring Calculations

#### Device Selection
- **CPU**: Works on any system, slower for large structures
- **CUDA**: Requires NVIDIA GPU, much faster for larger systems

#### Calculation Types

##### Single Point
Calculate properties for the current structure:
- Energy (total and per atom)
- Forces on each atom
- Stress tensor (for periodic systems)

##### Optimization
Find the minimum energy structure:
- Set force convergence criterion (fmax)
- Choose optimizer (BFGS or FIRE)
- Specify maximum steps

##### Molecular Dynamics
Run MD simulation:
- Set temperature (K)
- Choose timestep (fs)
- Specify number of steps

### 3. Viewing Results

#### Structure Tab
- Interactive 3D visualization
- Toggle cell and bonds display
- View force vectors (if calculated)
- Structure information panel

#### Results Tab
- Energy metrics
- Force analysis with bar charts
- Stress tensor heatmap
- Optimization convergence info
- MD trajectory analysis

#### Details Tab
- Atomic coordinates table
- Force components (if available)
- Calculation history

#### Export Tab
- Download structures in various formats
- Export results as JSON
- Save calculation data

## Project Structure

```
mattersim-app/
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── utils/
│   ├── __init__.py          # Package initialization
│   ├── structure_builder.py # Structure loading and building
│   ├── calculator.py        # MatterSim calculations
│   └── visualizer.py        # Visualization utilities
├── examples/
│   ├── water.xyz            # Water molecule
│   ├── silicon.cif          # Silicon crystal
│   ├── graphene.xyz         # Graphene sheet
│   ├── methane.xyz          # Methane molecule
│   └── example_inputs.json  # Example configurations
└── outputs/                 # Saved calculations
```

## API Documentation

### StructureBuilder

Load and create atomic structures:

```python
from utils import StructureBuilder

builder = StructureBuilder()

# Load from file
atoms = builder.load_from_file("structure.xyz")

# Build bulk crystal
atoms = builder.build_bulk('Si', 'diamond', lattice_constant=5.43, size=(2,2,2))

# Build molecule
atoms = builder.build_molecule('H2O')

# Validate structure
is_valid, warnings = builder.validate_structure(atoms)
```

### MatterSimRunner

Run MatterSim calculations:

```python
from utils import MatterSimRunner

runner = MatterSimRunner(device='cuda')

# Single point calculation
results = runner.calculate_properties(atoms, properties=['energy', 'forces', 'stress'])

# Optimize structure
optimized_atoms, info = runner.optimize_structure(atoms, fmax=0.05, steps=200)

# Run MD
final_atoms, md_info = runner.run_md(atoms, temperature=300, timestep=1.0, steps=100)
```

### StructureVisualizer

Create visualizations:

```python
from utils import StructureVisualizer

visualizer = StructureVisualizer()

# 3D structure plot
fig = visualizer.plot_structure_3d(atoms, show_cell=True, show_bonds=True)

# Force visualization
fig = visualizer.plot_forces(atoms, forces)

# Stress tensor heatmap
fig = visualizer.plot_stress_tensor(stress)
```

## Examples

### Example 1: Water Molecule Energy

```python
from ase.io import read
from utils import MatterSimRunner

# Load water molecule
atoms = read('examples/water.xyz')

# Calculate energy
runner = MatterSimRunner(device='cpu')
results = runner.calculate_properties(atoms, properties=['energy', 'forces'])

print(f"Energy: {results['energy']:.6f} eV")
print(f"Max force: {results['max_force']:.6f} eV/Å")
```

### Example 2: Silicon Optimization

```python
from ase.build import bulk
from utils import MatterSimRunner

# Build silicon structure
atoms = bulk('Si', 'diamond', a=5.43)

# Optimize
runner = MatterSimRunner(device='cuda')
optimized, info = runner.optimize_structure(atoms, fmax=0.01)

print(f"Converged: {info['converged']}")
print(f"Final energy: {info['final_energy']:.6f} eV")
```

## Troubleshooting

### Common Issues

#### 1. CUDA Out of Memory
**Error**: `RuntimeError: CUDA out of memory`

**Solution**:
- Reduce structure size
- Use CPU instead of GPU
- Close other GPU-intensive applications

#### 2. Module Import Errors
**Error**: `ModuleNotFoundError: No module named 'mattersim'`

**Solution**:
```bash
cd ../mattersim
pip install -e .
```

#### 3. Streamlit Connection Issues
**Error**: `Cannot connect to Streamlit server`

**Solution**:
- Check if port 8501 is available
- Try a different port: `streamlit run app.py --server.port 8502`
- Disable firewall temporarily

#### 4. ASE File Reading Errors
**Error**: `Could not read file format`

**Solution**:
- Verify file format is supported
- Check file is not corrupted
- Try converting to XYZ format first

### Performance Tips

1. **GPU Usage**:
   - Enable CUDA for structures with >100 atoms
   - Monitor GPU memory with `nvidia-smi`

2. **Large Structures**:
   - Disable bond visualization for >500 atoms
   - Use smaller supercells for initial tests
   - Increase force convergence threshold for faster optimization

3. **MD Simulations**:
   - Start with small timesteps (0.5-1.0 fs)
   - Use fewer steps for initial equilibration
   - Save trajectories selectively

## System Requirements

### Minimum
- OS: Windows 10, macOS 10.14, Ubuntu 18.04
- RAM: 8 GB
- Python: 3.10+
- Storage: 5 GB

### Recommended
- OS: Windows 11, macOS 12+, Ubuntu 20.04+
- RAM: 16 GB
- GPU: NVIDIA RTX 3060 or better (8GB+ VRAM)
- Python: 3.10+
- Storage: 10 GB

## Limitations

- Maximum structure size: 10,000 atoms (configurable)
- No parallel batch processing (sequential only)
- Limited to MatterSim force field
- No advanced MD features (NVT, NPT ensembles)

## Future Enhancements

- [ ] User authentication and session management
- [ ] Database integration for calculation history
- [ ] Batch processing with job queue
- [ ] Advanced MD ensembles (NVT, NPT)
- [ ] Phonon calculations
- [ ] Band structure visualization
- [ ] Jupyter notebook export
- [ ] Docker containerization
- [ ] Cloud deployment support

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License. See LICENSE file for details.

## Acknowledgments

- **MatterSim**: Microsoft Research's machine learning force field
- **ASE**: Atomic Simulation Environment developers
- **Streamlit**: Amazing web framework for data apps
- **Plotly**: Interactive visualization library

## Citation

If you use this tool in your research, please cite:

```bibtex
@software{mattersim_web_interface,
  title = {MatterSim Web Interface},
  year = {2024},
  author = {Your Name},
  url = {https://github.com/yourusername/mattersim-app}
}
```

And the original MatterSim paper:
```bibtex
@article{mattersim2024,
  title={MatterSim: A Deep Learning Atomistic Model Across Elements, Temperatures and Pressures},
  author={Microsoft Research},
  journal={arXiv preprint},
  year={2024}
}
```

## Support

- **Issues**: [GitHub Issues](https://github.com/microsoft/mattersim/issues)
- **Discussions**: [GitHub Discussions](https://github.com/microsoft/mattersim/discussions)
- **Documentation**: [MatterSim Docs](https://github.com/microsoft/mattersim)

## Version History

### v1.0.0 (Current)
- Initial release
- Single point, optimization, and MD calculations
- Interactive 3D visualization
- Structure building tools
- Export functionality

---

**Happy Simulating!** 🔬✨
