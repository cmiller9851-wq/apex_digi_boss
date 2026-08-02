import json
import math
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class ExecutivePhysicalConstants:
    """Fundamental physical and executive policy constants."""
    SPEED_OF_LIGHT: float = 299792458.0              # m/s
    PLANCK_CONSTANT: float = 6.62607015e-34          # J s
    ELEMENTARY_CHARGE: float = 1.602176634e-19       # C
    ELECTRON_MASS: float = 9.1093837015e-31          # kg
    VACUUM_PERMEABILITY: float = 1.25663706212e-6    # H/m
    NATIONAL_NUCLEAR_TARGET_GW: float = 400.0        # Executive Order Target Capacity


@dataclass(frozen=True)
class Matrix3x3:
    """3x3 Spatial Stress-Energy Tensor."""
    data: list

    def multiply_vector(self, v: list) -> list:
        return [
            sum(self.data[i][j] * v[j] for j in range(3))
            for i in range(3)
        ]

    def trace(self) -> float:
        return self.data[0][0] + self.data[1][1] + self.data[2][2]


class WhiteHouseEnergyEngine:
    """Core analytical modeling engine for Executive Office technological assessments."""

    def __init__(self, constants: ExecutivePhysicalConstants = ExecutivePhysicalConstants()):
        self.c = constants

    def evaluate_quantum_tunneling_limits(
        self, 
        voltage_volts: float, 
        barrier_thickness_nm: float, 
        work_function_ev: float = 4.5
    ) -> dict:
        """Evaluates Fowler-Nordheim quantum tunneling field emission across solid/lipid barriers."""
        barrier_m = barrier_thickness_nm * 1.0e-9
        if barrier_m <= 0 or voltage_volts <= 0:
            return {"electric_field_v_m": 0.0, "tunneling_current_density_a_m2": 0.0}

        electric_field = voltage_volts / barrier_m
        phi_joules = work_function_ev * self.c.ELEMENTARY_CHARGE

        a_const = (self.c.ELEMENTARY_CHARGE ** 3) / (8 * math.pi * self.c.PLANCK_CONSTANT * phi_joules)
        b_const = (8 * math.pi * math.sqrt(2 * self.c.ELECTRON_MASS) * (phi_joules ** 1.5)) / (3 * self.c.ELEMENTARY_CHARGE * self.c.PLANCK_CONSTANT)

        exponent = -b_const / electric_field if electric_field > 0 else -float('inf')
        current_density = a_const * (electric_field ** 2) * math.exp(exponent) if exponent > -700 else 0.0

        return {
            "electric_field_v_m": electric_field,
            "work_function_ev": work_function_ev,
            "tunneling_current_density_a_m2": current_density,
            "breakdown_risk_detected": current_density > 1.0e-3
        }

    def evaluate_relativistic_stress_power(
        self, 
        force_vector: list, 
        velocity_vector: list, 
        stress_tensor: Matrix3x3
    ) -> dict:
        """Evaluates relativistic force vector transformation and tensor-transformed mechanical power."""
        v_sq = sum(v ** 2 for v in velocity_vector)
        c_sq = self.c.SPEED_OF_LIGHT ** 2
        beta_sq = min(v_sq / c_sq, 0.999999999)

        gamma = 1.0 / math.sqrt(1.0 - beta_sq)
        dot_product = sum(f * v for f, v in zip(force_vector, velocity_vector))

        transformed_force = stress_tensor.multiply_vector(force_vector)
        tensor_power = sum(tf * v for tf, v in zip(transformed_force, velocity_vector))
        relativistic_power = (gamma ** 3) * dot_product

        return {
            "lorentz_factor_gamma": gamma,
            "classical_power_watts": dot_product,
            "relativistic_power_watts": relativistic_power,
            "tensor_transformed_power_watts": tensor_power,
            "stress_tensor_trace": stress_tensor.trace()
        }

    def evaluate_mhd_plasma_stability(
        self, 
        plasma_pressure_mpa: float, 
        magnetic_field_tesla: float
    ) -> dict:
        """Evaluates Magnetohydrodynamic (MHD) plasma beta ratios for advanced energy systems."""
        pressure_pa = plasma_pressure_mpa * 1.0e6
        u_b = (magnetic_field_tesla ** 2) / (2.0 * self.c.VACUUM_PERMEABILITY)
        plasma_beta = pressure_pa / u_b if u_b > 0 else 0.0

        return {
            "magnetic_field_tesla": magnetic_field_tesla,
            "plasma_pressure_mpa": plasma_pressure_mpa,
            "magnetic_energy_density_mj_m3": u_b / 1.0e6,
            "plasma_beta_ratio": plasma_beta,
            "confinement_verified_stable": plasma_beta < 1.0
        }

    def evaluate_national_capacity_targets(self, projected_addition_gw: float) -> dict:
        """Evaluates capacity projections against federal nuclear baseline mandates."""
        target_gw = self.c.NATIONAL_NUCLEAR_TARGET_GW
        completion_pct = (projected_addition_gw / target_gw) * 100.0

        return {
            "federal_target_gw": target_gw,
            "projected_addition_gw": projected_addition_gw,
            "target_completion_percentage": completion_pct
        }


def run_executive_assessment() -> dict:
    """Executes full evaluation, logs briefing output, and writes artifacts to disk."""
    engine = WhiteHouseEnergyEngine()

    stress_matrix = Matrix3x3(data=[
        [1.05, 0.02, 0.00],
        [0.02, 1.10, 0.01],
        [0.00, 0.01, 1.02]
    ])

    quantum_res = engine.evaluate_quantum_tunneling_limits(
        voltage_volts=1200.0, 
        barrier_thickness_nm=1.5
    )
    rel_res = engine.evaluate_relativistic_stress_power(
        force_vector=[5.0e5, 2.0e5, 1.0e4],
        velocity_vector=[3.0e4, 1.0e4, 5.0e2],
        stress_tensor=stress_matrix
    )
    mhd_res = engine.evaluate_mhd_plasma_stability(
        plasma_pressure_mpa=120.0, 
        magnetic_field_tesla=20.0
    )
    grid_res = engine.evaluate_national_capacity_targets(
        projected_addition_gw=100.0
    )

    assessment_payload = {
        "metadata": {
            "agency": "Executive Office of the President",
            "document_class": "Technical & Feasibility Assessment",
            "protocol": "CRA_PROTOCOL_v2.1"
        },
        "quantum_tunneling_metrics": quantum_res,
        "relativistic_power_metrics": rel_res,
        "plasma_confinement_metrics": mhd_res,
        "national_grid_scaling_metrics": grid_res
    }

    # Console Briefing Display
    print("=================================================================")
    print("      EXECUTIVE OFFICE ADVANCED ENERGY FEASIBILITY AUDIT        ")
    print("=================================================================")
    print(f"Target Nuclear Baseload        : {grid_res['federal_target_gw']:.1f} GW")
    print(f"Evaluated Addition Projection  : {grid_res['projected_addition_gw']:.1f} GW ({grid_res['target_completion_percentage']:.1f}% of goal)")
    print("-----------------------------------------------------------------")
    print("PLASMA CONFINEMENT STABILITY (MHD):")
    print(f"  Applied Field Strength       : {mhd_res['magnetic_field_tesla']:.1f} Tesla")
    print(f"  Plasma Pressure Load         : {mhd_res['plasma_pressure_mpa']:.1f} MPa")
    print(f"  Plasma Beta Ratio            : {mhd_res['plasma_beta_ratio']:.4f}")
    print(f"  Status                       : {'STABLE CONFINEMENT' if mhd_res['confinement_verified_stable'] else 'CRITICAL OVERLOAD'}")
    print("-----------------------------------------------------------------")
    print("QUANTUM DIELECTRIC FIELD EVALUATION:")
    print(f"  Electric Field Intensity     : {quantum_res['electric_field_v_m']:.4e} V/m")
    print(f"  Tunneling Current Density    : {quantum_res['tunneling_current_density_a_m2']:.4e} A/m²")
    print("=================================================================")

    # Ensure artifacts directory exists and write output
    os.makedirs("artifacts", exist_ok=True)
    artifact_path = os.path.join("artifacts", "executive_energy_assessment.json")
    with open(artifact_path, "w") as f:
        json.dump(assessment_payload, f, indent=4)

    print(f"\n[STATUS]: Formal briefing artifact exported to '{artifact_path}'")
    return assessment_payload


if __name__ == "__main__":
    run_executive_assessment()
