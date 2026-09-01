#!/usr/bin/env python3
"""
Prediction API and Interface for Ceramic Shrinkage Optimization
Provides easy-to-use interface for predicting and optimizing ceramic shrinkage
"""

import pandas as pd
import numpy as np
from pathlib import Path
import joblib
import json
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Union
import warnings
warnings.filterwarnings('ignore')

@dataclass
class ProcessingParameters:
    """Data class for ceramic processing parameters"""
    temperature: float = 1200.0           # °C
    soaking_time: float = 2.0             # hours
    heating_rate: float = 10.0            # °C/min
    cooling_rate: float = 10.0            # °C/min
    particle_size: float = 1.0            # μm
    green_density: float = 65.0           # % theoretical
    final_density: float = 95.0           # % theoretical
    atmosphere: str = "air"               # air, nitrogen, vacuum
    has_additives: bool = False           # presence of additives

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)

@dataclass
class PredictionResult:
    """Data class for prediction results"""
    predicted_shrinkage: float
    confidence_interval: Optional[tuple] = None
    model_used: str = "best"
    parameters_used: Dict = None

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)

class CeramicShrinkagePredictor:
    """Main API for ceramic shrinkage prediction and optimization"""

    def __init__(self, base_path="/Users/sarpcnkr/Desktop/Bitirme"):
        self.base_path = Path(base_path)
        self.models_path = self.base_path / "ai_prediction_model/models"

        self.model = None
        self.scaler = None
        self.feature_names = []
        self.best_model_name = None
        self.is_loaded = False

    def load_model(self):
        """Load the trained model for predictions"""

        try:
            # Load model info
            info_file = self.models_path / "model_info.joblib"
            if not info_file.exists():
                raise FileNotFoundError("Trained model not found. Please train models first.")

            model_info = joblib.load(info_file)
            self.best_model_name = model_info['best_model_name']
            self.feature_names = model_info['feature_names']

            # Load the best model
            model_file = self.models_path / f"{self.best_model_name}_model.joblib"
            self.model = joblib.load(model_file)

            # Load scaler if needed (for neural network)
            if self.best_model_name == 'neural_network':
                scaler_file = self.models_path / f"{self.best_model_name}_scaler.joblib"
                if scaler_file.exists():
                    self.scaler = joblib.load(scaler_file)

            self.is_loaded = True
            print(f"✅ Loaded {self.best_model_name} model successfully")

        except Exception as e:
            print(f"❌ Error loading model: {e}")
            raise

    def _parameters_to_features(self, params: Union[ProcessingParameters, Dict]) -> Dict:
        """Convert parameters to model features"""

        if isinstance(params, ProcessingParameters):
            param_dict = params.to_dict()
        else:
            param_dict = params.copy()

        # Create feature dictionary
        features = {}

        # Direct mappings
        feature_mapping = {
            'temperature': param_dict.get('temperature', 1200),
            'soaking_time': param_dict.get('soaking_time', 2.0),
            'heating_rate': param_dict.get('heating_rate', 10.0),
            'cooling_rate': param_dict.get('cooling_rate', 10.0),
            'particle_size': param_dict.get('particle_size', 1.0),
            'green_density': param_dict.get('green_density', 65.0),
            'final_density': param_dict.get('final_density', 95.0),
            'has_additives': 1 if param_dict.get('has_additives', False) else 0
        }

        # Add engineered features
        temp = feature_mapping['temperature']
        time = feature_mapping['soaking_time']
        heat_rate = feature_mapping['heating_rate']
        cool_rate = feature_mapping['cooling_rate']

        feature_mapping.update({
            'temp_time_interaction': temp * time,
            'heating_cooling_ratio': heat_rate / max(cool_rate, 0.1),
            'temp_efficiency': temp / max(time, 0.1)
        })

        # Handle atmosphere (one-hot encoding)
        atmosphere = param_dict.get('atmosphere', 'air').lower()
        atmosphere_options = ['air', 'nitrogen', 'vacuum', 'argon']

        for atm in atmosphere_options:
            features[f'atmosphere_{atm}'] = 1 if atmosphere == atm else 0

        # Add nan handling for missing atmosphere
        features['atmosphere_nan'] = 0

        # Map to actual feature names used in model
        final_features = {}
        for feature_name in self.feature_names:
            if feature_name in feature_mapping:
                final_features[feature_name] = feature_mapping[feature_name]
            elif feature_name in features:
                final_features[feature_name] = features[feature_name]
            else:
                final_features[feature_name] = 0  # Default value

        return final_features

    def predict_shrinkage(self, parameters: Union[ProcessingParameters, Dict]) -> PredictionResult:
        """Predict shrinkage for given parameters"""

        if not self.is_loaded:
            self.load_model()

        # Convert parameters to features
        features = self._parameters_to_features(parameters)

        # Create feature array
        feature_array = np.array([features[name] for name in self.feature_names]).reshape(1, -1)

        # Apply scaling if needed
        if self.scaler is not None:
            feature_array = self.scaler.transform(feature_array)

        # Make prediction
        prediction = self.model.predict(feature_array)[0]

        # Create result
        result = PredictionResult(
            predicted_shrinkage=float(prediction),
            model_used=self.best_model_name,
            parameters_used=features
        )

        return result

    def optimize_parameters(self,
                          target_shrinkage: Optional[float] = None,
                          constraints: Optional[Dict] = None) -> Dict:
        """Optimize parameters for minimum shrinkage or target shrinkage"""

        if not self.is_loaded:
            self.load_model()

        from scipy.optimize import minimize, differential_evolution

        # Define parameter bounds
        bounds = {
            'temperature': (800, 1800),
            'soaking_time': (0.5, 8.0),
            'heating_rate': (1, 30),
            'cooling_rate': (1, 30),
            'particle_size': (0.1, 5.0),
            'green_density': (55, 75),
            'final_density': (85, 98)
        }

        # Apply user constraints
        if constraints:
            for param, (min_val, max_val) in constraints.items():
                if param in bounds:
                    bounds[param] = (max(bounds[param][0], min_val),
                                   min(bounds[param][1], max_val))

        # Parameter names for optimization
        opt_params = ['temperature', 'soaking_time', 'heating_rate', 'cooling_rate',
                      'particle_size', 'green_density', 'final_density']
        opt_bounds = [bounds[param] for param in opt_params]

        def objective(x):
            """Objective function for optimization"""
            params = dict(zip(opt_params, x))
            params['atmosphere'] = 'air'  # Default atmosphere
            params['has_additives'] = False  # Default no additives

            result = self.predict_shrinkage(params)

            if target_shrinkage is not None:
                # Minimize difference from target
                return abs(result.predicted_shrinkage - target_shrinkage)
            else:
                # Minimize shrinkage
                return result.predicted_shrinkage

        # Run optimization
        result = differential_evolution(
            objective,
            opt_bounds,
            seed=42,
            maxiter=300,
            polish=True
        )

        if result.success:
            optimal_params = dict(zip(opt_params, result.x))
            optimal_params['atmosphere'] = 'air'
            optimal_params['has_additives'] = False

            # Get prediction for optimal parameters
            pred_result = self.predict_shrinkage(optimal_params)

            return {
                'optimal_parameters': optimal_params,
                'predicted_shrinkage': pred_result.predicted_shrinkage,
                'optimization_success': True,
                'target_shrinkage': target_shrinkage
            }
        else:
            return {
                'optimization_success': False,
                'message': 'Optimization failed to converge'
            }

    def batch_predict(self, parameter_list: List[Union[ProcessingParameters, Dict]]) -> List[PredictionResult]:
        """Predict shrinkage for multiple parameter sets"""

        results = []
        for params in parameter_list:
            result = self.predict_shrinkage(params)
            results.append(result)

        return results

    def parameter_sensitivity(self, base_parameters: Union[ProcessingParameters, Dict],
                            variation_percent: float = 10.0) -> Dict:
        """Analyze parameter sensitivity around base parameters"""

        if isinstance(base_parameters, ProcessingParameters):
            base_params = base_parameters.to_dict()
        else:
            base_params = base_parameters.copy()

        # Get base prediction
        base_result = self.predict_shrinkage(base_params)
        base_shrinkage = base_result.predicted_shrinkage

        sensitivity_results = {}

        # Test each parameter
        numeric_params = ['temperature', 'soaking_time', 'heating_rate', 'cooling_rate',
                         'particle_size', 'green_density', 'final_density']

        for param in numeric_params:
            if param in base_params:
                original_value = base_params[param]
                variation = original_value * (variation_percent / 100)

                # Test positive variation
                test_params_pos = base_params.copy()
                test_params_pos[param] = original_value + variation
                result_pos = self.predict_shrinkage(test_params_pos)

                # Test negative variation
                test_params_neg = base_params.copy()
                test_params_neg[param] = original_value - variation
                result_neg = self.predict_shrinkage(test_params_neg)

                # Calculate sensitivity
                sensitivity = (result_pos.predicted_shrinkage - result_neg.predicted_shrinkage) / (2 * variation)

                sensitivity_results[param] = {
                    'sensitivity': sensitivity,
                    'positive_change': result_pos.predicted_shrinkage - base_shrinkage,
                    'negative_change': result_neg.predicted_shrinkage - base_shrinkage
                }

        return sensitivity_results

    def generate_recommendations(self, num_recommendations: int = 5) -> List[Dict]:
        """Generate multiple parameter recommendations for low shrinkage"""

        recommendations = []

        for i in range(num_recommendations):
            # Use different random seeds for diversity
            np.random.seed(i + 42)

            # Generate random starting parameters within reasonable ranges
            random_params = {
                'temperature': np.random.uniform(1000, 1600),
                'soaking_time': np.random.uniform(1, 6),
                'heating_rate': np.random.uniform(5, 25),
                'cooling_rate': np.random.uniform(5, 25),
                'particle_size': np.random.uniform(0.5, 3.0),
                'green_density': np.random.uniform(60, 70),
                'final_density': np.random.uniform(90, 96),
                'atmosphere': np.random.choice(['air', 'nitrogen']),
                'has_additives': np.random.choice([True, False])
            }

            # Optimize from this starting point
            opt_result = self.optimize_parameters()

            if opt_result['optimization_success']:
                recommendations.append({
                    'recommendation_id': i + 1,
                    'parameters': opt_result['optimal_parameters'],
                    'predicted_shrinkage': opt_result['predicted_shrinkage']
                })

        # Sort by predicted shrinkage
        recommendations.sort(key=lambda x: x['predicted_shrinkage'])

        return recommendations[:num_recommendations]

    def save_prediction_report(self, parameters: Union[ProcessingParameters, Dict],
                             filename: str = "prediction_report.json"):
        """Save detailed prediction report"""

        # Get prediction
        pred_result = self.predict_shrinkage(parameters)

        # Get sensitivity analysis
        sensitivity = self.parameter_sensitivity(parameters)

        # Get optimization suggestion
        optimization = self.optimize_parameters()

        # Create comprehensive report
        report = {
            'input_parameters': parameters.to_dict() if isinstance(parameters, ProcessingParameters) else parameters,
            'prediction': pred_result.to_dict(),
            'sensitivity_analysis': sensitivity,
            'optimization_suggestion': optimization,
            'model_info': {
                'model_type': self.best_model_name,
                'features_used': self.feature_names
            }
        }

        # Save report
        results_path = self.base_path / "ai_prediction_model/results"
        results_path.mkdir(exist_ok=True)

        report_file = results_path / filename
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)

        print(f"📄 Prediction report saved: {report_file}")

        return report

def create_example_usage():
    """Create example usage script"""

    example_code = '''
# Example Usage of Ceramic Shrinkage Predictor

from prediction_api import CeramicShrinkagePredictor, ProcessingParameters

# Initialize predictor
predictor = CeramicShrinkagePredictor()
predictor.load_model()

# Example 1: Predict shrinkage for specific parameters
params = ProcessingParameters(
    temperature=1400,      # °C
    soaking_time=2.0,      # hours
    heating_rate=10,       # °C/min
    cooling_rate=10,       # °C/min
    atmosphere="air",
    has_additives=False
)

result = predictor.predict_shrinkage(params)
print(f"Predicted shrinkage: {result.predicted_shrinkage:.2f}%")

# Example 2: Optimize for minimum shrinkage
optimization = predictor.optimize_parameters()
print(f"Optimal parameters: {optimization['optimal_parameters']}")
print(f"Minimum shrinkage: {optimization['predicted_shrinkage']:.2f}%")

# Example 3: Optimize for target shrinkage
target_opt = predictor.optimize_parameters(target_shrinkage=5.0)
print(f"Parameters for 5% shrinkage: {target_opt['optimal_parameters']}")

# Example 4: Sensitivity analysis
sensitivity = predictor.parameter_sensitivity(params)
for param, sens in sensitivity.items():
    print(f"{param}: {sens['sensitivity']:.4f} shrinkage change per unit")

# Example 5: Generate recommendations
recommendations = predictor.generate_recommendations(3)
for i, rec in enumerate(recommendations, 1):
    print(f"Recommendation {i}: {rec['predicted_shrinkage']:.2f}% shrinkage")
'''

    # Save example
    example_file = Path("/Users/sarpcnkr/Desktop/Bitirme/ai_prediction_model/example_usage.py")
    with open(example_file, 'w') as f:
        f.write(example_code)

    print(f"📄 Example usage saved: {example_file}")

def main():
    """Test the prediction API"""

    print("🧪 Testing Ceramic Shrinkage Prediction API")
    print("=" * 50)

    # Initialize predictor
    predictor = CeramicShrinkagePredictor()

    try:
        predictor.load_model()

        # Test prediction
        test_params = ProcessingParameters(
            temperature=1300,
            soaking_time=2.5,
            heating_rate=8,
            cooling_rate=12,
            atmosphere="air"
        )

        result = predictor.predict_shrinkage(test_params)
        print(f"✅ Test prediction: {result.predicted_shrinkage:.3f}% shrinkage")

        # Test optimization
        opt_result = predictor.optimize_parameters()
        if opt_result['optimization_success']:
            print(f"✅ Optimization successful: {opt_result['predicted_shrinkage']:.3f}% minimum shrinkage")

        # Create example usage
        create_example_usage()

        print(f"\n🎉 Prediction API ready for use!")

    except FileNotFoundError:
        print("❌ Model not found. Please train models first.")
        print("   Run: python ai_prediction_model/src/data_preparation.py")
        print("   Then: python ai_prediction_model/src/ml_models.py")

if __name__ == "__main__":
    main()