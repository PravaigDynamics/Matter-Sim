"""
Visualizer Module

Provides functionality to:
- Create 3D visualizations of atomic structures
- Plot forces, energies, and other properties
- Generate interactive charts
- Export visualizations
"""

from typing import Optional, List, Dict, Tuple
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from ase import Atoms
from loguru import logger


class StructureVisualizer:
    """Helper class for visualizing atomic structures and calculation results"""

    # Element colors (CPK coloring scheme)
    ELEMENT_COLORS = {
        'H': '#FFFFFF', 'He': '#D9FFFF', 'Li': '#CC80FF', 'Be': '#C2FF00',
        'B': '#FFB5B5', 'C': '#909090', 'N': '#3050F8', 'O': '#FF0D0D',
        'F': '#90E050', 'Ne': '#B3E3F5', 'Na': '#AB5CF2', 'Mg': '#8AFF00',
        'Al': '#BFA6A6', 'Si': '#F0C8A0', 'P': '#FF8000', 'S': '#FFFF30',
        'Cl': '#1FF01F', 'Ar': '#80D1E3', 'K': '#8F40D4', 'Ca': '#3DFF00',
        'Sc': '#E6E6E6', 'Ti': '#BFC2C7', 'V': '#A6A6AB', 'Cr': '#8A99C7',
        'Mn': '#9C7AC7', 'Fe': '#E06633', 'Co': '#F090A0', 'Ni': '#50D050',
        'Cu': '#C88033', 'Zn': '#7D80B0', 'Ga': '#C28F8F', 'Ge': '#668F8F',
        'As': '#BD80E3', 'Se': '#FFA100', 'Br': '#A62929', 'Kr': '#5CB8D1',
        'Ag': '#C0C0C0', 'Au': '#FFD123', 'Pt': '#D0D0E0', 'Pd': '#006985'
    }

    # Element sizes (van der Waals radii in Angstroms)
    ELEMENT_SIZES = {
        'H': 1.20, 'He': 1.40, 'Li': 1.82, 'Be': 1.53, 'B': 1.92,
        'C': 1.70, 'N': 1.55, 'O': 1.52, 'F': 1.47, 'Ne': 1.54,
        'Na': 2.27, 'Mg': 1.73, 'Al': 1.84, 'Si': 2.10, 'P': 1.80,
        'S': 1.80, 'Cl': 1.75, 'Ar': 1.88, 'K': 2.75, 'Ca': 2.31,
        'Ti': 2.15, 'V': 2.05, 'Cr': 2.05, 'Mn': 2.05, 'Fe': 2.05,
        'Co': 2.00, 'Ni': 1.63, 'Cu': 1.40, 'Zn': 1.39, 'Ga': 1.87,
        'Ge': 2.11, 'As': 1.85, 'Se': 1.90, 'Br': 1.85, 'Kr': 2.02,
        'Ag': 1.72, 'Au': 1.66, 'Pt': 1.75, 'Pd': 1.63
    }

    @staticmethod
    def plot_structure_3d(atoms: Atoms,
                         show_cell: bool = True,
                         show_bonds: bool = True,
                         bond_cutoff: float = 2.0,
                         force_vectors: Optional[np.ndarray] = None,
                         force_scale: float = 1.0,
                         height: int = 600) -> go.Figure:
        """
        Create interactive 3D visualization of atomic structure

        Args:
            atoms: ASE Atoms object
            show_cell: Whether to show unit cell
            show_bonds: Whether to show bonds
            bond_cutoff: Maximum bond length in Angstroms
            force_vectors: Optional force vectors to display
            force_scale: Scaling factor for force vectors
            height: Figure height in pixels

        Returns:
            Plotly figure object
        """
        positions = atoms.get_positions()
        symbols = atoms.get_chemical_symbols()

        # Get colors and sizes
        colors = [StructureVisualizer.ELEMENT_COLORS.get(s, '#FF1493') for s in symbols]
        sizes = [StructureVisualizer.ELEMENT_SIZES.get(s, 1.5) * 10 for s in symbols]

        # Create scatter plot for atoms
        fig = go.Figure()

        fig.add_trace(go.Scatter3d(
            x=positions[:, 0],
            y=positions[:, 1],
            z=positions[:, 2],
            mode='markers+text',
            marker=dict(
                size=sizes,
                color=colors,
                line=dict(color='black', width=1),
                opacity=0.9
            ),
            text=[f"{s}{i+1}" for i, s in enumerate(symbols)],
            textposition='top center',
            textfont=dict(size=8),
            name='Atoms',
            hovertemplate='<b>%{text}</b><br>' +
                         'x: %{x:.3f} Å<br>' +
                         'y: %{y:.3f} Å<br>' +
                         'z: %{z:.3f} Å<br>' +
                         '<extra></extra>'
        ))

        # Add bonds
        if show_bonds and len(atoms) < 500:  # Only for smaller systems
            from ase.neighborlist import neighbor_list
            try:
                i_list, j_list = neighbor_list('ij', atoms, bond_cutoff)

                for i, j in zip(i_list, j_list):
                    if i < j:  # Avoid duplicate bonds
                        fig.add_trace(go.Scatter3d(
                            x=[positions[i, 0], positions[j, 0]],
                            y=[positions[i, 1], positions[j, 1]],
                            z=[positions[i, 2], positions[j, 2]],
                            mode='lines',
                            line=dict(color='gray', width=2),
                            showlegend=False,
                            hoverinfo='skip'
                        ))
            except Exception as e:
                logger.warning(f"Could not calculate bonds: {e}")

        # Add unit cell
        if show_cell and atoms.cell is not None and np.any(atoms.pbc):
            cell = atoms.get_cell()
            # Draw cell edges
            edges = [
                [0, 0, 0], [1, 0, 0],
                [0, 0, 0], [0, 1, 0],
                [0, 0, 0], [0, 0, 1],
                [1, 1, 0], [1, 0, 0],
                [1, 1, 0], [0, 1, 0],
                [1, 0, 1], [1, 0, 0],
                [1, 0, 1], [0, 0, 1],
                [0, 1, 1], [0, 1, 0],
                [0, 1, 1], [0, 0, 1],
                [1, 1, 1], [1, 1, 0],
                [1, 1, 1], [1, 0, 1],
                [1, 1, 1], [0, 1, 1]
            ]

            for i in range(0, len(edges), 2):
                p1 = np.dot(edges[i], cell)
                p2 = np.dot(edges[i+1], cell)
                fig.add_trace(go.Scatter3d(
                    x=[p1[0], p2[0]],
                    y=[p1[1], p2[1]],
                    z=[p1[2], p2[2]],
                    mode='lines',
                    line=dict(color='blue', width=3, dash='dash'),
                    showlegend=False,
                    hoverinfo='skip'
                ))

        # Add force vectors
        if force_vectors is not None:
            for i, (pos, force) in enumerate(zip(positions, force_vectors)):
                force_mag = np.linalg.norm(force)
                if force_mag > 0.01:  # Only show significant forces
                    end_pos = pos + force * force_scale
                    fig.add_trace(go.Scatter3d(
                        x=[pos[0], end_pos[0]],
                        y=[pos[1], end_pos[1]],
                        z=[pos[2], end_pos[2]],
                        mode='lines',
                        line=dict(color='red', width=4),
                        showlegend=False,
                        name=f'Force {i+1}',
                        hovertemplate=f'Force magnitude: {force_mag:.3f} eV/Å<extra></extra>'
                    ))

        # Update layout
        fig.update_layout(
            title='Atomic Structure',
            scene=dict(
                xaxis_title='x (Å)',
                yaxis_title='y (Å)',
                zaxis_title='z (Å)',
                aspectmode='data'
            ),
            height=height,
            showlegend=True,
            hovermode='closest'
        )

        return fig

    @staticmethod
    def plot_forces(atoms: Atoms, forces: np.ndarray) -> go.Figure:
        """
        Create visualization of force magnitudes

        Args:
            atoms: ASE Atoms object
            forces: Force array (N x 3)

        Returns:
            Plotly figure object
        """
        force_mags = np.linalg.norm(forces, axis=1)
        symbols = atoms.get_chemical_symbols()

        df = pd.DataFrame({
            'Atom': [f"{s}{i+1}" for i, s in enumerate(symbols)],
            'Element': symbols,
            'Force (eV/Å)': force_mags,
            'Fx': forces[:, 0],
            'Fy': forces[:, 1],
            'Fz': forces[:, 2]
        })

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=df['Atom'],
            y=df['Force (eV/Å)'],
            marker_color=df['Force (eV/Å)'],
            marker_colorscale='Reds',
            text=df['Force (eV/Å)'].round(3),
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>' +
                         'Force: %{y:.3f} eV/Å<br>' +
                         '<extra></extra>'
        ))

        fig.update_layout(
            title='Force Magnitudes',
            xaxis_title='Atom',
            yaxis_title='Force (eV/Å)',
            height=400,
            showlegend=False
        )

        return fig

    @staticmethod
    def plot_stress_tensor(stress: np.ndarray) -> go.Figure:
        """
        Visualize stress tensor as heatmap

        Args:
            stress: Stress tensor in Voigt notation (6,) or full (3,3)

        Returns:
            Plotly figure object
        """
        if stress.shape == (6,):
            # Convert Voigt to full tensor
            stress_tensor = np.array([
                [stress[0], stress[5], stress[4]],
                [stress[5], stress[1], stress[3]],
                [stress[4], stress[3], stress[2]]
            ])
        else:
            stress_tensor = stress

        fig = go.Figure(data=go.Heatmap(
            z=stress_tensor,
            x=['x', 'y', 'z'],
            y=['x', 'y', 'z'],
            colorscale='RdBu',
            zmid=0,
            text=np.round(stress_tensor, 3),
            texttemplate='%{text}',
            textfont={"size": 14},
            colorbar=dict(title='Stress (eV/Å³)')
        ))

        fig.update_layout(
            title='Stress Tensor',
            xaxis_title='',
            yaxis_title='',
            height=400
        )

        return fig

    @staticmethod
    def plot_energy_trajectory(energies: List[float],
                              title: str = 'Energy Trajectory') -> go.Figure:
        """
        Plot energy evolution over time/steps

        Args:
            energies: List of energy values
            title: Plot title

        Returns:
            Plotly figure object
        """
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            y=energies,
            mode='lines+markers',
            line=dict(color='blue', width=2),
            marker=dict(size=6),
            name='Energy'
        ))

        fig.update_layout(
            title=title,
            xaxis_title='Step',
            yaxis_title='Energy (eV)',
            height=400,
            hovermode='x unified'
        )

        return fig

    @staticmethod
    def plot_md_analysis(temperatures: List[float],
                        energies: List[float]) -> go.Figure:
        """
        Create MD analysis plots (temperature and energy)

        Args:
            temperatures: Temperature trajectory
            energies: Energy trajectory

        Returns:
            Plotly figure object
        """
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Temperature', 'Total Energy'),
            vertical_spacing=0.15
        )

        # Temperature plot
        fig.add_trace(
            go.Scatter(
                y=temperatures,
                mode='lines',
                line=dict(color='red', width=1),
                name='Temperature'
            ),
            row=1, col=1
        )

        # Energy plot
        fig.add_trace(
            go.Scatter(
                y=energies,
                mode='lines',
                line=dict(color='blue', width=1),
                name='Energy'
            ),
            row=2, col=1
        )

        fig.update_xaxes(title_text='Step', row=2, col=1)
        fig.update_yaxes(title_text='Temperature (K)', row=1, col=1)
        fig.update_yaxes(title_text='Energy (eV)', row=2, col=1)

        fig.update_layout(
            title_text='MD Simulation Analysis',
            height=600,
            showlegend=False,
            hovermode='x unified'
        )

        return fig

    @staticmethod
    def create_atom_table(atoms: Atoms,
                         forces: Optional[np.ndarray] = None) -> pd.DataFrame:
        """
        Create a table of atomic information

        Args:
            atoms: ASE Atoms object
            forces: Optional force array

        Returns:
            Pandas DataFrame
        """
        positions = atoms.get_positions()
        symbols = atoms.get_chemical_symbols()

        data = {
            'Index': list(range(1, len(atoms) + 1)),
            'Element': symbols,
            'x (Å)': positions[:, 0],
            'y (Å)': positions[:, 1],
            'z (Å)': positions[:, 2]
        }

        if forces is not None:
            force_mags = np.linalg.norm(forces, axis=1)
            data['Fx (eV/Å)'] = forces[:, 0]
            data['Fy (eV/Å)'] = forces[:, 1]
            data['Fz (eV/Å)'] = forces[:, 2]
            data['|F| (eV/Å)'] = force_mags

        df = pd.DataFrame(data)
        return df

    @staticmethod
    def plot_batch_results(results: List[Dict],
                          property_name: str = 'energy') -> go.Figure:
        """
        Visualize results from batch calculations

        Args:
            results: List of result dictionaries
            property_name: Property to plot

        Returns:
            Plotly figure object
        """
        successful = [r for r in results if r.get('success', False)]

        if not successful:
            logger.warning("No successful calculations to plot")
            return go.Figure()

        indices = [r['structure_index'] for r in successful]
        values = [r.get(property_name, np.nan) for r in successful]

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=indices,
            y=values,
            mode='lines+markers',
            marker=dict(size=8, color='blue'),
            line=dict(width=2),
            name=property_name
        ))

        fig.update_layout(
            title=f'Batch Calculation Results: {property_name}',
            xaxis_title='Structure Index',
            yaxis_title=property_name.capitalize(),
            height=400,
            hovermode='x unified'
        )

        return fig
