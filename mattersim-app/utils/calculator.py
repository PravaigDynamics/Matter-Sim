"""
Calculator Module

Provides functionality to:
- Run MatterSim calculations
- Perform structure optimization
- Handle errors and timeouts
- Track calculation progress
"""

import time
from typing import Dict, Optional, Tuple, List
import numpy as np
from ase import Atoms
from ase.optimize import BFGS, FIRE
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution
from ase.md.verlet import VelocityVerlet
from ase import units
from loguru import logger
import torch


class MatterSimRunner:
    """Wrapper class for running MatterSim calculations"""

    def __init__(self, device: str = 'cpu', model_path: Optional[str] = None):
        """
        Initialize MatterSim calculator

        Args:
            device: Device to run on ('cpu' or 'cuda')
            model_path: Path to model checkpoint (optional)
        """
        self.device = device
        self.model_path = model_path
        self._calculator = None

        logger.info(f"Initialized MatterSimRunner on device: {device}")

    def _get_calculator(self):
        """Lazy load the MatterSim calculator"""
        if self._calculator is None:
            try:
                from mattersim.forcefield import MatterSimCalculator

                if self.model_path:
                    self._calculator = MatterSimCalculator(
                        load_path=self.model_path,
                        device=self.device
                    )
                else:
                    self._calculator = MatterSimCalculator(device=self.device)

                logger.info("MatterSim calculator loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load MatterSim calculator: {e}")
                raise

        return self._calculator

    def calculate_properties(self,
                            atoms: Atoms,
                            properties: List[str] = None) -> Dict:
        """
        Calculate properties for a given structure

        Args:
            atoms: ASE Atoms object
            properties: List of properties to calculate
                       (default: ['energy', 'forces', 'stress'])

        Returns:
            Dictionary with calculated properties
        """
        if properties is None:
            properties = ['energy', 'forces', 'stress']

        try:
            start_time = time.time()

            # Set calculator
            calc = self._get_calculator()
            atoms.calc = calc

            results = {}

            # Calculate energy
            if 'energy' in properties:
                energy = atoms.get_potential_energy()
                results['energy'] = float(energy)
                results['energy_per_atom'] = float(energy / len(atoms))
                logger.info(f"Energy: {energy:.6f} eV")

            # Calculate forces
            if 'forces' in properties:
                forces = atoms.get_forces()
                results['forces'] = forces
                results['max_force'] = float(np.max(np.linalg.norm(forces, axis=1)))
                results['mean_force'] = float(np.mean(np.linalg.norm(forces, axis=1)))
                logger.info(f"Max force: {results['max_force']:.6f} eV/Å")

            # Calculate stress (only for periodic systems)
            if 'stress' in properties and np.any(atoms.pbc):
                try:
                    stress = atoms.get_stress(voigt=True)
                    results['stress'] = stress
                    results['pressure'] = float(-np.mean(stress[:3]))  # Hydrostatic pressure
                    logger.info(f"Pressure: {results['pressure']:.6f} eV/Å³")
                except Exception as e:
                    logger.warning(f"Could not calculate stress: {e}")
                    results['stress'] = None
                    results['pressure'] = None

            calc_time = time.time() - start_time
            results['calculation_time'] = calc_time
            results['atoms_per_second'] = len(atoms) / calc_time

            logger.info(f"Calculation completed in {calc_time:.3f} seconds")

            return results

        except Exception as e:
            logger.error(f"Error during calculation: {e}")
            raise

    def optimize_structure(self,
                          atoms: Atoms,
                          fmax: float = 0.05,
                          steps: int = 500,
                          optimizer: str = 'BFGS',
                          trajectory: Optional[str] = None) -> Tuple[Atoms, Dict]:
        """
        Optimize atomic structure

        Args:
            atoms: ASE Atoms object
            fmax: Force convergence criterion (eV/Å)
            steps: Maximum number of optimization steps
            optimizer: Optimizer to use ('BFGS' or 'FIRE')
            trajectory: Path to save trajectory (optional)

        Returns:
            Tuple of (optimized_atoms, optimization_info)
        """
        try:
            start_time = time.time()

            # Set calculator
            calc = self._get_calculator()
            atoms.calc = calc

            # Choose optimizer
            if optimizer.upper() == 'BFGS':
                opt = BFGS(atoms, trajectory=trajectory, logfile=None)
            elif optimizer.upper() == 'FIRE':
                opt = FIRE(atoms, trajectory=trajectory, logfile=None)
            else:
                raise ValueError(f"Unknown optimizer: {optimizer}")

            logger.info(f"Starting structure optimization with {optimizer}")
            logger.info(f"Convergence criterion: fmax = {fmax} eV/Å")

            # Run optimization
            converged = opt.run(fmax=fmax, steps=steps)

            opt_time = time.time() - start_time

            # Get final properties
            final_energy = atoms.get_potential_energy()
            final_forces = atoms.get_forces()
            final_fmax = np.max(np.linalg.norm(final_forces, axis=1))

            info = {
                'converged': converged,
                'n_steps': opt.nsteps,
                'final_energy': float(final_energy),
                'final_fmax': float(final_fmax),
                'optimization_time': opt_time,
                'optimizer': optimizer
            }

            logger.info(f"Optimization completed in {opt.nsteps} steps ({opt_time:.3f} s)")
            logger.info(f"Final energy: {final_energy:.6f} eV")
            logger.info(f"Final fmax: {final_fmax:.6f} eV/Å")

            return atoms, info

        except Exception as e:
            logger.error(f"Error during optimization: {e}")
            raise

    def run_md(self,
              atoms: Atoms,
              temperature: float = 300.0,
              timestep: float = 1.0,
              steps: int = 100,
              trajectory: Optional[str] = None) -> Tuple[Atoms, Dict]:
        """
        Run molecular dynamics simulation

        Args:
            atoms: ASE Atoms object
            temperature: Temperature in Kelvin
            timestep: Timestep in fs
            steps: Number of MD steps
            trajectory: Path to save trajectory (optional)

        Returns:
            Tuple of (final_atoms, md_info)
        """
        try:
            start_time = time.time()

            # Set calculator
            calc = self._get_calculator()
            atoms.calc = calc

            # Initialize velocities
            MaxwellBoltzmannDistribution(atoms, temperature_K=temperature)

            # Create MD object
            dyn = VelocityVerlet(atoms, timestep * units.fs, trajectory=trajectory)

            logger.info(f"Starting MD simulation: T={temperature}K, dt={timestep}fs, steps={steps}")

            # Lists to store energies
            energies = []
            temperatures = []

            def record_state():
                energies.append(atoms.get_potential_energy() + atoms.get_kinetic_energy())
                temperatures.append(atoms.get_temperature())

            dyn.attach(record_state, interval=1)

            # Run MD
            dyn.run(steps)

            md_time = time.time() - start_time

            info = {
                'n_steps': steps,
                'timestep': timestep,
                'temperature': temperature,
                'final_temperature': float(atoms.get_temperature()),
                'mean_energy': float(np.mean(energies)),
                'std_energy': float(np.std(energies)),
                'mean_temperature': float(np.mean(temperatures)),
                'std_temperature': float(np.std(temperatures)),
                'energies': energies,
                'temperatures': temperatures,
                'md_time': md_time
            }

            logger.info(f"MD simulation completed in {md_time:.3f} seconds")
            logger.info(f"Mean temperature: {info['mean_temperature']:.2f} K")

            return atoms, info

        except Exception as e:
            logger.error(f"Error during MD simulation: {e}")
            raise

    def batch_calculate(self,
                       atoms_list: List[Atoms],
                       properties: List[str] = None) -> List[Dict]:
        """
        Calculate properties for multiple structures

        Args:
            atoms_list: List of ASE Atoms objects
            properties: List of properties to calculate

        Returns:
            List of result dictionaries
        """
        results = []

        logger.info(f"Starting batch calculation for {len(atoms_list)} structures")

        for i, atoms in enumerate(atoms_list):
            try:
                logger.info(f"Processing structure {i+1}/{len(atoms_list)}")
                result = self.calculate_properties(atoms, properties)
                result['structure_index'] = i
                result['success'] = True
                results.append(result)
            except Exception as e:
                logger.error(f"Error processing structure {i+1}: {e}")
                results.append({
                    'structure_index': i,
                    'success': False,
                    'error': str(e)
                })

        logger.info(f"Batch calculation completed: {sum(r['success'] for r in results)}/{len(atoms_list)} successful")

        return results

    @staticmethod
    def check_gpu_availability() -> Dict:
        """
        Check GPU availability and memory

        Returns:
            Dictionary with GPU information
        """
        info = {
            'cuda_available': torch.cuda.is_available(),
            'device_count': 0,
            'devices': []
        }

        if torch.cuda.is_available():
            info['device_count'] = torch.cuda.device_count()

            for i in range(torch.cuda.device_count()):
                device_info = {
                    'name': torch.cuda.get_device_name(i),
                    'total_memory_gb': torch.cuda.get_device_properties(i).total_memory / 1e9,
                    'cuda_capability': torch.cuda.get_device_capability(i)
                }
                info['devices'].append(device_info)

        return info

    @staticmethod
    def estimate_memory_usage(num_atoms: int, device: str = 'cpu') -> float:
        """
        Estimate memory usage for a calculation

        Args:
            num_atoms: Number of atoms
            device: Device type ('cpu' or 'cuda')

        Returns:
            Estimated memory usage in GB
        """
        # Rough estimate based on typical MatterSim usage
        # This is approximate and depends on the model
        base_memory = 2.0  # GB for model weights
        per_atom_memory = 0.001  # GB per atom

        estimated = base_memory + (num_atoms * per_atom_memory)

        if device == 'cuda':
            estimated *= 1.5  # GPU typically uses more memory

        return estimated
