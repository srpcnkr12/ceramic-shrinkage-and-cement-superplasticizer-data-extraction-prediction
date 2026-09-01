#!/usr/bin/env python3
"""
Experimental Data Extraction System
Extracts RAW experimental data (conditions and results) from research papers
Preserves relationships between parameters for future correlation analysis
No pattern analysis - just pure data extraction
"""

import os
import json
import re
import pandas as pd
import fitz  # PyMuPDF
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass, asdict
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

@dataclass
class ExperimentalCondition:
    """Represents input parameters for an experiment"""
    temperature: Dict[str, Any] = None  # {"value": 1600, "unit": "°C"}
    soaking_time: Dict[str, Any] = None  # {"value": 2, "unit": "h"}
    heating_rate: Dict[str, Any] = None
    cooling_rate: Dict[str, Any] = None
    atmosphere: str = None
    particle_size: Dict[str, Any] = None
    additives: List[Dict[str, Any]] = None  # [{"name": "MgO", "amount": 2, "unit": "%"}]
    green_density: Dict[str, Any] = None

@dataclass
class ExperimentalResult:
    """Represents output measurements from an experiment"""
    linear_shrinkage: Dict[str, Any] = None  # {"value": 12.5, "unit": "%"}
    volumetric_shrinkage: Dict[str, Any] = None
    final_density: Dict[str, Any] = None
    grain_size: Dict[str, Any] = None
    porosity: Dict[str, Any] = None
    flexural_strength: Dict[str, Any] = None
    hardness: Dict[str, Any] = None
    fracture_toughness: Dict[str, Any] = None

@dataclass
class Experiment:
    """Complete experimental data point with conditions and results"""
    exp_id: str
    conditions: ExperimentalCondition
    results: ExperimentalResult
    source_location: str = ""  # Where in the paper this data was found
    confidence_score: float = 0.0

class ExperimentalDataExtractor:
    """Main class for extracting raw experimental data from papers - no analysis, just data"""

    def __init__(self):
        self.pattern_extractors = self._initialize_patterns()

    def _initialize_patterns(self) -> Dict[str, re.Pattern]:
        """Initialize regex patterns for common experimental descriptions"""
        return {
            # Direct statement patterns - more flexible
            'temp_shrinkage': re.compile(
                r'(\d+\.?\d*)\s*°C[^.]{0,100}?shrinkage[^.]{0,50}?(\d+\.?\d*)\s*%',
                re.IGNORECASE
            ),
            'temp_time_shrinkage': re.compile(
                r'(\d+\.?\d*)\s*°C\s+for\s+(\d+\.?\d*)\s*(h|hours?|min|minutes?)[^.]*?shrinkage[^.]*?(\d+\.?\d*)\s*%',
                re.IGNORECASE
            ),
            # Comparative patterns
            'comparison': re.compile(
                r'(increased|decreased|changed)\s+from\s+(\d+\.?\d*)[^t]*?to\s+(\d+\.?\d*)',
                re.IGNORECASE
            ),
            # Table headers
            'table_header': re.compile(
                r'Table\s+\d+[^\n]*?(temperature|shrinkage|density|sintering)',
                re.IGNORECASE
            ),
            # Value with unit patterns
            'value_unit': re.compile(
                r'(\d+\.?\d*)\s*(°C|%|h|hours?|min|minutes?|MPa|GPa|µm|nm|g/cm³)'
            )
        }

    def extract_from_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract all experimental data from a PDF file
        Returns structured data with preserved relationships
        """
        # Extract full text from PDF
        text = self._extract_full_text(pdf_path)

        # Extract file name for tracking
        file_name = os.path.basename(pdf_path)

        # Log text size for monitoring
        text_chars = len(text)
        text_tokens_estimate = text_chars / 4  # Rough estimate: 1 token ≈ 4 characters
        print(f"\n📊 Document Size Analysis for {file_name}:")
        print(f"  - Characters: {text_chars:,}")
        print(f"  - Estimated tokens: {text_tokens_estimate:,.0f}")
        print(f"  - Context usage: {(text_tokens_estimate/1000000)*100:.2f}% of Gemini limit")

        # Extract experiments using multiple methods
        pattern_experiments = self._extract_pattern_based(text)
        table_experiments = self._extract_from_tables(text)
        llm_experiments = self._extract_with_llm(text, file_name)

        # Merge and validate experiments
        all_experiments = self._merge_experiments(
            pattern_experiments,
            table_experiments,
            llm_experiments
        )

        # Build correlation structure
        return {
            'file_name': file_name,
            'total_experiments': len(all_experiments),
            'experiments': all_experiments,
            'extraction_metadata': {
                'pattern_based': len(pattern_experiments),
                'table_based': len(table_experiments),
                'llm_based': len(llm_experiments)
            }
        }

    def _extract_full_text(self, pdf_path: str) -> str:
        """Extract complete text from PDF - no chunking"""
        try:
            doc = fitz.open(pdf_path)
            full_text = []
            for page in doc:
                text = page.get_text("text")
                full_text.append(text)
            doc.close()
            return "\n".join(full_text)
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""

    def _extract_pattern_based(self, text: str) -> List[Experiment]:
        """Extract experiments using regex patterns"""
        experiments = []
        exp_counter = 1

        # Find temperature-shrinkage pairs
        for match in self.pattern_extractors['temp_shrinkage'].finditer(text):
            temp = float(match.group(1))
            shrinkage = float(match.group(2))

            # Get surrounding context for additional parameters
            start = max(0, match.start() - 200)
            end = min(len(text), match.end() + 200)
            context = text[start:end]

            # Extract additional parameters from context
            time_match = re.search(r'(\d+\.?\d*)\s*(h|hours?)', context, re.IGNORECASE)
            density_match = re.search(r'density[^.]*?(\d+\.?\d*)\s*%', context, re.IGNORECASE)

            # Create experiment
            exp = Experiment(
                exp_id=f"P{exp_counter}",
                conditions=ExperimentalCondition(
                    temperature={"value": temp, "unit": "°C"},
                    soaking_time={"value": float(time_match.group(1)), "unit": "h"} if time_match else None
                ),
                results=ExperimentalResult(
                    linear_shrinkage={"value": shrinkage, "unit": "%"},
                    final_density={"value": float(density_match.group(1)), "unit": "%"} if density_match else None
                ),
                source_location=f"Pattern match at position {match.start()}",
                confidence_score=0.8
            )
            experiments.append(exp)
            exp_counter += 1

        # Find temperature-time-shrinkage combinations
        for match in self.pattern_extractors['temp_time_shrinkage'].finditer(text):
            temp = float(match.group(1))
            time = float(match.group(2))
            time_unit = match.group(3)
            shrinkage = float(match.group(4))

            exp = Experiment(
                exp_id=f"P{exp_counter}",
                conditions=ExperimentalCondition(
                    temperature={"value": temp, "unit": "°C"},
                    soaking_time={"value": time, "unit": time_unit}
                ),
                results=ExperimentalResult(
                    linear_shrinkage={"value": shrinkage, "unit": "%"}
                ),
                source_location=f"Pattern match at position {match.start()}",
                confidence_score=0.9
            )
            experiments.append(exp)
            exp_counter += 1

        return experiments

    def _extract_from_tables(self, text: str) -> List[Experiment]:
        """Extract experiments from table-like structures in text"""
        experiments = []
        exp_counter = 1

        # Find potential tables
        table_matches = self.pattern_extractors['table_header'].finditer(text)

        for table_match in table_matches:
            # Get table content (next 1000 characters after table header)
            table_start = table_match.start()
            table_end = min(len(text), table_start + 2000)
            table_text = text[table_start:table_end]

            # Look for rows of data (numbers separated by spaces/tabs)
            lines = table_text.split('\n')
            for i, line in enumerate(lines[1:], 1):  # Skip header line
                values = self.pattern_extractors['value_unit'].findall(line)

                if len(values) >= 2:  # Need at least 2 values to form a relationship
                    # Try to identify what each value represents based on units
                    temp_val = None
                    shrinkage_val = None
                    density_val = None
                    time_val = None

                    for val, unit in values:
                        if unit == '°C':
                            temp_val = {"value": float(val), "unit": unit}
                        elif unit == '%':
                            # Could be shrinkage or density - use context
                            if 'shrinkage' in table_text.lower()[:500]:
                                shrinkage_val = {"value": float(val), "unit": unit}
                            elif 'density' in table_text.lower()[:500]:
                                density_val = {"value": float(val), "unit": unit}
                        elif unit in ['h', 'hours', 'hour']:
                            time_val = {"value": float(val), "unit": "h"}

                    # Create experiment if we have meaningful data
                    if temp_val and (shrinkage_val or density_val):
                        exp = Experiment(
                            exp_id=f"T{exp_counter}",
                            conditions=ExperimentalCondition(
                                temperature=temp_val,
                                soaking_time=time_val
                            ),
                            results=ExperimentalResult(
                                linear_shrinkage=shrinkage_val,
                                final_density=density_val
                            ),
                            source_location=f"Table at position {table_start}, row {i}",
                            confidence_score=0.7
                        )
                        experiments.append(exp)
                        exp_counter += 1

        return experiments

    def _extract_with_llm(self, text: str, file_name: str) -> List[Experiment]:
        """Use Gemini to extract experiments with preserved relationships"""

        original_length = len(text)
        truncated = False

        # Multi-tier truncation strategy
        if len(text) > 500000:  # Very large document (>500K chars)
            print(f"  ⚠️ Very large document ({original_length:,} chars)")
            print(f"     Using aggressive truncation to 80K chars")
            text = self._aggressive_truncate(text, 80000)
            truncated = True
        elif len(text) > 200000:  # Large document (200-500K chars)
            print(f"  ⚠️ Large document ({original_length:,} chars)")
            print(f"     Using smart truncation to 100K chars")
            text = self._smart_truncate(text, 100000)
            truncated = True
        elif len(text) > 100000:  # Medium document (100-200K chars)
            print(f"  ℹ️ Medium document ({original_length:,} chars)")
            print(f"     Using smart truncation to 100K chars")
            text = self._smart_truncate(text, 100000)
            truncated = True
        else:
            print(f"  ✅ Document size OK ({original_length:,} chars) - using full text")

        if truncated:
            print(f"     Truncated from {original_length:,} to {len(text):,} chars")
            print(f"     Retention: {(len(text)/original_length)*100:.1f}%")

        prompt = self._create_correlation_prompt(text, file_name)

        # Call Gemini API with retry logic for context issues
        print(f"\n  🔄 Calling LLM for experiment extraction...")
        experiments_data = self._call_gemini_api(prompt)

        # Debug logging
        print(f"  📝 LLM Response type: {type(experiments_data)}")
        if experiments_data:
            print(f"  📝 LLM Response keys: {list(experiments_data.keys())}")
            if 'experiments' in experiments_data:
                print(f"  📝 Number of experiments in response: {len(experiments_data.get('experiments', []))}")
                # Show first experiment structure
                if experiments_data.get('experiments'):
                    first_exp = experiments_data['experiments'][0]
                    print(f"  📝 First experiment structure: {list(first_exp.keys()) if isinstance(first_exp, dict) else type(first_exp)}")

        # Handle context exceeded with fallback
        if experiments_data.get('context_exceeded'):
            retry_count = experiments_data.get('retry_count', 0)

            if retry_count == 1:
                # First retry: Use more aggressive truncation
                print("\n  Applying more aggressive truncation...")
                text = self._aggressive_truncate(text, 50000)
                prompt = self._create_correlation_prompt(text, file_name)
                experiments_data = self._call_gemini_api(prompt, retry_count)

            elif retry_count == 2:
                # Second retry: Use minimal text
                print("\n  Applying minimal text extraction...")
                text = self._extract_minimal_experimental_text(text, 30000)
                prompt = self._create_correlation_prompt(text, file_name)
                experiments_data = self._call_gemini_api(prompt, retry_count)

        # Convert to Experiment objects
        experiments = []
        print(f"\n  📦 Converting LLM response to Experiment objects...")
        if experiments_data:
            exp_list = experiments_data.get('experiments', [])
            print(f"     Processing {len(exp_list)} experiments from LLM response")
            for i, exp_data in enumerate(exp_list):
                print(f"\n     Experiment {i+1}/{len(exp_list)}:")
                exp = self._parse_llm_experiment(exp_data, i+1)
                if exp:
                    experiments.append(exp)
                    print(f"     ✅ Successfully created Experiment object")
                else:
                    print(f"     ❌ Failed to create Experiment object")
        else:
            print(f"     ❌ No experiments found in LLM response")
            print(f"     Response data: {experiments_data}")

        print(f"\n  📊 LLM extraction complete: {len(experiments)} experiments successfully parsed")
        return experiments

    def _extract_minimal_experimental_text(self, text: str, max_length: int) -> str:
        """Extract only the absolute minimum text needed for correlation extraction"""
        print("     Extracting minimal experimental text...")

        minimal_text = []

        # Find all sentences with both temperature and shrinkage
        temp_shrink_pattern = re.compile(
            r'[^.]*\b\d+\s*°C[^.]*shrinkage[^.]*\d+\s*%[^.]*\.',
            re.IGNORECASE
        )
        matches = temp_shrink_pattern.findall(text)
        minimal_text.extend(matches[:50])  # Max 50 sentences

        # Find table rows with numbers
        table_row_pattern = re.compile(
            r'^.*\d+.*\t.*\d+.*$',
            re.MULTILINE
        )
        table_matches = table_row_pattern.findall(text)
        minimal_text.extend(table_matches[:100])  # Max 100 rows

        result = '\n'.join(minimal_text)[:max_length]

        return result

    def _aggressive_truncate(self, text: str, max_length: int) -> str:
        """Aggressive truncation for very large documents - focus only on results and tables"""
        print("     Using aggressive truncation strategy...")

        # Only keep the most critical sections
        critical_sections = []

        # Find all tables (highest priority)
        table_pattern = re.compile(r'Table\s+\d+[^\n]*[\s\S]*?(?=\n\n|Table\s+\d+|Figure\s+\d+|$)', re.IGNORECASE)
        tables = table_pattern.findall(text)
        for table in tables[:10]:  # Max 10 tables
            if len(''.join(critical_sections)) + len(table) < max_length * 0.5:
                critical_sections.append(table)

        # Find results section
        results_pattern = re.compile(r'(?:Results|RESULTS)[\s\S]*?(?=\n[A-Z][a-z]+\n|References|REFERENCES|$)', re.IGNORECASE)
        results_match = results_pattern.search(text)
        if results_match:
            results_text = results_match.group(0)[:max_length // 3]
            critical_sections.append(results_text)

        # Find experimental section
        exp_pattern = re.compile(r'(?:Experimental|EXPERIMENTAL|Methods|METHODS)[\s\S]*?(?=\n[A-Z][a-z]+\n|Results|RESULTS|$)', re.IGNORECASE)
        exp_match = exp_pattern.search(text)
        if exp_match:
            exp_text = exp_match.group(0)[:max_length // 3]
            critical_sections.append(exp_text)

        result = '\n\n[SECTION BREAK]\n\n'.join(critical_sections)

        if len(result) > max_length:
            result = result[:max_length]

        return result

    def _smart_truncate(self, text: str, max_length: int) -> str:
        """Intelligently truncate text while preserving important sections"""
        print("     Using smart truncation strategy...")

        # Priority sections for materials science papers
        priority_markers = [
            'abstract', 'results', 'experimental', 'table', 'figure',
            'shrinkage', 'sintering', 'temperature', 'density'
        ]

        # Find and extract priority sections
        priority_content = []
        remaining_length = max_length

        for marker in priority_markers:
            pattern = re.compile(f'{marker}[^.]*?(?:\n\n|$)', re.IGNORECASE | re.DOTALL)
            matches = pattern.finditer(text)

            for match in matches:
                if len(match.group(0)) < remaining_length:
                    priority_content.append(match.group(0))
                    remaining_length -= len(match.group(0))

                if remaining_length < 1000:
                    break

        return '\n\n'.join(priority_content) if priority_content else text[:max_length]

    def _create_correlation_prompt(self, text: str, file_name: str) -> str:
        """Create prompt for Gemini to extract raw experimental data only"""
        return f"""
        Extract ALL experimental data from this ceramics research paper.

        IMPORTANT: Just extract the RAW DATA - do not analyze patterns or correlations.
        Your job is only to find and extract the experimental conditions and their results.

        Paper: {file_name}
        Text: {text}

        Extract data in this exact JSON format:
        {{
            "experiments": [
                {{
                    "experiment_id": "E1",
                    "conditions": {{
                        "temperature": {{"value": 1400, "unit": "°C"}},
                        "soaking_time": {{"value": 2, "unit": "h"}},
                        "heating_rate": {{"value": 10, "unit": "°C/min"}},
                        "atmosphere": "air",
                        "particle_size": {{"value": 0.5, "unit": "µm"}},
                        "additives": [
                            {{"name": "MgO", "amount": 2, "unit": "%"}}
                        ]
                    }},
                    "results": {{
                        "linear_shrinkage": {{"value": 8.2, "unit": "%"}},
                        "volumetric_shrinkage": {{"value": 24.1, "unit": "%"}},
                        "final_density": {{"value": 92, "unit": "%"}},
                        "grain_size": {{"value": 1.2, "unit": "µm"}},
                        "porosity": {{"value": 8, "unit": "%"}}
                    }},
                    "source": "Table 2"
                }},
                {{
                    "experiment_id": "E2",
                    "conditions": {{
                        "temperature": {{"value": 1600, "unit": "°C"}},
                        "soaking_time": {{"value": 2, "unit": "h"}},
                        // ... other conditions
                    }},
                    "results": {{
                        "linear_shrinkage": {{"value": 12.5, "unit": "%"}},
                        // ... other results
                    }},
                    "source": "Table 2"
                }}
            ]
        }}

        EXTRACTION RULES:
        1. Extract ALL experimental data points, not just one
        2. Keep conditions and results PAIRED - they must be from the same experiment
        3. Look for data in:
           - Tables (each row is typically one experiment)
           - Figures with data points
           - Results sections with measurements
           - Experimental sections with parameters
        4. Include the source location (Table X, Figure Y, Page Z)
        5. If a paper has multiple experiments, extract ALL of them
        6. Maintain exact numeric values - don't round or modify

        DO NOT:
        - Analyze relationships between parameters
        - Identify patterns or trends
        - Make conclusions about correlations
        - Suggest optimal conditions

        JUST EXTRACT THE RAW DATA AS IS.

        Extract as many complete experimental data points as you can find.
        """

    def _call_gemini_api(self, prompt: str, retry_count: int = 0) -> Dict[str, Any]:
        """Call Gemini API and return structured response with fallback handling"""
        url = f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={GOOGLE_API_KEY}"

        # Log API call details
        prompt_chars = len(prompt)
        prompt_tokens_estimate = prompt_chars / 4
        print(f"\n  🤖 Calling Gemini API:")
        print(f"     Prompt size: {prompt_chars:,} chars (~{prompt_tokens_estimate:,.0f} tokens)")
        print(f"     Model: gemini-1.5-flash")
        print(f"     Context usage: {(prompt_tokens_estimate/1000000)*100:.3f}% of limit")

        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.1,  # Low temperature for factual extraction
                "topK": 10,
                "topP": 0.8,
                "maxOutputTokens": 8192
            }
        }

        try:
            import time
            start_time = time.time()
            response = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=60)
            api_time = time.time() - start_time
            print(f"     Response time: {api_time:.2f} seconds")

            if response.status_code == 200:
                result = response.json()
                if "candidates" in result and len(result["candidates"]) > 0:
                    response_text = result["candidates"][0]["content"]["parts"][0]["text"]
                    print(f"     LLM response length: {len(response_text)} characters")

                    # Extract JSON from response
                    json_start = response_text.find('{')
                    json_end = response_text.rfind('}') + 1

                    if json_start >= 0 and json_end > 0:
                        json_str = response_text[json_start:json_end]
                        print(f"     JSON extracted: {len(json_str)} characters")

                        try:
                            parsed_json = json.loads(json_str)
                            print(f"     ✅ JSON parsed successfully")
                            print(f"     JSON keys: {list(parsed_json.keys())}")
                            if 'experiments' in parsed_json:
                                print(f"     Found {len(parsed_json['experiments'])} experiments in JSON")
                            return parsed_json
                        except json.JSONDecodeError as e:
                            print(f"     ❌ JSON parsing failed: {e}")
                            print(f"     First 500 chars of JSON: {json_str[:500]}")
                            return {}
                    else:
                        print(f"     ❌ No JSON found in response")
                        print(f"     First 500 chars: {response_text[:500]}")

            elif response.status_code == 400 and 'context' in response.text.lower():
                # Context length exceeded error
                print(f"\n  ❌ Context length exceeded!")
                print(f"     Error: {response.text[:200]}")

                if retry_count < 2:
                    print(f"\n  🔄 Retrying with more aggressive truncation (attempt {retry_count + 2}/3)...")
                    # Return empty to trigger fallback in parent function
                    return {'context_exceeded': True, 'retry_count': retry_count + 1}
                else:
                    print(f"\n  ⚠️ Max retries reached. Falling back to pattern extraction only.")
                    return {}
            else:
                print(f"\n  ❌ API Error {response.status_code}: {response.text[:200]}")
                return {}

        except Exception as e:
            print(f"\n  ❌ Error calling Gemini API: {e}")
            return {}

    def _parse_llm_experiment(self, exp_data: Dict, exp_num: int) -> Experiment:
        """Parse LLM response into Experiment object"""
        print(f"    📋 Parsing experiment {exp_num}: Type={type(exp_data)}, Keys={list(exp_data.keys()) if isinstance(exp_data, dict) else 'Not a dict'}")

        try:
            # Parse conditions
            cond_data = exp_data.get('conditions', {})
            conditions = ExperimentalCondition(
                temperature=cond_data.get('temperature'),
                soaking_time=cond_data.get('soaking_time'),
                heating_rate=cond_data.get('heating_rate'),
                cooling_rate=cond_data.get('cooling_rate'),
                atmosphere=cond_data.get('atmosphere'),
                particle_size=cond_data.get('particle_size'),
                additives=cond_data.get('additives'),
                green_density=cond_data.get('green_density')
            )

            # Parse results
            res_data = exp_data.get('results', {})
            results = ExperimentalResult(
                linear_shrinkage=res_data.get('linear_shrinkage'),
                volumetric_shrinkage=res_data.get('volumetric_shrinkage'),
                final_density=res_data.get('final_density'),
                grain_size=res_data.get('grain_size'),
                porosity=res_data.get('porosity'),
                flexural_strength=res_data.get('flexural_strength'),
                hardness=res_data.get('hardness'),
                fracture_toughness=res_data.get('fracture_toughness')
            )

            return Experiment(
                exp_id=exp_data.get('experiment_id', f'L{exp_num}'),
                conditions=conditions,
                results=results,
                source_location=exp_data.get('source', 'LLM extraction'),
                confidence_score=0.85
            )

        except Exception as e:
            print(f"Error parsing LLM experiment: {e}")
            return None

    def _merge_experiments(self, *experiment_lists) -> List[Experiment]:
        """Merge experiments from different sources and remove obvious duplicates only"""
        all_experiments = []
        seen_experiments = set()

        for exp_list in experiment_lists:
            for exp in exp_list:
                # Create a unique identifier for each experiment
                # Use exp_id and source to differentiate
                exp_id = exp.exp_id
                source = exp.source_location

                # Build a hash that's more permissive
                hash_parts = [exp_id, source]

                # Add key values if they exist
                if exp.conditions.temperature:
                    hash_parts.append(f"T{exp.conditions.temperature.get('value')}")
                if exp.conditions.soaking_time:
                    hash_parts.append(f"t{exp.conditions.soaking_time.get('value')}")
                if exp.results.linear_shrinkage:
                    hash_parts.append(f"S{exp.results.linear_shrinkage.get('value')}")
                if exp.results.final_density:
                    hash_parts.append(f"D{exp.results.final_density.get('value')}")

                # Create hash from all parts
                exp_hash = tuple(hash_parts)

                # Add if not seen
                if exp_hash not in seen_experiments:
                    seen_experiments.add(exp_hash)
                    all_experiments.append(exp)
                    print(f"     ✅ Added experiment: {exp_id} from {source}")
                else:
                    print(f"     ⚠️ Skipped duplicate: {exp_id} from {source}")

        # Sort by confidence score
        all_experiments.sort(key=lambda x: x.confidence_score, reverse=True)

        print(f"\n  📊 Experiment merging complete:")
        print(f"     Input: {sum(len(l) for l in experiment_lists)} experiments")
        print(f"     Output: {len(all_experiments)} unique experiments")
        print(f"     Removed: {sum(len(l) for l in experiment_lists) - len(all_experiments)} duplicates")

        return all_experiments

    def export_to_correlation_format(self, experiments: List[Experiment], output_path: str):
        """Export experiments to CSV format ready for correlation analysis"""
        data = []

        for exp in experiments:
            row = {
                'exp_id': exp.exp_id,
                'temperature_C': exp.conditions.temperature.get('value') if exp.conditions.temperature else None,
                'soaking_time_h': exp.conditions.soaking_time.get('value') if exp.conditions.soaking_time else None,
                'heating_rate_C_min': exp.conditions.heating_rate.get('value') if exp.conditions.heating_rate else None,
                'particle_size_um': exp.conditions.particle_size.get('value') if exp.conditions.particle_size else None,
                'linear_shrinkage_pct': exp.results.linear_shrinkage.get('value') if exp.results.linear_shrinkage else None,
                'final_density_pct': exp.results.final_density.get('value') if exp.results.final_density else None,
                'grain_size_um': exp.results.grain_size.get('value') if exp.results.grain_size else None,
                'confidence': exp.confidence_score,
                'source': exp.source_location
            }

            # Add additive information if present
            if exp.conditions.additives:
                for i, additive in enumerate(exp.conditions.additives[:3]):  # Max 3 additives
                    row[f'additive_{i+1}_name'] = additive.get('name')
                    row[f'additive_{i+1}_amount'] = additive.get('amount')

            data.append(row)

        # Create DataFrame and save
        df = pd.DataFrame(data)
        df.to_csv(output_path, index=False)

        return df


# Utility function for testing
def test_extraction(pdf_path: str):
    """Test the extraction system with a single PDF"""
    extractor = CorrelationExtractor()
    results = extractor.extract_from_pdf(pdf_path)

    print(f"Extracted {results['total_experiments']} experiments from {results['file_name']}")
    print(f"Extraction methods breakdown: {results['extraction_metadata']}")

    # Show first few experiments
    for exp in results['experiments'][:3]:
        print(f"\nExperiment {exp.exp_id}:")
        print(f"  Conditions: Temp={exp.conditions.temperature}, Time={exp.conditions.soaking_time}")
        print(f"  Results: Shrinkage={exp.results.linear_shrinkage}, Density={exp.results.final_density}")
        print(f"  Confidence: {exp.confidence_score}")

    return results