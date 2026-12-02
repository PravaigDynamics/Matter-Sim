"""
Structure Builder Module

Provides functionality to:
- Load structures from various file formats
- Build common crystal structures
- Create molecules from templates
- Validate and manipulate atomic structures
"""

import tempfile
from pathlib import Path
from typing import Optional, Union, List, Tuple
import numpy as np
from ase import Atoms
from ase.io import read, write
from ase.build import bulk, molecule, surface, nanotube
from ase.lattice.cubic import FaceCenteredCubic, BodyCenteredCubic, SimpleCubic
from loguru import logger


class StructureBuilder:
    """Helper class for building and loading atomic structures"""

    # Common crystal structures
    CRYSTAL_TYPES = {
        'fcc': 'Face-Centered Cubic',
        'bcc': 'Body-Centered Cubic',
        'sc': 'Simple Cubic',
        'diamond': 'Diamond',
        'hcp': 'Hexagonal Close-Packed',
        'rocksalt': 'Rock Salt',
        'cesiumchloride': 'Cesium Chloride',
        'fluorite': 'Fluorite',
        'zincblende': 'Zinc Blende',
        'wurtzite': 'Wurtzite'
    }

    # Common molecules
    MOLECULES = [
        'H2O', 'H2', 'N2', 'O2', 'CO', 'CO2', 'CH4', 'NH3',
        'C2H6', 'C2H4', 'C2H2', 'benzene', 'ethanol', 'methanol'
    ]

    # Common elements for bulk structures
    ELEMENTS = [
        'H', 'He', 'Li', 'Be', 'B', 'C', 'N', 'O', 'F', 'Ne',
        'Na', 'Mg', 'Al', 'Si', 'P', 'S', 'Cl', 'Ar',
        'K', 'Ca', 'Sc', 'Ti', 'V', 'Cr', 'Mn', 'Fe', 'Co', 'Ni', 'Cu', 'Zn',
        'Ga', 'Ge', 'As', 'Se', 'Br', 'Kr',
        'Ag', 'Au', 'Pt', 'Pd'
    ]

    @staticmethod
    def load_from_file(file_path: Union[str, Path]) -> Atoms:
        """
        Load atomic structure from file

        Args:
            file_path: Path to structure file (CIF, XYZ, POSCAR, PDB, etc.)

        Returns:
            ASE Atoms object
        """
        try:
            atoms = read(str(file_path))
            logger.info(f"Loaded structure from {file_path}: {len(atoms)} atoms")
            return atoms
        except Exception as e:
            logger.error(f"Error loading structure from {file_path}: {e}")
            raise

    @staticmethod
    def load_from_uploaded_file(uploaded_file) -> Atoms:
        """
        Load structure from Streamlit uploaded file

        Args:
            uploaded_file: Streamlit UploadedFile object

        Returns:
            ASE Atoms object
        """
        try:
            # Create temporary file with the correct extension
            suffix = Path(uploaded_file.name).suffix
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_path = tmp_file.name

            # Load the structure
            atoms = read(tmp_path)
            logger.info(f"Loaded uploaded structure: {len(atoms)} atoms")

            # Clean up temp file
            Path(tmp_path).unlink()

            return atoms
        except Exception as e:
            logger.error(f"Error loading uploaded structure: {e}")
            raise

    @staticmethod
    def build_bulk(element: str,
                   crystal_type: str,
                   lattice_constant: Optional[float] = None,
                   size: Tuple[int, int, int] = (1, 1, 1)) -> Atoms:
        """
        Build a bulk crystal structure

        Args:
            element: Chemical symbol (e.g., 'Si', 'Au')
            crystal_type: Type of crystal structure
            lattice_constant: Lattice constant in Angstroms (optional)
            size: Supercell size (nx, ny, nz)

        Returns:
            ASE Atoms object
        """
        try:
            if lattice_constant:
                atoms = bulk(element, crystal_type, a=lattice_constant)
            else:
                atoms = bulk(element, crystal_type)

            # Create supercell if requested
            if size != (1, 1, 1):
                atoms = atoms.repeat(size)

            logger.info(f"Built {crystal_type} structure of {element}: {len(atoms)} atoms")
            return atoms
        except Exception as e:
            logger.error(f"Error building bulk structure: {e}")
            raise

    @staticmethod
    def build_molecule(name: str) -> Atoms:
        """
        Build a molecule from ASE's database

        Args:
            name: Molecule name (e.g., 'H2O', 'CH4', 'benzene')

        Returns:
            ASE Atoms object
        """
        try:
            atoms = molecule(name)
            # Center the molecule in a box
            atoms.center(vacuum=10.0)
            logger.info(f"Built molecule {name}: {len(atoms)} atoms")
            return atoms
        except Exception as e:
            logger.error(f"Error building molecule: {e}")
            raise

    @staticmethod
    def build_surface(element: str,
                     surface_type: str,
                     crystal_type: str = 'fcc',
                     size: Tuple[int, int, int] = (1, 1, 4),
                     vacuum: float = 10.0) -> Atoms:
        """
        Build a surface structure

        Args:
            element: Chemical symbol
            surface_type: Miller indices as string (e.g., '111', '100')
            crystal_type: Crystal structure type
            size: Supercell size (nx, ny, layers)
            vacuum: Vacuum space above surface in Angstroms

        Returns:
            ASE Atoms object
        """
        try:
            indices = tuple(int(i) for i in surface_type)
            atoms = surface(element, indices, size[2], crystal_type)
            atoms = atoms.repeat((size[0], size[1], 1))
            atoms.center(vacuum=vacuum, axis=2)
            logger.info(f"Built {surface_type} surface of {element}: {len(atoms)} atoms")
            return atoms
        except Exception as e:
            logger.error(f"Error building surface: {e}")
            raise

    @staticmethod
    def build_nanotube(n: int, m: int, length: int = 1,
                       bond_length: float = 1.42, symbol: str = 'C') -> Atoms:
        """
        Build a carbon nanotube

        Args:
            n, m: Chiral indices
            length: Length in unit cells
            bond_length: C-C bond length in Angstroms
            symbol: Element symbol (default 'C')

        Returns:
            ASE Atoms object
        """
        try:
            atoms = nanotube(n, m, length=length, bond=bond_length, symbol=symbol)
            atoms.center(vacuum=10.0)
            logger.info(f"Built ({n},{m}) nanotube: {len(atoms)} atoms")
            return atoms
        except Exception as e:
            logger.error(f"Error building nanotube: {e}")
            raise

    @staticmethod
    def build_custom(symbols: List[str],
                    positions: np.ndarray,
                    cell: Optional[np.ndarray] = None,
                    pbc: Union[bool, List[bool]] = False) -> Atoms:
        """
        Build a custom structure from atomic symbols and positions

        Args:
            symbols: List of atomic symbols
            positions: Nx3 array of atomic positions
            cell: 3x3 cell vectors (optional)
            pbc: Periodic boundary conditions

        Returns:
            ASE Atoms object
        """
        try:
            atoms = Atoms(symbols=symbols, positions=positions, cell=cell, pbc=pbc)
            logger.info(f"Built custom structure: {len(atoms)} atoms")
            return atoms
        except Exception as e:
            logger.error(f"Error building custom structure: {e}")
            raise

    @staticmethod
    def validate_structure(atoms: Atoms,
                          min_distance: float = 0.5,
                          max_atoms: int = 10000) -> Tuple[bool, List[str]]:
        """
        Validate atomic structure

        Args:
            atoms: ASE Atoms object
            min_distance: Minimum allowed interatomic distance in Angstroms
            max_atoms: Maximum number of atoms allowed

        Returns:
            Tuple of (is_valid, list_of_warnings)
        """
        warnings = []

        # Check number of atoms
        if len(atoms) == 0:
            warnings.append("Structure has no atoms")
            return False, warnings

        if len(atoms) > max_atoms:
            warnings.append(f"Structure has {len(atoms)} atoms (max: {max_atoms})")
            return False, warnings

        # Check for overlapping atoms
        try:
            from ase.geometry import get_distances
            distances = atoms.get_all_distances()
            np.fill_diagonal(distances, np.inf)
            min_dist = np.min(distances)

            if min_dist < min_distance:
                warnings.append(f"Warning: Atoms too close (min distance: {min_dist:.3f} Å)")
        except Exception as e:
            warnings.append(f"Could not check distances: {e}")

        # Check for valid positions
        if np.any(np.isnan(atoms.positions)) or np.any(np.isinf(atoms.positions)):
            warnings.append("Structure contains invalid positions (NaN or Inf)")
            return False, warnings

        is_valid = len([w for w in warnings if not w.startswith("Warning:")]) == 0
        return is_valid, warnings

    @staticmethod
    def save_structure(atoms: Atoms,
                      file_path: Union[str, Path],
                      format: Optional[str] = None) -> None:
        """
        Save atomic structure to file

        Args:
            atoms: ASE Atoms object
            file_path: Output file path
            format: File format (optional, inferred from extension if not provided)
        """
        try:
            write(str(file_path), atoms, format=format)
            logger.info(f"Saved structure to {file_path}")
        except Exception as e:
            logger.error(f"Error saving structure: {e}")
            raise

    @staticmethod
    def get_structure_info(atoms: Atoms) -> dict:
        """
        Get comprehensive information about the structure

        Args:
            atoms: ASE Atoms object

        Returns:
            Dictionary with structure information
        """
        from collections import Counter

        composition = Counter(atoms.get_chemical_symbols())

        # Check if structure has a proper unit cell (rank 3)
        has_cell = atoms.cell is not None and atoms.cell.rank == 3

        info = {
            'num_atoms': len(atoms),
            'composition': dict(composition),
            'formula': atoms.get_chemical_formula(),
            'cell': atoms.get_cell().tolist() if atoms.cell is not None else None,
            'pbc': atoms.pbc.tolist(),
            'volume': atoms.get_volume() if has_cell else 0.0,
            'center_of_mass': atoms.get_center_of_mass().tolist(),
        }

        return info
