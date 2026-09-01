#!/usr/bin/env python3
"""
Pure Python Extraction System - No LLM/AI
Extracts experimental data using only pattern matching, regex, and parsing
"""

import re
import os
import fitz  # PyMuPDF
import pandas as pd
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass, asdict
import json

@dataclass
class Experiment:
    """Represents a single experimental data point"""
    temperature: float = None
    time: float = None
    time_unit: str = None
    heating_rate: float = None
    cooling_rate: float = None
    atmosphere: str = None
    particle_size: float = None
    particle_size_unit: str = None
    additives: str = None
    additive_amount: float = None
    linear_shrinkage: float = None
    volumetric_shrinkage: float = None
    density: float = None
    porosity: float = None
    grain_size: float = None
    grain_size_unit: str = None
    strength: float = None
    hardness: float = None
    source_page: int = None
    source_context: str = None
    confidence: float = 0.0


class PurePythonExtractor:
    """Extract experimental data using only Python - no LLM/AI"""

    def __init__(self):
        self.patterns = self._initialize_patterns()
        self.unit_conversions = self._initialize_unit_conversions()

    def _initialize_patterns(self) -> Dict[str, re.Pattern]:
        """Initialize all regex patterns for extraction"""
        return {
            # Temperature patterns
            'temperature': re.compile(
                r'(?:sintered?|heated?|fired?|temperature|temp\.?)\s*(?:at|to|of)?\s*'
                r'(\d+(?:\.\d+)?)\s*°?\s*C(?:elsius)?',
                re.IGNORECASE
            ),

            # Time patterns
            'time': re.compile(
                r'(?:for|during|soaking|dwell|holding|time)\s*(?:of|time)?\s*'
                r'(\d+(?:\.\d+)?)\s*(hours?|hrs?|minutes?|mins?|h|min)',
                re.IGNORECASE
            ),

            # Shrinkage patterns
            'shrinkage': re.compile(
                r'(?:linear\s+)?shrinkage\s*(?:was|is|of|=|:)?\s*'
                r'(\d+(?:\.\d+)?)\s*%',
                re.IGNORECASE
            ),

            # Volumetric shrinkage
            'vol_shrinkage': re.compile(
                r'volumetric\s+shrinkage\s*(?:was|is|of|=|:)?\s*'
                r'(\d+(?:\.\d+)?)\s*%',
                re.IGNORECASE
            ),

            # Density patterns
            'density': re.compile(
                r'(?:relative\s+)?density\s*(?:was|is|of|reached|=|:)?\s*'
                r'(\d+(?:\.\d+)?)\s*%',
                re.IGNORECASE
            ),

            # Porosity patterns
            'porosity': re.compile(
                r'porosity\s*(?:was|is|of|=|:)?\s*'
                r'(\d+(?:\.\d+)?)\s*%',
                re.IGNORECASE
            ),

            # Heating/cooling rate
            'heating_rate': re.compile(
                r'heating\s+rate\s*(?:was|is|of|=|:)?\s*'
                r'(\d+(?:\.\d+)?)\s*°?\s*C/min',
                re.IGNORECASE
            ),

            'cooling_rate': re.compile(
                r'cooling\s+rate\s*(?:was|is|of|=|:)?\s*'
                r'(\d+(?:\.\d+)?)\s*°?\s*C/min',
                re.IGNORECASE
            ),

            # Particle size
            'particle_size': re.compile(
                r'particle\s+size\s*(?:was|is|of|=|:)?\s*'
                r'(\d+(?:\.\d+)?)\s*(µm|μm|nm|microns?|nanometers?)',
                re.IGNORECASE
            ),

            # Grain size
            'grain_size': re.compile(
                r'grain\s+size\s*(?:was|is|of|=|:)?\s*'
                r'(\d+(?:\.\d+)?)\s*(µm|μm|nm|microns?)',
                re.IGNORECASE
            ),

            # Additives
            'additives': re.compile(
                r'(\d+(?:\.\d+)?)\s*(?:wt\.?|weight|mol|at\.?)\s*%\s*'
                r'(MgO|Y2O3|Al2O3|SiO2|CaO|ZrO2|TiO2)',
                re.IGNORECASE
            ),

            # Atmosphere
            'atmosphere': re.compile(
                r'(?:in|under)\s+(air|vacuum|argon|nitrogen|oxygen|hydrogen|Ar|N2|O2|H2)\s+atmosphere',
                re.IGNORECASE
            ),

            # Strength patterns
            'strength': re.compile(
                r'(?:flexural|tensile|compressive)\s+strength\s*(?:was|is|of|=|:)?\s*'
                r'(\d+(?:\.\d+)?)\s*(?:MPa|GPa)',
                re.IGNORECASE
            ),

            # Combined patterns for correlation
            'temp_shrinkage': re.compile(
                r'(\d+(?:\.\d+)?)\s*°?\s*C[^.]{0,100}?shrinkage[^.]{0,50}?(\d+(?:\.\d+)?)\s*%',
                re.IGNORECASE
            ),

            'temp_density': re.compile(
                r'(\d+(?:\.\d+)?)\s*°?\s*C[^.]{0,100}?density[^.]{0,50}?(\d+(?:\.\d+)?)\s*%',
                re.IGNORECASE
            ),

            'temp_time_shrinkage': re.compile(
                r'(\d+(?:\.\d+)?)\s*°?\s*C\s+for\s+(\d+(?:\.\d+)?)\s*(h|hours?)[^.]*?'
                r'shrinkage[^.]*?(\d+(?:\.\d+)?)\s*%',
                re.IGNORECASE
            ),

            # Table detection
            'table_header': re.compile(
                r'Table\s+\d+[^\n]*?(?:sintering|temperature|shrinkage|density)',
                re.IGNORECASE
            ),

            'figure_caption': re.compile(
                r'Fig(?:ure)?\s+\d+[^\n]*?(?:sintering|temperature|shrinkage|density)',
                re.IGNORECASE
            )
        }

    def _initialize_unit_conversions(self) -> Dict[str, Dict[str, float]]:
        """Initialize unit conversion factors"""
        return {
            'time': {
                'h': 1.0, 'hour': 1.0, 'hours': 1.0, 'hr': 1.0, 'hrs': 1.0,
                'min': 1/60, 'minute': 1/60, 'minutes': 1/60, 'mins': 1/60
            },
            'size': {
                'nm': 0.001, 'nanometer': 0.001, 'nanometers': 0.001,
                'µm': 1.0, 'μm': 1.0, 'micron': 1.0, 'microns': 1.0,
                'mm': 1000.0, 'millimeter': 1000.0, 'millimeters': 1000.0
            }
        }

    def extract_from_pdf(self, pdf_path: str) -> List[Experiment]:
        """Extract experimental data from PDF file"""
        # Extract text from PDF
        text = self._extract_pdf_text(pdf_path)

        # Extract experiments using different methods
        experiments = []

        # Method 1: Extract from continuous text
        text_experiments = self._extract_from_text(text)
        experiments.extend(text_experiments)

        # Method 2: Extract from tables
        table_experiments = self._extract_from_tables(text)
        experiments.extend(table_experiments)

        # Method 3: Extract correlated data
        correlated_experiments = self._extract_correlated_data(text)
        experiments.extend(correlated_experiments)

        # Remove duplicates
        unique_experiments = self._remove_duplicates(experiments)

        return unique_experiments

    def _extract_pdf_text(self, pdf_path: str) -> str:
        """Extract text from PDF"""
        try:
            doc = fitz.open(pdf_path)
            full_text = []
            for page_num, page in enumerate(doc):
                text = page.get_text("text")
                # Add page markers for tracking
                full_text.append(f"\n[PAGE {page_num + 1}]\n{text}")
            doc.close()
            return "\n".join(full_text)
        except Exception as e:
            print(f"Error extracting text from {pdf_path}: {e}")
            return ""

    def _extract_from_text(self, text: str) -> List[Experiment]:
        """Extract experiments from continuous text"""
        experiments = []

        # Split text into paragraphs
        paragraphs = text.split('\n\n')

        for para in paragraphs:
            # Skip very short paragraphs
            if len(para) < 50:
                continue

            # Check if paragraph contains experimental data
            has_temp = self.patterns['temperature'].search(para)
            has_shrinkage = self.patterns['shrinkage'].search(para)
            has_density = self.patterns['density'].search(para)

            if has_temp and (has_shrinkage or has_density):
                exp = self._extract_experiment_from_paragraph(para)
                if exp and (exp.temperature and (exp.linear_shrinkage or exp.density)):
                    experiments.append(exp)

        return experiments

    def _extract_experiment_from_paragraph(self, para: str) -> Experiment:
        """Extract single experiment from paragraph"""
        exp = Experiment()

        # Extract temperature
        temp_match = self.patterns['temperature'].search(para)
        if temp_match:
            exp.temperature = float(temp_match.group(1))

        # Extract time
        time_match = self.patterns['time'].search(para)
        if time_match:
            exp.time = float(time_match.group(1))
            exp.time_unit = time_match.group(2)
            # Convert to hours
            if exp.time_unit in self.unit_conversions['time']:
                exp.time *= self.unit_conversions['time'][exp.time_unit]
                exp.time_unit = 'h'

        # Extract shrinkage
        shrink_match = self.patterns['shrinkage'].search(para)
        if shrink_match:
            exp.linear_shrinkage = float(shrink_match.group(1))

        # Extract volumetric shrinkage
        vol_shrink_match = self.patterns['vol_shrinkage'].search(para)
        if vol_shrink_match:
            exp.volumetric_shrinkage = float(vol_shrink_match.group(1))

        # Extract density
        density_match = self.patterns['density'].search(para)
        if density_match:
            exp.density = float(density_match.group(1))

        # Extract porosity
        porosity_match = self.patterns['porosity'].search(para)
        if porosity_match:
            exp.porosity = float(porosity_match.group(1))

        # Extract heating rate
        heating_match = self.patterns['heating_rate'].search(para)
        if heating_match:
            exp.heating_rate = float(heating_match.group(1))

        # Extract cooling rate
        cooling_match = self.patterns['cooling_rate'].search(para)
        if cooling_match:
            exp.cooling_rate = float(cooling_match.group(1))

        # Extract particle size
        particle_match = self.patterns['particle_size'].search(para)
        if particle_match:
            exp.particle_size = float(particle_match.group(1))
            exp.particle_size_unit = particle_match.group(2)

        # Extract grain size
        grain_match = self.patterns['grain_size'].search(para)
        if grain_match:
            exp.grain_size = float(grain_match.group(1))
            exp.grain_size_unit = grain_match.group(2)

        # Extract additives
        additive_match = self.patterns['additives'].search(para)
        if additive_match:
            exp.additive_amount = float(additive_match.group(1))
            exp.additives = additive_match.group(2)

        # Extract atmosphere
        atm_match = self.patterns['atmosphere'].search(para)
        if atm_match:
            exp.atmosphere = atm_match.group(1)

        # Extract strength
        strength_match = self.patterns['strength'].search(para)
        if strength_match:
            exp.strength = float(strength_match.group(1))

        # Extract page number if available
        page_match = re.search(r'\[PAGE (\d+)\]', para)
        if page_match:
            exp.source_page = int(page_match.group(1))

        # Store context
        exp.source_context = para[:200] if len(para) > 200 else para

        # Calculate confidence based on how many parameters were found
        params_found = sum([
            exp.temperature is not None,
            exp.time is not None,
            exp.linear_shrinkage is not None,
            exp.density is not None,
            exp.particle_size is not None
        ])
        exp.confidence = params_found / 5.0

        return exp

    def _extract_from_tables(self, text: str) -> List[Experiment]:
        """Extract experiments from table-like structures"""
        experiments = []

        # Find potential tables
        table_matches = self.patterns['table_header'].finditer(text)

        for match in table_matches:
            # Get text after table header
            start = match.start()
            end = min(len(text), start + 3000)  # Look at next 3000 chars
            table_text = text[start:end]

            # Parse table rows
            table_exps = self._parse_table(table_text)
            experiments.extend(table_exps)

        return experiments

    def _parse_table(self, table_text: str) -> List[Experiment]:
        """Parse table structure and extract experiments"""
        experiments = []
        lines = table_text.split('\n')

        # Look for numeric patterns that indicate table data
        for i, line in enumerate(lines):
            # Count numbers in line
            numbers = re.findall(r'\d+(?:\.\d+)?', line)

            if len(numbers) >= 3:  # Likely a data row
                exp = Experiment()

                # Try to extract values in order
                values = re.findall(r'(\d+(?:\.\d+)?)\s*(?:°C|%|h|MPa|µm)?', line)

                if values:
                    # Common table order: Temp, Time, Shrinkage, Density
                    if len(values) >= 1:
                        try:
                            exp.temperature = float(values[0])
                        except:
                            pass

                    if len(values) >= 2:
                        try:
                            # Check if second value is likely time (small number)
                            if float(values[1]) < 20:
                                exp.time = float(values[1])
                            else:
                                exp.linear_shrinkage = float(values[1])
                        except:
                            pass

                    if len(values) >= 3:
                        try:
                            if not exp.linear_shrinkage:
                                exp.linear_shrinkage = float(values[2])
                            else:
                                exp.density = float(values[2])
                        except:
                            pass

                    if len(values) >= 4:
                        try:
                            if not exp.density:
                                exp.density = float(values[3])
                        except:
                            pass

                    # Only add if we have meaningful data
                    if exp.temperature and (exp.linear_shrinkage or exp.density):
                        exp.source_context = f"Table row: {line[:100]}"
                        exp.confidence = 0.7
                        experiments.append(exp)

        return experiments

    def _extract_correlated_data(self, text: str) -> List[Experiment]:
        """Extract experiments where parameters are explicitly correlated"""
        experiments = []

        # Temperature-shrinkage pairs
        for match in self.patterns['temp_shrinkage'].finditer(text):
            exp = Experiment()
            exp.temperature = float(match.group(1))
            exp.linear_shrinkage = float(match.group(2))
            exp.source_context = text[max(0, match.start()-50):min(len(text), match.end()+50)]
            exp.confidence = 0.9
            experiments.append(exp)

        # Temperature-density pairs
        for match in self.patterns['temp_density'].finditer(text):
            exp = Experiment()
            exp.temperature = float(match.group(1))
            exp.density = float(match.group(2))
            exp.source_context = text[max(0, match.start()-50):min(len(text), match.end()+50)]
            exp.confidence = 0.9
            experiments.append(exp)

        # Temperature-time-shrinkage combinations
        for match in self.patterns['temp_time_shrinkage'].finditer(text):
            exp = Experiment()
            exp.temperature = float(match.group(1))
            exp.time = float(match.group(2))
            exp.time_unit = match.group(3)
            exp.linear_shrinkage = float(match.group(4))
            exp.source_context = text[max(0, match.start()-50):min(len(text), match.end()+50)]
            exp.confidence = 0.95
            experiments.append(exp)

        return experiments

    def _remove_duplicates(self, experiments: List[Experiment]) -> List[Experiment]:
        """Remove duplicate experiments"""
        unique = []
        seen = set()

        for exp in experiments:
            # Create hash of key values
            key = (
                exp.temperature,
                exp.time,
                exp.linear_shrinkage,
                exp.density
            )

            if key not in seen:
                seen.add(key)
                unique.append(exp)

        return unique

    def save_to_csv(self, experiments: List[Experiment], output_path: str):
        """Save experiments to CSV file"""
        data = []
        for exp in experiments:
            data.append({
                'temperature_C': exp.temperature,
                'time_h': exp.time,
                'heating_rate_C_min': exp.heating_rate,
                'cooling_rate_C_min': exp.cooling_rate,
                'atmosphere': exp.atmosphere,
                'particle_size_um': exp.particle_size,
                'additives': exp.additives,
                'additive_amount_pct': exp.additive_amount,
                'linear_shrinkage_pct': exp.linear_shrinkage,
                'volumetric_shrinkage_pct': exp.volumetric_shrinkage,
                'density_pct': exp.density,
                'porosity_pct': exp.porosity,
                'grain_size_um': exp.grain_size,
                'strength_MPa': exp.strength,
                'hardness': exp.hardness,
                'confidence': exp.confidence,
                'source_context': exp.source_context
            })

        df = pd.DataFrame(data)
        df.to_csv(output_path, index=False)
        return df

    def save_to_json(self, experiments: List[Experiment], output_path: str):
        """Save experiments to JSON file"""
        data = [asdict(exp) for exp in experiments]
        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)


def test_extraction():
    """Test the pure Python extraction"""
    extractor = PurePythonExtractor()

    # Test with sample text
    sample_text = """
    [PAGE 1]
    The ceramic samples were sintered at different temperatures to study the effect on shrinkage.

    Sample A was sintered at 1400°C for 2 hours in air atmosphere. The heating rate was 10°C/min
    and cooling rate was 5°C/min. After sintering, the linear shrinkage was measured to be 8.2%
    and the relative density reached 92%. The average grain size was 1.2 µm.

    Sample B underwent sintering at 1500°C for 2 hours, also in air. This resulted in a linear
    shrinkage of 10.5% with a density of 94.5%. The grain size increased to 1.8 µm.

    For sample C, processed at 1600°C for 2 hours, the shrinkage was 12.5% and density was 96%.

    Table 1: Effect of temperature on properties
    Temperature(°C)  Time(h)  Shrinkage(%)  Density(%)
    1400            2        8.2           92.0
    1500            2        10.5          94.5
    1600            2        12.5          96.0
    1700            2        14.1          97.2

    When 2 wt% MgO was added as sintering aid, the sample sintered at 1500°C showed only 9.1%
    shrinkage while maintaining 95.2% density.
    """

    # Create temp file
    temp_path = "/tmp/test_sample.txt"
    with open(temp_path, 'w') as f:
        f.write(sample_text)

    # Extract
    experiments = extractor._extract_from_text(sample_text)
    experiments.extend(extractor._extract_from_tables(sample_text))
    experiments.extend(extractor._extract_correlated_data(sample_text))

    unique = extractor._remove_duplicates(experiments)

    print(f"Extracted {len(unique)} unique experiments:")
    for i, exp in enumerate(unique, 1):
        print(f"\nExperiment {i}:")
        print(f"  Temperature: {exp.temperature}°C")
        print(f"  Time: {exp.time}h")
        print(f"  Shrinkage: {exp.linear_shrinkage}%")
        print(f"  Density: {exp.density}%")
        print(f"  Confidence: {exp.confidence:.2f}")

    return unique


if __name__ == "__main__":
    print("Pure Python Extraction System")
    print("=" * 50)
    experiments = test_extraction()
    print(f"\n✅ Test complete: {len(experiments)} experiments extracted")