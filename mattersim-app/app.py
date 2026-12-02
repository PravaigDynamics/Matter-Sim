"""
MatterSim Web Interface

A Streamlit-based web application for running atomistic simulations
using the MatterSim machine learning force field.
"""

import streamlit as st
import torch
import numpy as np
import pandas as pd
from pathlib import Path
import json
import time
from datetime import datetime
from ase.io import write

from utils import StructureBuilder, MatterSimRunner, StructureVisualizer

# Page configuration
st.set_page_config(
    page_title="MatterSim Interface",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'atoms' not in st.session_state:
    st.session_state.atoms = None
if 'results' not in st.session_state:
    st.session_state.results = None
if 'calculation_history' not in st.session_state:
    st.session_state.calculation_history = []
if 'runner' not in st.session_state:
    st.session_state.runner = None


def init_calculator(device: str):
    """Initialize MatterSim calculator"""
    if st.session_state.runner is None or st.session_state.runner.device != device:
        with st.spinner(f"Loading MatterSim calculator on {device}..."):
            st.session_state.runner = MatterSimRunner(device=device)
        st.success(f"Calculator loaded on {device}")


# ============================================================================
# SIDEBAR - Configuration and Input
# ============================================================================

with st.sidebar:
    st.title("⚙️ Configuration")

    # GPU/CPU Information
    with st.expander("🖥️ Device Information", expanded=False):
        gpu_info = MatterSimRunner.check_gpu_availability()
        if gpu_info['cuda_available']:
            st.success(f"✅ CUDA Available: {gpu_info['device_count']} GPU(s)")
            for i, dev in enumerate(gpu_info['devices']):
                st.write(f"**GPU {i}:** {dev['name']}")
                st.write(f"Memory: {dev['total_memory_gb']:.2f} GB")
        else:
            st.warning("⚠️ CUDA not available - using CPU")

    st.divider()

    # ========================================================================
    # Structure Input Section
    # ========================================================================
    st.header("📐 Structure Input")

    input_method = st.radio(
        "Input Method",
        ["Upload File", "Build Structure", "Load Example"],
        help="Choose how to input your atomic structure"
    )

    builder = StructureBuilder()

    # Upload File
    if input_method == "Upload File":
        uploaded_file = st.file_uploader(
            "Choose structure file",
            type=['xyz', 'cif', 'poscar', 'vasp', 'pdb', 'traj'],
            help="Supported formats: XYZ, CIF, POSCAR, PDB, etc."
        )

        if uploaded_file is not None:
            try:
                st.session_state.atoms = builder.load_from_uploaded_file(uploaded_file)
                st.success(f"✅ Loaded {len(st.session_state.atoms)} atoms")
            except Exception as e:
                st.error(f"Error loading file: {e}")

    # Build Structure
    elif input_method == "Build Structure":
        build_type = st.selectbox(
            "Structure Type",
            ["Bulk Crystal", "Molecule", "Surface", "Nanotube"]
        )

        if build_type == "Bulk Crystal":
            col1, col2 = st.columns(2)
            with col1:
                element = st.selectbox("Element", builder.ELEMENTS)
                crystal_type = st.selectbox("Crystal Type", list(builder.CRYSTAL_TYPES.keys()))
            with col2:
                lattice_const = st.number_input(
                    "Lattice Constant (Å)",
                    min_value=1.0,
                    max_value=10.0,
                    value=None,
                    help="Leave empty for default"
                )
                size_x = st.number_input("Repeat X", min_value=1, max_value=10, value=2)
                size_y = st.number_input("Repeat Y", min_value=1, max_value=10, value=2)
                size_z = st.number_input("Repeat Z", min_value=1, max_value=10, value=2)

            if st.button("Build Crystal"):
                try:
                    st.session_state.atoms = builder.build_bulk(
                        element, crystal_type,
                        lattice_constant=lattice_const,
                        size=(size_x, size_y, size_z)
                    )
                    st.success(f"✅ Built {crystal_type} {element} structure")
                except Exception as e:
                    st.error(f"Error: {e}")

        elif build_type == "Molecule":
            molecule_name = st.selectbox("Molecule", builder.MOLECULES)

            if st.button("Build Molecule"):
                try:
                    st.session_state.atoms = builder.build_molecule(molecule_name)
                    st.success(f"✅ Built {molecule_name} molecule")
                except Exception as e:
                    st.error(f"Error: {e}")

        elif build_type == "Surface":
            col1, col2 = st.columns(2)
            with col1:
                element = st.selectbox("Element", ['Cu', 'Au', 'Ag', 'Pt', 'Pd', 'Al', 'Ni'])
                surface_type = st.selectbox("Surface", ['111', '100', '110'])
            with col2:
                crystal_type = st.selectbox("Crystal", ['fcc', 'bcc'])
                layers = st.number_input("Layers", min_value=2, max_value=10, value=4)

            if st.button("Build Surface"):
                try:
                    st.session_state.atoms = builder.build_surface(
                        element, surface_type, crystal_type,
                        size=(2, 2, layers)
                    )
                    st.success(f"✅ Built {surface_type} surface")
                except Exception as e:
                    st.error(f"Error: {e}")

        elif build_type == "Nanotube":
            col1, col2 = st.columns(2)
            with col1:
                n = st.number_input("n", min_value=1, max_value=20, value=5)
                m = st.number_input("m", min_value=0, max_value=20, value=5)
            with col2:
                length = st.number_input("Length", min_value=1, max_value=10, value=3)

            if st.button("Build Nanotube"):
                try:
                    st.session_state.atoms = builder.build_nanotube(n, m, length)
                    st.success(f"✅ Built ({n},{m}) nanotube")
                except Exception as e:
                    st.error(f"Error: {e}")

    # Load Example
    elif input_method == "Load Example":
        example_files = list(Path("examples").glob("*")) if Path("examples").exists() else []
        if example_files:
            example_file = st.selectbox(
                "Example Structure",
                [f.name for f in example_files]
            )

            if st.button("Load Example"):
                try:
                    st.session_state.atoms = builder.load_from_file(
                        Path("examples") / example_file
                    )
                    st.success(f"✅ Loaded {example_file}")
                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.info("No example files found in examples/ directory")

    st.divider()

    # ========================================================================
    # Model Settings
    # ========================================================================
    st.header("🎯 Model Settings")

    device = st.selectbox(
        "Device",
        ["cuda" if torch.cuda.is_available() else "cpu", "cpu"],
        help="Choose computation device"
    )

    st.divider()

    # ========================================================================
    # Calculation Settings
    # ========================================================================
    st.header("🚀 Calculation")

    calc_type = st.selectbox(
        "Calculation Type",
        ["Single Point", "Optimization", "Molecular Dynamics"]
    )

    # Single Point Settings
    if calc_type == "Single Point":
        properties = st.multiselect(
            "Calculate",
            ["Energy", "Forces", "Stress"],
            default=["Energy", "Forces"],
            help="Properties to calculate"
        )

    # Optimization Settings
    elif calc_type == "Optimization":
        fmax = st.number_input(
            "Force Convergence (eV/Å)",
            min_value=0.001,
            max_value=1.0,
            value=0.05,
            step=0.001,
            format="%.3f"
        )
        max_steps = st.number_input(
            "Max Steps",
            min_value=10,
            max_value=1000,
            value=200
        )
        optimizer = st.selectbox("Optimizer", ["BFGS", "FIRE"])

    # MD Settings
    elif calc_type == "Molecular Dynamics":
        temperature = st.number_input(
            "Temperature (K)",
            min_value=1.0,
            max_value=5000.0,
            value=300.0
        )
        timestep = st.number_input(
            "Timestep (fs)",
            min_value=0.1,
            max_value=5.0,
            value=1.0,
            step=0.1
        )
        md_steps = st.number_input(
            "MD Steps",
            min_value=10,
            max_value=10000,
            value=100
        )

    st.divider()

    # ========================================================================
    # Run Calculation Button
    # ========================================================================
    run_button = st.button("🚀 Run Calculation", type="primary", use_container_width=True)

    if run_button:
        if st.session_state.atoms is None:
            st.error("⚠️ Please load or build a structure first!")
        else:
            # Validate structure
            is_valid, warnings = builder.validate_structure(st.session_state.atoms)
            if not is_valid:
                st.error("Invalid structure:")
                for w in warnings:
                    st.error(f"  • {w}")
            else:
                if warnings:
                    st.warning("Structure warnings:")
                    for w in warnings:
                        st.warning(f"  • {w}")

                # Initialize calculator
                init_calculator(device)

                # Run calculation
                try:
                    if calc_type == "Single Point":
                        with st.spinner("Running calculation..."):
                            props = [p.lower() for p in properties]
                            results = st.session_state.runner.calculate_properties(
                                st.session_state.atoms,
                                properties=props
                            )
                            st.session_state.results = results

                            # Add to history
                            st.session_state.calculation_history.append({
                                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                'type': 'Single Point',
                                'results': results
                            })

                            st.success("✅ Calculation completed!")
                            st.rerun()

                    elif calc_type == "Optimization":
                        with st.spinner("Optimizing structure..."):
                            optimized_atoms, opt_info = st.session_state.runner.optimize_structure(
                                st.session_state.atoms.copy(),
                                fmax=fmax,
                                steps=max_steps,
                                optimizer=optimizer
                            )

                            st.session_state.atoms = optimized_atoms
                            st.session_state.results = opt_info

                            # Add to history
                            st.session_state.calculation_history.append({
                                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                'type': 'Optimization',
                                'results': opt_info
                            })

                            st.success("✅ Optimization completed!")
                            st.rerun()

                    elif calc_type == "Molecular Dynamics":
                        with st.spinner("Running MD simulation..."):
                            final_atoms, md_info = st.session_state.runner.run_md(
                                st.session_state.atoms.copy(),
                                temperature=temperature,
                                timestep=timestep,
                                steps=md_steps
                            )

                            st.session_state.atoms = final_atoms
                            st.session_state.results = md_info

                            # Add to history
                            st.session_state.calculation_history.append({
                                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                'type': 'Molecular Dynamics',
                                'results': md_info
                            })

                            st.success("✅ MD simulation completed!")
                            st.rerun()

                except Exception as e:
                    st.error(f"❌ Error during calculation: {e}")


# ============================================================================
# MAIN PANEL
# ============================================================================

st.title("🔬 MatterSim Web Interface")
st.markdown("*Machine Learning Force Field for Atomistic Simulations*")

if st.session_state.atoms is None:
    st.info("👈 Please load or build a structure using the sidebar to get started.")
else:
    # Create tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Structure", "📈 Results", "📋 Details", "💾 Export"])

    # ========================================================================
    # TAB 1: Structure Visualization
    # ========================================================================
    with tab1:
        st.subheader("Atomic Structure")

        col1, col2 = st.columns([2, 1])

        with col1:
            # 3D Visualization
            visualizer = StructureVisualizer()

            show_cell = st.checkbox("Show unit cell", value=True)
            show_bonds = st.checkbox("Show bonds", value=True)

            forces = None
            if st.session_state.results and 'forces' in st.session_state.results:
                show_forces = st.checkbox("Show force vectors", value=False)
                if show_forces:
                    force_scale = st.slider("Force scale", 0.1, 5.0, 1.0, 0.1)
                    forces = st.session_state.results['forces']
                else:
                    force_scale = 1.0
            else:
                force_scale = 1.0

            fig = visualizer.plot_structure_3d(
                st.session_state.atoms,
                show_cell=show_cell,
                show_bonds=show_bonds,
                force_vectors=forces,
                force_scale=force_scale
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Structure Information
            st.markdown("### Structure Info")
            info = builder.get_structure_info(st.session_state.atoms)

            st.metric("Number of Atoms", info['num_atoms'])
            st.write("**Composition:**")
            for elem, count in info['composition'].items():
                st.write(f"  • {elem}: {count}")

            st.write(f"**Formula:** {info['formula']}")

            if info['volume'] > 0:
                st.metric("Volume", f"{info['volume']:.2f} Ų")

            # Memory estimate
            mem_estimate = MatterSimRunner.estimate_memory_usage(
                info['num_atoms'],
                st.session_state.runner.device if st.session_state.runner else 'cpu'
            )
            st.info(f"Estimated memory: ~{mem_estimate:.2f} GB")

    # ========================================================================
    # TAB 2: Results
    # ========================================================================
    with tab2:
        if st.session_state.results is None:
            st.info("No calculation results yet. Run a calculation to see results here.")
        else:
            results = st.session_state.results

            # Energy results
            if 'energy' in results:
                st.subheader("Energy")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Energy", f"{results['energy']:.6f} eV")
                with col2:
                    st.metric("Energy per Atom", f"{results['energy_per_atom']:.6f} eV")
                with col3:
                    if 'calculation_time' in results:
                        st.metric("Calc Time", f"{results['calculation_time']:.3f} s")

            # Force results
            if 'forces' in results:
                st.subheader("Forces")
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Max Force", f"{results['max_force']:.6f} eV/Å")
                with col2:
                    st.metric("Mean Force", f"{results['mean_force']:.6f} eV/Å")

                # Force visualization
                fig = visualizer.plot_forces(st.session_state.atoms, results['forces'])
                st.plotly_chart(fig, use_container_width=True)

            # Stress results
            if 'stress' in results and results['stress'] is not None:
                st.subheader("Stress")
                col1, col2 = st.columns([1, 2])
                with col1:
                    if 'pressure' in results:
                        st.metric("Pressure", f"{results['pressure']:.6f} eV/Ų")
                with col2:
                    fig = visualizer.plot_stress_tensor(results['stress'])
                    st.plotly_chart(fig, use_container_width=True)

            # Optimization results
            if 'converged' in results:
                st.subheader("Optimization")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Converged", "✅" if results['converged'] else "❌")
                with col2:
                    st.metric("Steps", results['n_steps'])
                with col3:
                    st.metric("Final Fmax", f"{results['final_fmax']:.6f} eV/Å")

            # MD results
            if 'energies' in results:
                st.subheader("Molecular Dynamics")
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Mean Temperature", f"{results['mean_temperature']:.2f} K")
                with col2:
                    st.metric("Mean Energy", f"{results['mean_energy']:.6f} eV")

                fig = visualizer.plot_md_analysis(
                    results['temperatures'],
                    results['energies']
                )
                st.plotly_chart(fig, use_container_width=True)

    # ========================================================================
    # TAB 3: Details
    # ========================================================================
    with tab3:
        st.subheader("Atomic Coordinates")

        forces = None
        if st.session_state.results and 'forces' in st.session_state.results:
            forces = st.session_state.results['forces']

        df = visualizer.create_atom_table(st.session_state.atoms, forces)
        st.dataframe(df, use_container_width=True, height=400)

        # Calculation History
        if st.session_state.calculation_history:
            st.subheader("Calculation History")
            for i, calc in enumerate(reversed(st.session_state.calculation_history)):
                with st.expander(f"{calc['timestamp']} - {calc['type']}"):
                    st.json(calc['results'], expanded=False)

    # ========================================================================
    # TAB 4: Export
    # ========================================================================
    with tab4:
        st.subheader("Export Results")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Save Structure")

            filename = st.text_input(
                "Filename",
                value=f"structure_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            )

            file_format = st.selectbox(
                "Format",
                ["xyz", "cif", "poscar", "pdb", "traj"]
            )

            if st.button("Download Structure"):
                output_path = Path("outputs") / f"{filename}.{file_format}"
                try:
                    write(str(output_path), st.session_state.atoms, format=file_format)
                    st.success(f"✅ Saved to {output_path}")

                    # Provide download button
                    with open(output_path, 'rb') as f:
                        st.download_button(
                            label="💾 Download File",
                            data=f,
                            file_name=f"{filename}.{file_format}",
                            mime="application/octet-stream"
                        )
                except Exception as e:
                    st.error(f"Error saving structure: {e}")

        with col2:
            st.markdown("### Save Results")

            if st.session_state.results:
                results_filename = st.text_input(
                    "Results filename",
                    value=f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                )

                if st.button("Download Results"):
                    # Convert numpy arrays to lists for JSON serialization
                    results_json = {}
                    for key, value in st.session_state.results.items():
                        if isinstance(value, np.ndarray):
                            results_json[key] = value.tolist()
                        else:
                            results_json[key] = value

                    json_str = json.dumps(results_json, indent=2)

                    st.download_button(
                        label="💾 Download JSON",
                        data=json_str,
                        file_name=results_filename,
                        mime="application/json"
                    )
            else:
                st.info("No results to export. Run a calculation first.")

# Footer
st.divider()
st.markdown(
    """
    <div style='text-align: center; color: gray;'>
    Built with MatterSim | Powered by Streamlit |
    <a href='https://github.com/microsoft/mattersim' target='_blank'>GitHub</a>
    </div>
    """,
    unsafe_allow_html=True
)
