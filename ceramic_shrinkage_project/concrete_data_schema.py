#!/usr/bin/env python3
"""
Concrete Processing Data Schema
Adapted from ceramic sintering extraction system for concrete mix designs,
curing conditions, and mechanical properties extraction.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import json

@dataclass
class ConcreteComponent:
    """Represents a single component in concrete mix design"""
    name: str  # e.g., "Portland Cement", "Fine Aggregate", "Coarse Aggregate"
    type: str  # e.g., "cement", "fine_aggregate", "coarse_aggregate", "admixture"
    amount: Dict[str, Any]  # {"value": 350, "unit": "kg/m3"}
    properties: Optional[Dict[str, Any]] = None  # Additional properties like fineness, specific gravity

@dataclass
class MixDesign:
    """Represents concrete mix design parameters"""
    components: List[ConcreteComponent]
    water_cement_ratio: Optional[Dict[str, Any]] = None  # {"value": 0.45, "unit": "ratio"}
    slump: Optional[Dict[str, Any]] = None  # {"value": 75, "unit": "mm"}
    air_content: Optional[Dict[str, Any]] = None  # {"value": 4.5, "unit": "%"}
    aggregate_cement_ratio: Optional[Dict[str, Any]] = None
    total_volume: Optional[Dict[str, Any]] = None  # {"value": 1, "unit": "m3"}

@dataclass
class CuringCondition:
    """Represents concrete curing parameters"""
    method: str  # e.g., "water_curing", "moist_curing", "air_curing", "steam_curing"
    temperature: Optional[Dict[str, Any]] = None  # {"value": 23, "unit": "°C"}
    relative_humidity: Optional[Dict[str, Any]] = None  # {"value": 95, "unit": "%"}
    duration: Optional[Dict[str, Any]] = None  # {"value": 28, "unit": "days"}
    environment: Optional[str] = None  # e.g., "laboratory", "outdoor", "controlled"

@dataclass
class TestingCondition:
    """Represents concrete testing parameters"""
    age_at_test: Dict[str, Any]  # {"value": 28, "unit": "days"}
    loading_rate: Optional[Dict[str, Any]] = None  # {"value": 0.5, "unit": "MPa/s"}
    specimen_size: Optional[Dict[str, Any]] = None  # {"value": "150x150x150", "unit": "mm"}
    specimen_shape: Optional[str] = None  # "cube", "cylinder", "beam"
    test_standard: Optional[str] = None  # e.g., "ASTM C39", "BS EN 12390-3"

@dataclass
class MechanicalProperties:
    """Represents concrete mechanical test results"""
    compressive_strength: Optional[Dict[str, Any]] = None  # {"value": 35, "unit": "MPa"}
    tensile_strength: Optional[Dict[str, Any]] = None  # {"value": 3.2, "unit": "MPa"}
    flexural_strength: Optional[Dict[str, Any]] = None  # {"value": 4.5, "unit": "MPa"}
    elastic_modulus: Optional[Dict[str, Any]] = None  # {"value": 32000, "unit": "MPa"}
    poissons_ratio: Optional[Dict[str, Any]] = None  # {"value": 0.2, "unit": "ratio"}

@dataclass
class DurabilityProperties:
    """Represents concrete durability test results"""
    permeability: Optional[Dict[str, Any]] = None  # {"value": 1.2e-12, "unit": "m/s"}
    chloride_penetration: Optional[Dict[str, Any]] = None  # {"value": 2500, "unit": "coulombs"}
    freeze_thaw_resistance: Optional[Dict[str, Any]] = None  # {"value": 95, "unit": "% retention"}
    carbonation_depth: Optional[Dict[str, Any]] = None  # {"value": 5, "unit": "mm"}
    abrasion_resistance: Optional[Dict[str, Any]] = None

@dataclass
class FreshProperties:
    """Represents fresh concrete properties"""
    workability: Optional[Dict[str, Any]] = None  # {"value": 75, "unit": "mm slump"}
    setting_time_initial: Optional[Dict[str, Any]] = None  # {"value": 45, "unit": "minutes"}
    setting_time_final: Optional[Dict[str, Any]] = None  # {"value": 8, "unit": "hours"}
    bleeding: Optional[Dict[str, Any]] = None  # {"value": 2.1, "unit": "ml/cm2"}
    segregation: Optional[str] = None  # qualitative assessment

@dataclass
class ConcreteExperiment:
    """Complete concrete experimental data point"""
    exp_id: str
    mix_design: MixDesign
    curing_condition: CuringCondition
    testing_condition: TestingCondition
    mechanical_properties: Optional[MechanicalProperties] = None
    durability_properties: Optional[DurabilityProperties] = None
    fresh_properties: Optional[FreshProperties] = None

    # Metadata
    source_paper: str
    confidence_score: float = 0.0
    extraction_method: str = "unknown"
    notes: Optional[str] = None

# Standard concrete component categories for validation
STANDARD_CONCRETE_COMPONENTS = {
    "cement": ["Portland Cement", "OPC", "Ordinary Portland Cement", "Type I Cement", "Type II Cement"],
    "fine_aggregate": ["Sand", "Fine Aggregate", "River Sand", "Natural Sand"],
    "coarse_aggregate": ["Gravel", "Coarse Aggregate", "Crushed Stone", "Granite Aggregate"],
    "admixture": ["Superplasticizer", "Water Reducer", "Air Entrainer", "Retarder", "Accelerator"],
    "supplementary": ["Fly Ash", "Silica Fume", "GGBS", "Ground Granulated Blast Slag", "Metakaolin"]
}

# Standard units for concrete parameters
CONCRETE_STANDARD_UNITS = {
    "strength": ["MPa", "N/mm2", "psi", "kN/m2"],
    "density": ["kg/m3", "g/cm3", "lb/ft3"],
    "modulus": ["GPa", "MPa", "psi"],
    "permeability": ["m/s", "cm/s", "mm/s"],
    "time": ["days", "hours", "minutes", "weeks"],
    "temperature": ["°C", "°F", "K"],
    "volume": ["m3", "l", "ml", "ft3"],
    "mass": ["kg", "g", "lb", "kg/m3"]
}

def validate_concrete_experiment(exp: ConcreteExperiment) -> List[str]:
    """Validate concrete experiment data and return list of issues"""
    issues = []

    # Check required fields
    if not exp.exp_id:
        issues.append("Missing experiment ID")

    if not exp.mix_design or not exp.mix_design.components:
        issues.append("Missing mix design components")

    if not exp.curing_condition:
        issues.append("Missing curing conditions")

    # Validate mix design components
    if exp.mix_design and exp.mix_design.components:
        cement_found = False
        for component in exp.mix_design.components:
            if component.type == "cement":
                cement_found = True
                break
        if not cement_found:
            issues.append("No cement component found in mix design")

    # Check for basic mechanical properties
    if exp.mechanical_properties:
        if not exp.mechanical_properties.compressive_strength:
            issues.append("Mechanical properties present but no compressive strength")

    return issues

def experiment_to_dict(exp: ConcreteExperiment) -> Dict[str, Any]:
    """Convert experiment to dictionary for JSON serialization"""
    return {
        "exp_id": exp.exp_id,
        "mix_design": {
            "components": [
                {
                    "name": comp.name,
                    "type": comp.type,
                    "amount": comp.amount,
                    "properties": comp.properties
                } for comp in exp.mix_design.components
            ],
            "water_cement_ratio": exp.mix_design.water_cement_ratio,
            "slump": exp.mix_design.slump,
            "air_content": exp.mix_design.air_content
        },
        "curing_condition": {
            "method": exp.curing_condition.method,
            "temperature": exp.curing_condition.temperature,
            "relative_humidity": exp.curing_condition.relative_humidity,
            "duration": exp.curing_condition.duration,
            "environment": exp.curing_condition.environment
        },
        "testing_condition": {
            "age_at_test": exp.testing_condition.age_at_test,
            "loading_rate": exp.testing_condition.loading_rate,
            "specimen_size": exp.testing_condition.specimen_size,
            "test_standard": exp.testing_condition.test_standard
        },
        "mechanical_properties": {
            "compressive_strength": exp.mechanical_properties.compressive_strength if exp.mechanical_properties else None,
            "tensile_strength": exp.mechanical_properties.tensile_strength if exp.mechanical_properties else None,
            "flexural_strength": exp.mechanical_properties.flexural_strength if exp.mechanical_properties else None,
            "elastic_modulus": exp.mechanical_properties.elastic_modulus if exp.mechanical_properties else None
        } if exp.mechanical_properties else None,
        "durability_properties": {
            "permeability": exp.durability_properties.permeability if exp.durability_properties else None,
            "chloride_penetration": exp.durability_properties.chloride_penetration if exp.durability_properties else None,
            "freeze_thaw_resistance": exp.durability_properties.freeze_thaw_resistance if exp.durability_properties else None
        } if exp.durability_properties else None,
        "fresh_properties": {
            "workability": exp.fresh_properties.workability if exp.fresh_properties else None,
            "setting_time_initial": exp.fresh_properties.setting_time_initial if exp.fresh_properties else None,
            "setting_time_final": exp.fresh_properties.setting_time_final if exp.fresh_properties else None
        } if exp.fresh_properties else None,
        "metadata": {
            "source_paper": exp.source_paper,
            "confidence_score": exp.confidence_score,
            "extraction_method": exp.extraction_method,
            "notes": exp.notes
        }
    }

# Example schema for LLM extraction prompt
CONCRETE_EXTRACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "experiments": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "exp_id": {"type": "string"},
                    "mix_design": {
                        "type": "object",
                        "properties": {
                            "cement_content": {"type": "object", "properties": {"value": {"type": "number"}, "unit": {"type": "string"}}},
                            "water_content": {"type": "object", "properties": {"value": {"type": "number"}, "unit": {"type": "string"}}},
                            "fine_aggregate": {"type": "object", "properties": {"value": {"type": "number"}, "unit": {"type": "string"}}},
                            "coarse_aggregate": {"type": "object", "properties": {"value": {"type": "number"}, "unit": {"type": "string"}}},
                            "water_cement_ratio": {"type": "object", "properties": {"value": {"type": "number"}, "unit": {"type": "string"}}},
                            "admixtures": {"type": "array", "items": {"type": "object"}}
                        }
                    },
                    "curing": {
                        "type": "object",
                        "properties": {
                            "method": {"type": "string"},
                            "temperature": {"type": "object", "properties": {"value": {"type": "number"}, "unit": {"type": "string"}}},
                            "humidity": {"type": "object", "properties": {"value": {"type": "number"}, "unit": {"type": "string"}}},
                            "duration": {"type": "object", "properties": {"value": {"type": "number"}, "unit": {"type": "string"}}}
                        }
                    },
                    "mechanical_properties": {
                        "type": "object",
                        "properties": {
                            "compressive_strength": {"type": "object", "properties": {"value": {"type": "number"}, "unit": {"type": "string"}, "age_days": {"type": "number"}}},
                            "tensile_strength": {"type": "object", "properties": {"value": {"type": "number"}, "unit": {"type": "string"}}},
                            "elastic_modulus": {"type": "object", "properties": {"value": {"type": "number"}, "unit": {"type": "string"}}}
                        }
                    }
                }
            }
        }
    }
}