#!/usr/bin/env python3
"""
Concrete Processing Data Extraction System
Adapted from ceramic sintering extraction for concrete mix designs,
curing conditions, and mechanical properties.
"""

import os
import json
import re
import pandas as pd
import fitz  # PyMuPDF
from typing import List, Dict, Any, Tuple, Optional
import requests
from dotenv import load_dotenv
import logging
from concrete_data_schema import (
    ConcreteExperiment, MixDesign, ConcreteComponent, CuringCondition,
    TestingCondition, MechanicalProperties, DurabilityProperties, FreshProperties,
    validate_concrete_experiment, experiment_to_dict, CONCRETE_EXTRACTION_SCHEMA,
    STANDARD_CONCRETE_COMPONENTS, CONCRETE_STANDARD_UNITS
)

# Load environment variables
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('concrete_extraction.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ConcreteRegexExtractor:
    """Regex-based extraction patterns for concrete processing parameters"""

    def __init__(self):
        self.patterns = {
            # Mix design patterns
            'cement_content': [
                r'cement[:\s]*(\d+(?:\.\d+)?)\s*(kg/m[³3]|kg/m3|kg\/m3)',
                r'OPC[:\s]*(\d+(?:\.\d+)?)\s*(kg/m[³3]|kg/m3)',
                r'Portland\s+cement[:\s]*(\d+(?:\.\d+)?)\s*(kg/m[³3]|kg/m3)'
            ],
            'water_cement_ratio': [
                r'w/c[:\s=]*(\d+\.\d+)',
                r'water[\/\-]cement\s+ratio[:\s=]*(\d+\.\d+)',
                r'W/C[:\s=]*(\d+\.\d+)'
            ],
            'compressive_strength': [
                r'compressive\s+strength[:\s]*(\d+(?:\.\d+)?)\s*(MPa|N/mm2|psi)',
                r'f[\'"]?c[:\s=]*(\d+(?:\.\d+)?)\s*(MPa|N/mm2)',
                r'(\d+(?:\.\d+)?)\s*MPa\s*compressive'
            ],
            'slump': [
                r'slump[:\s]*(\d+(?:\.\d+)?)\s*(mm|cm)',
                r'workability[:\s]*(\d+(?:\.\d+)?)\s*mm\s*slump'
            ],
            'curing_age': [
                r'(\d+)\s*days?\s*curing',
                r'cured\s+for\s+(\d+)\s*days?',
                r'age\s+of\s+(\d+)\s*days?'
            ],
            'curing_temperature': [
                r'cured\s+at\s+(\d+(?:\.\d+)?)\s*[°]?C',
                r'curing\s+temperature[:\s]*(\d+(?:\.\d+)?)\s*[°]?C'
            ]
        }

        # Concrete-specific material patterns
        self.material_patterns = {
            'cement_types': r'(Portland\s+cement|OPC|Type\s+[IVX]+\s+cement|CEM\s+[IVX]+)',
            'aggregates': r'(fine\s+aggregate|coarse\s+aggregate|sand|gravel|crushed\s+stone)',
            'admixtures': r'(superplasticizer|water\s+reducer|air\s+entrainer|retarder|accelerator)'
        }

    def extract_mix_design(self, text: str) -> Dict[str, Any]:
        """Extract concrete mix design parameters"""
        results = {}

        for param, patterns in self.patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    try:
                        value = float(match.group(1))
                        unit = match.group(2) if match.lastindex > 1 else None
                        results[param] = {"value": value, "unit": unit}
                        break
                    except (ValueError, IndexError):
                        continue
            if param in results:
                break

        return results

    def extract_mechanical_properties(self, text: str) -> Dict[str, Any]:
        """Extract mechanical test results"""
        properties = {}

        # Compressive strength with age
        comp_pattern = r'compressive\s+strength.*?(\d+)\s*days?[:\s]*(\d+(?:\.\d+)?)\s*(MPa|N/mm2|psi)'
        matches = re.finditer(comp_pattern, text, re.IGNORECASE)
        for match in matches:
            age = int(match.group(1))
            value = float(match.group(2))
            unit = match.group(3)
            properties['compressive_strength'] = {
                "value": value,
                "unit": unit,
                "age_days": age
            }
            break

        # Tensile strength
        tensile_patterns = [
            r'tensile\s+strength[:\s]*(\d+(?:\.\d+)?)\s*(MPa|N/mm2|psi)',
            r'splitting\s+tensile[:\s]*(\d+(?:\.\d+)?)\s*(MPa)'
        ]
        for pattern in tensile_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                properties['tensile_strength'] = {
                    "value": float(match.group(1)),
                    "unit": match.group(2)
                }
                break

        return properties

class ConcreteLLMExtractor:
    """LLM-based extraction for concrete processing data"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

    def create_concrete_prompt(self, text: str) -> str:
        """Create specialized prompt for concrete data extraction"""
        return f"""
You are a concrete materials engineer. Extract experimental data from this research text.

Focus on:
1. MIX DESIGN: Cement content, water content, aggregates, w/c ratio, admixtures
2. CURING CONDITIONS: Method, temperature, humidity, duration
3. MECHANICAL PROPERTIES: Compressive strength (with test age), tensile strength, elastic modulus
4. FRESH PROPERTIES: Slump, setting time, workability

Extract only explicit numerical data with units. Each experiment should have:
- Mix design components (kg/m³ or similar)
- Curing conditions (days, °C, % humidity)
- Test results with testing age (MPa at X days)

Return JSON format matching this schema:
{CONCRETE_EXTRACTION_SCHEMA}

Text to analyze:
{text[:4000]}

JSON Response:
"""

    def extract_with_llm(self, text: str) -> List[Dict[str, Any]]:
        """Extract concrete data using LLM"""
        prompt = self.create_concrete_prompt(text)

        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.1,
                "maxOutputTokens": 4096,
            }
        }

        try:
            response = requests.post(
                f"{self.base_url}?key={self.api_key}",
                headers={'Content-Type': 'application/json'},
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    text_response = result['candidates'][0]['content']['parts'][0]['text']

                    # Clean and parse JSON
                    text_response = text_response.replace('```json', '').replace('```', '').strip()

                    try:
                        data = json.loads(text_response)
                        return data.get('experiments', [])
                    except json.JSONDecodeError as e:
                        logger.warning(f"JSON parsing error: {e}")
                        return []

        except Exception as e:
            logger.error(f"LLM extraction error: {e}")
            return []

        return []

class ConcreteDataProcessor:
    """Main processor for concrete experimental data extraction"""

    def __init__(self, api_key: str):
        self.regex_extractor = ConcreteRegexExtractor()
        self.llm_extractor = ConcreteLLMExtractor(api_key)
        self.extracted_experiments = []

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text
        except Exception as e:
            logger.error(f"PDF extraction error for {pdf_path}: {e}")
            return ""

    def process_paper(self, pdf_path: str, paper_id: str) -> List[ConcreteExperiment]:
        """Process a single research paper for concrete data"""
        logger.info(f"Processing paper: {paper_id}")

        text = self.extract_text_from_pdf(pdf_path)
        if not text:
            return []

        experiments = []

        # Try LLM extraction first
        llm_results = self.llm_extractor.extract_with_llm(text)
        for i, result in enumerate(llm_results):
            try:
                exp = self._convert_llm_result_to_experiment(result, paper_id, i)
                if exp:
                    exp.extraction_method = "LLM"
                    experiments.append(exp)
            except Exception as e:
                logger.warning(f"Error converting LLM result: {e}")

        # Fallback to regex extraction
        if not experiments:
            regex_results = self.regex_extractor.extract_mix_design(text)
            mech_props = self.regex_extractor.extract_mechanical_properties(text)

            if regex_results or mech_props:
                exp = self._create_experiment_from_regex(regex_results, mech_props, paper_id)
                if exp:
                    exp.extraction_method = "Regex"
                    experiments.append(exp)

        # Validate experiments
        valid_experiments = []
        for exp in experiments:
            issues = validate_concrete_experiment(exp)
            if len(issues) < 3:  # Allow some missing fields
                valid_experiments.append(exp)
            else:
                logger.warning(f"Experiment {exp.exp_id} failed validation: {issues}")

        logger.info(f"Extracted {len(valid_experiments)} valid experiments from {paper_id}")
        return valid_experiments

    def _convert_llm_result_to_experiment(self, result: Dict[str, Any], paper_id: str, exp_num: int) -> Optional[ConcreteExperiment]:
        """Convert LLM JSON result to ConcreteExperiment object"""
        try:
            exp_id = f"{paper_id}_exp_{exp_num}"

            # Build mix design
            components = []
            mix_data = result.get('mix_design', {})

            if 'cement_content' in mix_data:
                components.append(ConcreteComponent(
                    name="Portland Cement",
                    type="cement",
                    amount=mix_data['cement_content']
                ))

            if 'water_content' in mix_data:
                components.append(ConcreteComponent(
                    name="Water",
                    type="water",
                    amount=mix_data['water_content']
                ))

            mix_design = MixDesign(
                components=components,
                water_cement_ratio=mix_data.get('water_cement_ratio'),
                slump=mix_data.get('slump')
            )

            # Build curing condition
            curing_data = result.get('curing', {})
            curing_condition = CuringCondition(
                method=curing_data.get('method', 'unknown'),
                temperature=curing_data.get('temperature'),
                relative_humidity=curing_data.get('humidity'),
                duration=curing_data.get('duration')
            )

            # Build testing condition
            mech_data = result.get('mechanical_properties', {})
            comp_strength_data = mech_data.get('compressive_strength', {})
            test_age = comp_strength_data.get('age_days', 28)

            testing_condition = TestingCondition(
                age_at_test={"value": test_age, "unit": "days"}
            )

            # Build mechanical properties
            mechanical_properties = MechanicalProperties(
                compressive_strength=mech_data.get('compressive_strength'),
                tensile_strength=mech_data.get('tensile_strength'),
                elastic_modulus=mech_data.get('elastic_modulus')
            )

            return ConcreteExperiment(
                exp_id=exp_id,
                mix_design=mix_design,
                curing_condition=curing_condition,
                testing_condition=testing_condition,
                mechanical_properties=mechanical_properties,
                source_paper=paper_id,
                confidence_score=0.8
            )

        except Exception as e:
            logger.error(f"Error creating experiment from LLM result: {e}")
            return None

    def _create_experiment_from_regex(self, regex_results: Dict[str, Any],
                                     mech_props: Dict[str, Any], paper_id: str) -> Optional[ConcreteExperiment]:
        """Create experiment from regex extraction results"""
        try:
            exp_id = f"{paper_id}_regex_exp"

            # Basic components from regex
            components = []
            if 'cement_content' in regex_results:
                components.append(ConcreteComponent(
                    name="Portland Cement",
                    type="cement",
                    amount=regex_results['cement_content']
                ))

            mix_design = MixDesign(
                components=components,
                water_cement_ratio=regex_results.get('water_cement_ratio'),
                slump=regex_results.get('slump')
            )

            curing_condition = CuringCondition(
                method="standard",
                temperature=regex_results.get('curing_temperature'),
                duration=regex_results.get('curing_age')
            )

            testing_condition = TestingCondition(
                age_at_test=regex_results.get('curing_age', {"value": 28, "unit": "days"})
            )

            mechanical_properties = MechanicalProperties(
                compressive_strength=mech_props.get('compressive_strength'),
                tensile_strength=mech_props.get('tensile_strength')
            )

            return ConcreteExperiment(
                exp_id=exp_id,
                mix_design=mix_design,
                curing_condition=curing_condition,
                testing_condition=testing_condition,
                mechanical_properties=mechanical_properties,
                source_paper=paper_id,
                confidence_score=0.6
            )

        except Exception as e:
            logger.error(f"Error creating experiment from regex: {e}")
            return None

    def save_experiments_to_json(self, filename: str):
        """Save extracted experiments to JSON file"""
        data = []
        for exp in self.extracted_experiments:
            data.append(experiment_to_dict(exp))

        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)

        logger.info(f"Saved {len(data)} experiments to {filename}")

    def save_experiments_to_csv(self, filename: str):
        """Save experiments to CSV format for analysis"""
        records = []
        for exp in self.extracted_experiments:
            record = {
                'exp_id': exp.exp_id,
                'source_paper': exp.source_paper,
                'extraction_method': exp.extraction_method,
                'confidence_score': exp.confidence_score,

                # Mix design
                'cement_content_kg_m3': None,
                'water_cement_ratio': None,
                'slump_mm': None,

                # Curing
                'curing_method': exp.curing_condition.method if exp.curing_condition else None,
                'curing_temperature_C': None,
                'curing_duration_days': None,

                # Mechanical properties
                'compressive_strength_MPa': None,
                'test_age_days': None,
                'tensile_strength_MPa': None,
                'elastic_modulus_GPa': None
            }

            # Extract specific values
            if exp.mix_design:
                for component in exp.mix_design.components:
                    if component.type == "cement" and component.amount:
                        record['cement_content_kg_m3'] = component.amount.get('value')

                if exp.mix_design.water_cement_ratio:
                    record['water_cement_ratio'] = exp.mix_design.water_cement_ratio.get('value')

                if exp.mix_design.slump:
                    record['slump_mm'] = exp.mix_design.slump.get('value')

            if exp.curing_condition:
                if exp.curing_condition.temperature:
                    record['curing_temperature_C'] = exp.curing_condition.temperature.get('value')
                if exp.curing_condition.duration:
                    record['curing_duration_days'] = exp.curing_condition.duration.get('value')

            if exp.testing_condition and exp.testing_condition.age_at_test:
                record['test_age_days'] = exp.testing_condition.age_at_test.get('value')

            if exp.mechanical_properties:
                if exp.mechanical_properties.compressive_strength:
                    record['compressive_strength_MPa'] = exp.mechanical_properties.compressive_strength.get('value')
                if exp.mechanical_properties.tensile_strength:
                    record['tensile_strength_MPa'] = exp.mechanical_properties.tensile_strength.get('value')
                if exp.mechanical_properties.elastic_modulus:
                    # Convert to GPa if in MPa
                    modulus_val = exp.mechanical_properties.elastic_modulus.get('value')
                    modulus_unit = exp.mechanical_properties.elastic_modulus.get('unit', 'MPa')
                    if modulus_unit == 'MPa' and modulus_val:
                        record['elastic_modulus_GPa'] = modulus_val / 1000
                    elif modulus_unit == 'GPa':
                        record['elastic_modulus_GPa'] = modulus_val

            records.append(record)

        df = pd.DataFrame(records)
        df.to_csv(filename, index=False)
        logger.info(f"Saved {len(records)} experiments to CSV: {filename}")

def main():
    """Main execution function"""
    if not GOOGLE_API_KEY:
        logger.error("GOOGLE_API_KEY not found in environment variables")
        return

    processor = ConcreteDataProcessor(GOOGLE_API_KEY)

    # Example usage - process a single paper
    # Replace with actual PDF path and paper ID
    test_pdf_path = "example_concrete_paper.pdf"  # Update this path

    if os.path.exists(test_pdf_path):
        experiments = processor.process_paper(test_pdf_path, "test_paper_001")
        processor.extracted_experiments.extend(experiments)

        # Save results
        processor.save_experiments_to_json("concrete_experiments.json")
        processor.save_experiments_to_csv("concrete_experiments.csv")
    else:
        logger.info("Test PDF not found. ConcreteDataProcessor is ready for use.")
        logger.info("Use processor.process_paper(pdf_path, paper_id) to extract data")

if __name__ == "__main__":
    main()