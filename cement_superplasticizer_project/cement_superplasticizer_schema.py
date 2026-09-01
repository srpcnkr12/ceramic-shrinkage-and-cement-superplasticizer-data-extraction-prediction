#!/usr/bin/env python3
"""
Cement Superplasticizer Data Schema
Based on the existing Excel format: 50 Article Data Gathering.xlsx
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import json

@dataclass
class SuperplasticizerMolecularStructure:
    """Molecular structure parameters of superplasticizer"""
    backbone_monomer: Optional[str] = None  # e.g., "Methacrylic acid", "Acrylic acid"
    co_monomer_type: Optional[str] = None   # e.g., "Methacrylic acid + MPEG macromonomer"
    side_chain_type: Optional[str] = None   # e.g., "MPEG-PCE", "IPEG-PCE", "HPEG-PCE"
    side_chain_length_P: Optional[str] = None  # e.g., "23", "45", "89"
    side_chain_density: Optional[str] = None   # Side chain density parameter
    acidic_macromonomer_ratio: Optional[str] = None  # a:b ratio
    backbone_length_N: Optional[str] = None     # Backbone length
    charge_density: Optional[str] = None        # n or P/N ratio

@dataclass
class SuperplasticizerProperties:
    """Chemical and physical properties"""
    molecular_weight_Mw: Optional[str] = None      # g/mol
    number_avg_molecular_weight_Mn: Optional[str] = None  # g/mol
    polydispersity_index: Optional[str] = None     # Mw/Mn
    macromonomer_conversion: Optional[str] = None  # %
    synthesis_route: Optional[str] = None          # e.g., "Free-radical copolymerization"

@dataclass
class CementSystemParameters:
    """Cement system and mixing parameters"""
    cement_matrix_type: Optional[str] = None       # e.g., "OPC", "OPC + Calcined Clays"
    polymer_dosage_bwoc: Optional[str] = None      # % by weight of cement
    water_cement_ratio: Optional[str] = None       # w/c ratio
    addition_mode: Optional[str] = None            # e.g., "Dissolved in mixing water"
    cement_fineness: Optional[str] = None          # m²/kg
    temperature: Optional[str] = None              # °C
    mixing_protocol: Optional[str] = None          # Mixing procedure

@dataclass
class PerformanceResults:
    """Performance test results"""
    yield_stress: Optional[str] = None             # Pa
    additional_mechanical_data: Optional[str] = None
    slump_flow: Optional[str] = None               # mm
    mortar_density: Optional[str] = None           # g/cm3
    retardation_effect: Optional[str] = None       # Qualitative description
    adsorption_behavior: Optional[str] = None      # Adsorption characteristics
    zeta_potential: Optional[str] = None           # mV

@dataclass
class MLAnalysisData:
    """Machine learning analysis parameters"""
    ml_parameters_used: Optional[str] = None       # Parameters used in ML analysis
    mae_rmse: Optional[str] = None                 # Model performance metrics

@dataclass
class SuperplasticizerExperiment:
    """Complete superplasticizer experimental data point"""
    paper_title: str
    molecular_structure: SuperplasticizerMolecularStructure
    properties: SuperplasticizerProperties
    cement_system: CementSystemParameters
    performance: PerformanceResults
    ml_analysis: Optional[MLAnalysisData] = None
    saved_as: Optional[str] = None                 # File identifier

    # Metadata
    extraction_confidence: float = 0.0
    extraction_method: str = "unknown"
    notes: Optional[str] = None

# Mapping to Excel columns for validation
EXCEL_COLUMN_MAPPING = {
    'Paper': 'paper_title',
    'Cement/Matrix Type': 'cement_system.cement_matrix_type',
    'Co-monomer Type': 'molecular_structure.co_monomer_type',
    'Backbone Monomer': 'molecular_structure.backbone_monomer',
    'Side Chain Type': 'molecular_structure.side_chain_type',
    'Side Chain Length (P)': 'molecular_structure.side_chain_length_P',
    'Side Chain Density': 'molecular_structure.side_chain_density',
    'a:b = acidic monomer : macromonomer (molar ratio)': 'molecular_structure.acidic_macromonomer_ratio',
    'Backbone Length (N)': 'molecular_structure.backbone_length_N',
    'Charge Density (n or P/N)': 'molecular_structure.charge_density',
    'Molecular Weight (Mw) (g/mol)': 'properties.molecular_weight_Mw',
    'Number-Average Molecular Weight (Mn) (g/mol)': 'properties.number_avg_molecular_weight_Mn',
    'Polydispersity Index (PDI) (Mw/Mn)': 'properties.polydispersity_index',
    'Macromonomer Conversion (%)': 'properties.macromonomer_conversion',
    'Synthesis Route': 'properties.synthesis_route',
    'Polymer dosage (% bwoc)': 'cement_system.polymer_dosage_bwoc',
    'Water/Cement Ratio (w/c)': 'cement_system.water_cement_ratio',
    'Addition Mode': 'cement_system.addition_mode',
    'Yield Stress (Pa)': 'performance.yield_stress',
    'Additional Mechanical Data': 'performance.additional_mechanical_data',
    'Slump Flow (mm)': 'performance.slump_flow',
    'Mortar Density (g/cm3)': 'performance.mortar_density',
    'Retardation Effect': 'performance.retardation_effect',
    'Cement Fineness (m²/kg)': 'cement_system.cement_fineness',
    'Temperature (°C)': 'cement_system.temperature',
    'Mixing Protocol': 'cement_system.mixing_protocol',
    'Machine Learning Parameters Used': 'ml_analysis.ml_parameters_used',
    'MAE / RMSE': 'ml_analysis.mae_rmse',
    'Adsorption Behavior': 'performance.adsorption_behavior',
    'Zeta Potential (mV)': 'performance.zeta_potential',
    'Saved As': 'saved_as'
}

# Key terms for superplasticizer identification
SUPERPLASTICIZER_KEYWORDS = [
    'polycarboxylate', 'PCE', 'superplasticizer', 'superplasticiser',
    'PEG', 'MPEG', 'HPEG', 'IPEG', 'methacrylate', 'acrylate',
    'side chain', 'backbone', 'polymer', 'macromonomer',
    'workability', 'flow', 'slump', 'rheology', 'dispersion'
]

# Common polymer types for validation
POLYMER_TYPES = {
    'backbone_monomers': ['Methacrylic acid', 'Acrylic acid', 'MAA', 'AA'],
    'side_chains': ['MPEG', 'HPEG', 'IPEG', 'PEG-ether'],
    'synthesis_methods': [
        'Free-radical copolymerization',
        'Free-radical polymerization',
        'Redox-initiated free-radical polymerization'
    ]
}

def validate_superplasticizer_experiment(exp: SuperplasticizerExperiment) -> List[str]:
    """Validate superplasticizer experiment data"""
    issues = []

    if not exp.paper_title:
        issues.append("Missing paper title")

    # Check for key polymer characteristics
    has_molecular_info = (
        exp.molecular_structure.backbone_monomer or
        exp.molecular_structure.side_chain_type or
        exp.properties.molecular_weight_Mw
    )

    if not has_molecular_info:
        issues.append("Missing molecular structure information")

    # Check for cement system parameters
    has_cement_info = (
        exp.cement_system.cement_matrix_type or
        exp.cement_system.water_cement_ratio or
        exp.cement_system.polymer_dosage_bwoc
    )

    if not has_cement_info:
        issues.append("Missing cement system parameters")

    # Check for performance data
    has_performance = (
        exp.performance.slump_flow or
        exp.performance.yield_stress or
        exp.performance.mortar_density
    )

    if not has_performance:
        issues.append("Missing performance data")

    return issues

def experiment_to_excel_row(exp: SuperplasticizerExperiment) -> Dict[str, Any]:
    """Convert experiment to Excel row format matching existing structure"""
    return {
        'Paper': exp.paper_title,
        'Cement/Matrix Type': exp.cement_system.cement_matrix_type,
        'Co-monomer Type': exp.molecular_structure.co_monomer_type,
        'Backbone Monomer': exp.molecular_structure.backbone_monomer,
        'Side Chain Type': exp.molecular_structure.side_chain_type,
        'Side Chain Length (P)': exp.molecular_structure.side_chain_length_P,
        'Side Chain Density': exp.molecular_structure.side_chain_density,
        'a:b = acidic monomer : macromonomer (molar ratio)': exp.molecular_structure.acidic_macromonomer_ratio,
        'Backbone Length (N)': exp.molecular_structure.backbone_length_N,
        'Charge Density (n or P/N)': exp.molecular_structure.charge_density,
        'Molecular Weight (Mw) (g/mol)': exp.properties.molecular_weight_Mw,
        'Number-Average Molecular Weight (Mn) (g/mol)': exp.properties.number_avg_molecular_weight_Mn,
        'Polydispersity Index (PDI) (Mw/Mn)': exp.properties.polydispersity_index,
        'Macromonomer Conversion (%)': exp.properties.macromonomer_conversion,
        'Synthesis Route': exp.properties.synthesis_route,
        'Polymer dosage (% bwoc)': exp.cement_system.polymer_dosage_bwoc,
        'Water/Cement Ratio (w/c)': exp.cement_system.water_cement_ratio,
        'Addition Mode': exp.cement_system.addition_mode,
        'Yield Stress (Pa)': exp.performance.yield_stress,
        'Additional Mechanical Data': exp.performance.additional_mechanical_data,
        'Slump Flow (mm)': exp.performance.slump_flow,
        'Mortar Density (g/cm3)': exp.performance.mortar_density,
        'Retardation Effect': exp.performance.retardation_effect,
        'Cement Fineness (m²/kg)': exp.cement_system.cement_fineness,
        'Temperature (°C)': exp.cement_system.temperature,
        'Mixing Protocol': exp.cement_system.mixing_protocol,
        'Machine Learning Parameters Used': exp.ml_analysis.ml_parameters_used if exp.ml_analysis else None,
        'MAE / RMSE': exp.ml_analysis.mae_rmse if exp.ml_analysis else None,
        'Adsorption Behavior': exp.performance.adsorption_behavior,
        'Zeta Potential (mV)': exp.performance.zeta_potential,
        'Saved As': exp.saved_as
    }

# JSON schema for LLM extraction
SUPERPLASTICIZER_EXTRACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "experiments": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "paper_title": {"type": "string"},
                    "cement_type": {"type": "string"},
                    "backbone_monomer": {"type": "string"},
                    "side_chain_type": {"type": "string"},
                    "side_chain_length": {"type": "string"},
                    "molecular_weight": {"type": "string"},
                    "synthesis_route": {"type": "string"},
                    "polymer_dosage": {"type": "string"},
                    "water_cement_ratio": {"type": "string"},
                    "slump_flow": {"type": "string"},
                    "yield_stress": {"type": "string"},
                    "performance_data": {"type": "string"}
                }
            }
        }
    }
}