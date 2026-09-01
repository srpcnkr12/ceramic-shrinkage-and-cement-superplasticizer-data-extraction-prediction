#!/usr/bin/env python3
"""
Optimization Engine for Minimum Shrinkage Prediction
Finds optimal ceramic sintering parameters to minimize shrinkage
"""

import numpy as np
import pandas as pd
from pathlib import Path
import joblib
from scipy.optimize import minimize, differential_evolution, basinhopping
from scipy.optimize import OptimizeResult
import warnings
warnings.filterwarnings('ignore')

class ShrinkageOptimizer:
    """Optimization engine to find parameters for minimum ceramic shrinkage"""

    def __init__(self, base_path="/Users/sarpcnkr/Desktop/Bitirme"):
        self.base_path = Path(base_path)
        self.models_path = self.base_path / "ai_prediction_model/models"
        self.results_path = self.base_path / "ai_prediction_model/results"
        self.results_path.mkdir(exist_ok=True)

        self.model = None
        self.scaler = None
        self.feature_names = []
        self.best_model_name = None

    def load_trained_model(self):
        """Load the best trained model for predictions"""

        print("📂 Loading trained AI model...")

        # Load model info
        info_file = self.models_path / "model_info.joblib"
        if not info_file.exists():
            raise FileNotFoundError("Model info not found. Train models first!")

        model_info = joblib.load(info_file)
        self.best_model_name = model_info['best_model_name']
        self.feature_names = model_info['feature_names']

        # Load the best model
        model_file = self.models_path / f"{self.best_model_name}_model.joblib"
        self.model = joblib.load(model_file)

        # Load scaler if needed
        if self.best_model_name == 'neural_network':
            scaler_file = self.models_path / f"{self.best_model_name}_scaler.joblib"
            self.scaler = joblib.load(scaler_file)

        print(f"✅ Loaded {self.best_model_name} model with {len(self.feature_names)} features")

    def define_parameter_bounds(self):
        """Define realistic bounds for ceramic sintering parameters"""

        # Realistic parameter ranges based on ceramic sintering literature
        bounds = {
            'temperature': (800, 1800),           # °C - typical sintering range
            'soaking_time': (0.5, 8.0),          # hours - practical range
            'heating_rate': (1, 30),             # °C/min - common rates
            'cooling_rate': (1, 30),             # °C/min - common rates
            'particle_size': (0.1, 5.0),         # μm - fine to coarse powders
            'green_density': (55, 75),           # % - practical green body density
            'final_density': (85, 98),           # % - target sintered density
            'temp_time_interaction': (400, 14400), # calculated from temp × time
            'heating_cooling_ratio': (0.5, 2.0), # ratio of heating/cooling rates
            'temp_efficiency': (100, 3600),      # temp/time ratio
            'has_additives': (0, 1),             # binary: 0 or 1
        }

        # Add atmosphere dummy variables (one-hot encoded)
        atmosphere_features = [f for f in self.feature_names if f.startswith('atmosphere_')]
        for atm_feature in atmosphere_features:
            bounds[atm_feature] = (0, 1)  # Binary encoding

        # Map to available features only
        feature_bounds = []
        for feature in self.feature_names:
            if feature in bounds:
                feature_bounds.append(bounds[feature])
            else:
                # Default bounds for unknown features
                feature_bounds.append((0, 100))

        return feature_bounds

    def predict_shrinkage(self, parameters):
        """Predict shrinkage for given parameters"""

        if self.model is None:
            raise ValueError("Model not loaded. Call load_trained_model() first.")

        # Convert to array if needed
        if isinstance(parameters, (list, np.ndarray)):
            param_dict = dict(zip(self.feature_names, parameters))
            param_array = np.array(parameters).reshape(1, -1)
        else:
            param_dict = parameters
            param_array = np.array([param_dict[f] for f in self.feature_names]).reshape(1, -1)

        # Apply scaling if needed
        if self.scaler is not None:
            param_array = self.scaler.transform(param_array)

        # Predict
        prediction = self.model.predict(param_array)[0]

        return prediction

    def objective_function(self, parameters):
        """Objective function to minimize (shrinkage)"""
        return self.predict_shrinkage(parameters)

    def constraint_function(self, parameters):
        """Constraint function for realistic parameter combinations"""

        constraints = []

        # Extract parameters
        param_dict = dict(zip(self.feature_names, parameters))

        # Physical constraint: temp_time_interaction should equal temp × time
        if all(f in param_dict for f in ['temperature', 'soaking_time', 'temp_time_interaction']):
            expected_interaction = param_dict['temperature'] * param_dict['soaking_time']
            interaction_diff = abs(param_dict['temp_time_interaction'] - expected_interaction)
            constraints.append(interaction_diff - 100)  # Allow some tolerance

        # Physical constraint: heating_cooling_ratio should match individual rates
        if all(f in param_dict for f in ['heating_rate', 'cooling_rate', 'heating_cooling_ratio']):
            expected_ratio = param_dict['heating_rate'] / param_dict['cooling_rate']
            ratio_diff = abs(param_dict['heating_cooling_ratio'] - expected_ratio)
            constraints.append(ratio_diff - 0.1)  # Small tolerance

        # Atmosphere constraint: only one atmosphere type should be active
        atmosphere_features = [f for f in self.feature_names if f.startswith('atmosphere_')]
        if atmosphere_features:
            atmosphere_sum = sum(param_dict[f] for f in atmosphere_features)
            constraints.append(abs(atmosphere_sum - 1.0) - 0.1)  # Should sum to ~1

        return constraints

    def optimize_for_minimum_shrinkage(self, method='differential_evolution'):
        """Find optimal parameters for minimum shrinkage"""

        print("🎯 Optimizing for Minimum Shrinkage...")
        print("=" * 50)

        bounds = self.define_parameter_bounds()

        if method == 'differential_evolution':
            # Global optimization using differential evolution
            result = differential_evolution(
                self.objective_function,
                bounds,
                seed=42,
                maxiter=300,
                popsize=15,
                atol=1e-4,
                polish=True
            )

        elif method == 'minimize':
            # Local optimization with multiple starting points
            best_result = None
            best_shrinkage = float('inf')

            for i in range(10):
                # Random starting point
                x0 = [np.random.uniform(low, high) for low, high in bounds]

                result = minimize(
                    self.objective_function,
                    x0,
                    method='L-BFGS-B',
                    bounds=bounds
                )

                if result.success and result.fun < best_shrinkage:
                    best_result = result
                    best_shrinkage = result.fun

            result = best_result

        elif method == 'basinhopping':
            # Basin hopping for global optimization
            x0 = [np.mean([low, high]) for low, high in bounds]

            result = basinhopping(
                self.objective_function,
                x0,
                niter=100,
                minimizer_kwargs={'method': 'L-BFGS-B', 'bounds': bounds}
            )

        if result is None or not hasattr(result, 'x'):
            raise ValueError("Optimization failed")

        # Extract optimal parameters
        optimal_params = dict(zip(self.feature_names, result.x))
        predicted_shrinkage = result.fun

        print(f"✅ Optimization Complete!")
        print(f"   Method: {method}")
        print(f"   Predicted Minimum Shrinkage: {predicted_shrinkage:.3f}%")

        return optimal_params, predicted_shrinkage

    def multi_objective_optimization(self, shrinkage_weight=0.7, density_weight=0.3):
        """Multi-objective optimization: minimize shrinkage while maximizing density"""

        print("🎯 Multi-Objective Optimization (Shrinkage + Density)...")

        # Load density prediction model if available
        density_model = None
        try:
            # Try to load a model that can predict density
            # For now, use shrinkage model as proxy
            density_model = self.model
        except:
            print("   Note: Using shrinkage model as proxy for density optimization")
            density_model = self.model

        def multi_objective_function(parameters):
            """Combined objective: minimize shrinkage, maximize density"""

            shrinkage_pred = self.predict_shrinkage(parameters)

            # Assume inverse relationship between shrinkage and density (simplified)
            density_pred = 100 - shrinkage_pred  # Simplified relationship

            # Combined objective (lower is better)
            combined_objective = (shrinkage_weight * shrinkage_pred) - (density_weight * density_pred)

            return combined_objective

        bounds = self.define_parameter_bounds()

        result = differential_evolution(
            multi_objective_function,
            bounds,
            seed=42,
            maxiter=200,
            popsize=15
        )

        optimal_params = dict(zip(self.feature_names, result.x))
        predicted_shrinkage = self.predict_shrinkage(result.x)

        print(f"✅ Multi-Objective Optimization Complete!")
        print(f"   Predicted Shrinkage: {predicted_shrinkage:.3f}%")
        print(f"   Estimated Density: {100 - predicted_shrinkage:.1f}%")

        return optimal_params, predicted_shrinkage

    def parameter_sensitivity_analysis(self, base_params=None, variation_pct=0.1):
        """Analyze sensitivity of shrinkage to parameter changes"""

        print("🔍 Parameter Sensitivity Analysis...")

        if base_params is None:
            # Use optimized parameters as base
            base_params, _ = self.optimize_for_minimum_shrinkage()

        sensitivity_results = {}

        # Test each parameter
        for param_name in self.feature_names:
            if param_name.startswith('atmosphere_') or param_name == 'has_additives':
                continue  # Skip categorical variables

            # Get base prediction
            base_shrinkage = self.predict_shrinkage(base_params)

            # Test parameter variations
            sensitivities = []

            for variation in [-variation_pct, variation_pct]:
                test_params = base_params.copy()
                original_value = test_params[param_name]
                test_params[param_name] = original_value * (1 + variation)

                # Ensure bounds are respected
                bounds_dict = dict(zip(self.feature_names, self.define_parameter_bounds()))
                if param_name in bounds_dict:
                    low, high = bounds_dict[param_name]
                    test_params[param_name] = np.clip(test_params[param_name], low, high)

                # Predict with varied parameter
                varied_shrinkage = self.predict_shrinkage(test_params)
                shrinkage_change = varied_shrinkage - base_shrinkage

                sensitivities.append(shrinkage_change / variation)

            # Average sensitivity
            avg_sensitivity = np.mean(np.abs(sensitivities))
            sensitivity_results[param_name] = avg_sensitivity

        # Sort by sensitivity
        sorted_sensitivity = sorted(sensitivity_results.items(), key=lambda x: x[1], reverse=True)

        print(f"\n📊 Parameter Sensitivity (Shrinkage change per {variation_pct*100}% parameter change):")
        for param, sensitivity in sorted_sensitivity[:10]:
            print(f"  {param}: {sensitivity:.4f}% shrinkage change")

        return sensitivity_results

    def generate_optimization_report(self, save_to_file=True):
        """Generate comprehensive optimization report"""

        print("\n📋 Generating Optimization Report...")

        report_data = {}

        # 1. Single-objective optimization
        print("   Running single-objective optimization...")
        opt_params, min_shrinkage = self.optimize_for_minimum_shrinkage()
        report_data['single_objective'] = {
            'optimal_parameters': opt_params,
            'predicted_shrinkage': min_shrinkage
        }

        # 2. Multi-objective optimization
        print("   Running multi-objective optimization...")
        multi_opt_params, multi_shrinkage = self.multi_objective_optimization()
        report_data['multi_objective'] = {
            'optimal_parameters': multi_opt_params,
            'predicted_shrinkage': multi_shrinkage
        }

        # 3. Sensitivity analysis
        print("   Running sensitivity analysis...")
        sensitivity = self.parameter_sensitivity_analysis(opt_params)
        report_data['sensitivity_analysis'] = sensitivity

        # 4. Generate parameter recommendations
        recommendations = self.generate_parameter_recommendations()
        report_data['recommendations'] = recommendations

        if save_to_file:
            # Save report as JSON
            import json
            report_file = self.results_path / "optimization_report.json"
            with open(report_file, 'w') as f:
                json.dump(report_data, f, indent=2, default=str)

            # Save human-readable report
            self.save_readable_report(report_data)

            print(f"✅ Report saved to: {self.results_path}")

        return report_data

    def generate_parameter_recommendations(self, num_recommendations=5):
        """Generate multiple parameter recommendations"""

        print("   Generating parameter recommendations...")

        recommendations = []

        # Try different optimization starting points
        for i in range(num_recommendations):
            np.random.seed(i + 42)

            # Slightly different optimization setup
            bounds = self.define_parameter_bounds()

            result = differential_evolution(
                self.objective_function,
                bounds,
                seed=i + 42,
                maxiter=200,
                popsize=10
            )

            if result.success:
                params = dict(zip(self.feature_names, result.x))
                shrinkage = result.fun

                recommendations.append({
                    'parameters': params,
                    'predicted_shrinkage': shrinkage,
                    'recommendation_id': i + 1
                })

        # Sort by predicted shrinkage
        recommendations.sort(key=lambda x: x['predicted_shrinkage'])

        return recommendations[:num_recommendations]

    def save_readable_report(self, report_data):
        """Save human-readable optimization report"""

        report_file = self.results_path / "optimization_report.txt"

        with open(report_file, 'w') as f:
            f.write("=" * 80 + "\n")
            f.write(" CERAMIC SHRINKAGE OPTIMIZATION REPORT\n")
            f.write("=" * 80 + "\n\n")

            # Single-objective results
            f.write("🎯 MINIMUM SHRINKAGE OPTIMIZATION\n")
            f.write("-" * 40 + "\n")
            single_obj = report_data['single_objective']
            f.write(f"Predicted Minimum Shrinkage: {single_obj['predicted_shrinkage']:.3f}%\n\n")
            f.write("Optimal Parameters:\n")

            for param, value in single_obj['optimal_parameters'].items():
                if 'temperature' in param:
                    f.write(f"  {param}: {value:.1f}°C\n")
                elif 'time' in param:
                    f.write(f"  {param}: {value:.2f}h\n")
                elif 'rate' in param:
                    f.write(f"  {param}: {value:.1f}°C/min\n")
                elif param.startswith('atmosphere_'):
                    if value > 0.5:
                        f.write(f"  Atmosphere: {param.replace('atmosphere_', '')}\n")
                else:
                    f.write(f"  {param}: {value:.3f}\n")

            # Sensitivity analysis
            f.write(f"\n🔍 PARAMETER SENSITIVITY ANALYSIS\n")
            f.write("-" * 40 + "\n")
            sensitivity = report_data['sensitivity_analysis']
            sorted_sensitivity = sorted(sensitivity.items(), key=lambda x: x[1], reverse=True)

            f.write("Most Influential Parameters:\n")
            for param, sens in sorted_sensitivity[:5]:
                f.write(f"  {param}: {sens:.4f}\n")

            # Recommendations
            f.write(f"\n📋 ALTERNATIVE RECOMMENDATIONS\n")
            f.write("-" * 40 + "\n")
            recommendations = report_data['recommendations']

            for i, rec in enumerate(recommendations[:3], 1):
                f.write(f"\nOption {i} (Predicted Shrinkage: {rec['predicted_shrinkage']:.3f}%):\n")
                params = rec['parameters']
                if 'temperature' in params:
                    f.write(f"  Temperature: {params['temperature']:.1f}°C\n")
                if 'soaking_time' in params:
                    f.write(f"  Soaking Time: {params['soaking_time']:.2f}h\n")
                if 'heating_rate' in params:
                    f.write(f"  Heating Rate: {params['heating_rate']:.1f}°C/min\n")

def main():
    """Run the complete optimization pipeline"""

    print("🚀 Starting Shrinkage Optimization Pipeline")
    print("=" * 60)

    # Initialize optimizer
    optimizer = ShrinkageOptimizer()

    try:
        # Load trained model
        optimizer.load_trained_model()

        # Generate comprehensive report
        report = optimizer.generate_optimization_report()

        print("\n✅ Optimization completed successfully!")
        print(f"📄 Results saved in: {optimizer.results_path}")

        # Show key results
        min_shrinkage = report['single_objective']['predicted_shrinkage']
        print(f"\n🎯 KEY RESULT: Theoretical minimum shrinkage = {min_shrinkage:.3f}%")

    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        print("Please train ML models first by running ml_models.py")

if __name__ == "__main__":
    main()