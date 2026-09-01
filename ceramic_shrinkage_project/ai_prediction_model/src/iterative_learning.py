#!/usr/bin/env python3
"""
Iterative Learning System for Ceramic Shrinkage Optimization
Allows continuous improvement through lab feedback integration
"""

import pandas as pd
import numpy as np
from pathlib import Path
import joblib
import json
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

from prediction_api import CeramicShrinkagePredictor, ProcessingParameters, PredictionResult


class IterativeLearningSystem:
    """
    Iterative learning system that improves predictions based on lab results
    Implements a feedback loop: Predict → Test in Lab → Learn → Improve
    """

    def __init__(self, base_path="/Users/sarpcnkr/Desktop/Bitirme"):
        self.base_path = Path(base_path)
        self.feedback_path = self.base_path / "ai_prediction_model/feedback_data"
        self.feedback_path.mkdir(exist_ok=True)

        self.predictor = CeramicShrinkagePredictor()
        self.predictor.load_model()

        self.iteration_count = self.load_iteration_count()
        self.lab_results = self.load_lab_results()
        self.performance_history = self.load_performance_history()

    def load_iteration_count(self) -> int:
        """Load the current iteration count"""
        count_file = self.feedback_path / "iteration_count.json"
        if count_file.exists():
            with open(count_file, 'r') as f:
                data = json.load(f)
                return data.get('count', 0)
        return 0

    def save_iteration_count(self):
        """Save the current iteration count"""
        count_file = self.feedback_path / "iteration_count.json"
        with open(count_file, 'w') as f:
            json.dump({'count': self.iteration_count}, f)

    def load_lab_results(self) -> pd.DataFrame:
        """Load historical lab results"""
        lab_file = self.feedback_path / "lab_results.csv"
        if lab_file.exists():
            return pd.read_csv(lab_file)
        else:
            # Create empty dataframe with required columns
            columns = [
                'iteration', 'timestamp', 'temperature', 'soaking_time',
                'heating_rate', 'cooling_rate', 'particle_size', 'green_density',
                'final_density', 'atmosphere', 'has_additives',
                'predicted_shrinkage', 'actual_shrinkage', 'error', 'notes'
            ]
            return pd.DataFrame(columns=columns)

    def save_lab_results(self):
        """Save lab results to CSV"""
        lab_file = self.feedback_path / "lab_results.csv"
        self.lab_results.to_csv(lab_file, index=False)

    def load_performance_history(self) -> List[Dict]:
        """Load model performance history"""
        perf_file = self.feedback_path / "performance_history.json"
        if perf_file.exists():
            with open(perf_file, 'r') as f:
                return json.load(f)
        return []

    def save_performance_history(self):
        """Save performance history"""
        perf_file = self.feedback_path / "performance_history.json"
        with open(perf_file, 'w') as f:
            json.dump(self.performance_history, f, indent=2, default=str)

    def start_new_iteration(self) -> Dict:
        """
        Start a new iteration cycle
        Returns optimal parameters for lab testing
        """
        self.iteration_count += 1
        self.save_iteration_count()

        print(f"\n{'='*60}")
        print(f" ITERATION {self.iteration_count} - PARAMETER RECOMMENDATION")
        print(f"{'='*60}\n")

        # Get current optimal parameters
        optimization = self.predictor.optimize_parameters()

        if optimization['optimization_success']:
            optimal_params = optimization['optimal_parameters']
            predicted_shrinkage = optimization['predicted_shrinkage']

            # Consider uncertainty from previous errors
            if len(self.lab_results) > 0:
                recent_errors = self.lab_results.tail(5)['error'].abs().mean()
                confidence_interval = (
                    predicted_shrinkage - recent_errors,
                    predicted_shrinkage + recent_errors
                )
            else:
                confidence_interval = (predicted_shrinkage - 2, predicted_shrinkage + 2)

            recommendation = {
                'iteration': self.iteration_count,
                'timestamp': datetime.now().isoformat(),
                'parameters': optimal_params,
                'predicted_shrinkage': predicted_shrinkage,
                'confidence_interval': confidence_interval,
                'based_on_samples': len(self.lab_results)
            }

            # Display recommendation
            print("🎯 RECOMMENDED PARAMETERS FOR LAB TESTING:")
            print("-" * 40)
            print(f"Temperature:     {optimal_params['temperature']:.1f}°C")
            print(f"Soaking Time:    {optimal_params['soaking_time']:.1f} hours")
            print(f"Heating Rate:    {optimal_params['heating_rate']:.1f}°C/min")
            print(f"Cooling Rate:    {optimal_params['cooling_rate']:.1f}°C/min")
            print(f"Particle Size:   {optimal_params['particle_size']:.2f} μm")
            print(f"Green Density:   {optimal_params['green_density']:.1f}%")
            print(f"Final Density:   {optimal_params['final_density']:.1f}%")
            print()
            print(f"📊 EXPECTED SHRINKAGE: {predicted_shrinkage:.2f}%")
            print(f"   Confidence: [{confidence_interval[0]:.2f}%, {confidence_interval[1]:.2f}%]")
            print()
            print("✅ Please test these parameters in the lab")
            print("   and report back with actual shrinkage value")

            # Save recommendation
            rec_file = self.feedback_path / f"recommendation_iter_{self.iteration_count}.json"
            with open(rec_file, 'w') as f:
                json.dump(recommendation, f, indent=2, default=str)

            return recommendation
        else:
            print("❌ Optimization failed")
            return None

    def add_lab_result(self, actual_shrinkage: float,
                       parameters: Optional[Dict] = None,
                       notes: str = "") -> Dict:
        """
        Add actual lab results for the current iteration
        This is where the learning happens!
        """
        # Load the latest recommendation if parameters not provided
        if parameters is None:
            rec_file = self.feedback_path / f"recommendation_iter_{self.iteration_count}.json"
            if rec_file.exists():
                with open(rec_file, 'r') as f:
                    rec_data = json.load(f)
                    parameters = rec_data['parameters']
                    predicted_shrinkage = rec_data['predicted_shrinkage']
            else:
                raise ValueError("No recommendation found for current iteration")
        else:
            # Make prediction for provided parameters
            params_obj = ProcessingParameters(**parameters)
            result = self.predictor.predict_shrinkage(params_obj)
            predicted_shrinkage = result.predicted_shrinkage

        # Calculate error
        error = actual_shrinkage - predicted_shrinkage

        # Add to lab results
        new_result = {
            'iteration': self.iteration_count,
            'timestamp': datetime.now().isoformat(),
            **parameters,
            'predicted_shrinkage': predicted_shrinkage,
            'actual_shrinkage': actual_shrinkage,
            'error': error,
            'notes': notes
        }

        self.lab_results = pd.concat([
            self.lab_results,
            pd.DataFrame([new_result])
        ], ignore_index=True)

        self.save_lab_results()

        # Display feedback
        print(f"\n{'='*60}")
        print(f" LAB RESULT RECORDED - ITERATION {self.iteration_count}")
        print(f"{'='*60}\n")
        print(f"Predicted Shrinkage: {predicted_shrinkage:.2f}%")
        print(f"Actual Shrinkage:    {actual_shrinkage:.2f}%")
        print(f"Error:               {error:+.2f}%")
        print()

        if abs(error) < 0.5:
            print("🎉 Excellent! Prediction very accurate (< 0.5% error)")
        elif abs(error) < 1.0:
            print("✅ Good! Prediction accurate (< 1% error)")
        elif abs(error) < 2.0:
            print("📊 Acceptable prediction (< 2% error)")
        else:
            print("⚠️ Significant deviation - model will learn from this")

        return new_result

    def retrain_with_feedback(self, min_samples: int = 5):
        """
        Retrain the model incorporating lab feedback
        This creates an improved model based on real results
        """
        if len(self.lab_results) < min_samples:
            print(f"Need at least {min_samples} lab results to retrain")
            print(f"Currently have: {len(self.lab_results)}")
            return False

        print(f"\n{'='*60}")
        print(" RETRAINING MODEL WITH LAB FEEDBACK")
        print(f"{'='*60}\n")

        # Prepare training data from lab results
        feature_columns = [
            'temperature', 'soaking_time', 'heating_rate', 'cooling_rate',
            'particle_size', 'green_density', 'final_density'
        ]

        X_lab = self.lab_results[feature_columns]
        y_lab = self.lab_results['actual_shrinkage']

        # Load original training data
        original_data = pd.read_csv(
            self.base_path / "ai_prediction_model/data/ml_ready_dataset.csv"
        )

        # Combine original and lab data (lab data weighted higher)
        # Give more weight to recent lab results
        lab_weight = min(3, 1 + len(self.lab_results) / 10)  # Adaptive weighting

        print(f"📊 Training data:")
        print(f"   Original samples: {len(original_data)}")
        print(f"   Lab samples: {len(self.lab_results)} (weight: {lab_weight:.1f}x)")

        # Create weighted dataset
        X_combined = pd.concat([original_data.drop('target_shrinkage', axis=1)] +
                               [X_lab] * int(lab_weight), ignore_index=True)
        y_combined = pd.concat([original_data['target_shrinkage']] +
                               [y_lab] * int(lab_weight), ignore_index=True)

        # Retrain the model
        from ml_models import ShrinkagePredictionModels

        model_trainer = ShrinkagePredictionModels()
        results, _, _ = model_trainer.train_all_models(X_combined, y_combined)

        # Calculate improvement
        if len(self.performance_history) > 0:
            prev_r2 = self.performance_history[-1]['r2_score']
            new_r2 = results[model_trainer.best_model]['r2_score']
            improvement = new_r2 - prev_r2

            print(f"\n📈 Performance improvement: {improvement:+.3f} R²")
            if improvement > 0:
                print("   ✅ Model improved with lab data!")
            else:
                print("   ⚠️ Model performance unchanged or decreased")

        # Save performance history
        self.performance_history.append({
            'iteration': self.iteration_count,
            'timestamp': datetime.now().isoformat(),
            'samples_used': len(X_combined),
            'lab_samples': len(self.lab_results),
            'model': model_trainer.best_model,
            'r2_score': results[model_trainer.best_model]['r2_score'],
            'rmse': results[model_trainer.best_model]['rmse']
        })
        self.save_performance_history()

        # Reload the improved model
        self.predictor.load_model()

        print("\n✅ Model retrained and updated with lab feedback")
        return True

    def analyze_learning_progress(self):
        """
        Analyze how well the system is learning from feedback
        """
        if len(self.lab_results) == 0:
            print("No lab results available yet")
            return

        print(f"\n{'='*60}")
        print(" LEARNING PROGRESS ANALYSIS")
        print(f"{'='*60}\n")

        # Calculate metrics
        recent_results = self.lab_results.tail(10)
        all_time_mae = self.lab_results['error'].abs().mean()
        recent_mae = recent_results['error'].abs().mean()

        print(f"📊 PREDICTION ACCURACY:")
        print(f"   All-time MAE: {all_time_mae:.2f}%")
        print(f"   Recent MAE:   {recent_mae:.2f}%")

        if len(self.lab_results) >= 5:
            # Trend analysis
            errors = self.lab_results['error'].abs()
            first_half_mae = errors.head(len(errors)//2).mean()
            second_half_mae = errors.tail(len(errors)//2).mean()

            improvement = first_half_mae - second_half_mae

            print(f"\n📈 LEARNING TREND:")
            if improvement > 0:
                print(f"   ✅ Improving! Error reduced by {improvement:.2f}%")
            else:
                print(f"   ⚠️ Need more diverse samples for improvement")

        # Parameter influence
        print(f"\n🔍 PARAMETER INSIGHTS FROM LAB:")
        correlations = self.lab_results[[
            'temperature', 'soaking_time', 'heating_rate', 'actual_shrinkage'
        ]].corr()['actual_shrinkage'].drop('actual_shrinkage')

        for param, corr in correlations.abs().sort_values(ascending=False).items():
            direction = "increases" if correlations[param] > 0 else "decreases"
            print(f"   {param}: {direction} shrinkage (r={corr:.3f})")

        # Best lab result so far
        best_result = self.lab_results.loc[self.lab_results['actual_shrinkage'].idxmin()]
        print(f"\n🏆 BEST LAB RESULT:")
        print(f"   Shrinkage: {best_result['actual_shrinkage']:.2f}%")
        print(f"   Temperature: {best_result['temperature']:.0f}°C")
        print(f"   Soaking time: {best_result['soaking_time']:.1f}h")
        print(f"   Achieved in iteration: {int(best_result['iteration'])}")

    def export_learning_report(self) -> str:
        """
        Export a comprehensive learning report
        """
        report_file = self.feedback_path / f"learning_report_iter_{self.iteration_count}.json"

        report = {
            'iteration': self.iteration_count,
            'timestamp': datetime.now().isoformat(),
            'total_lab_tests': len(self.lab_results),
            'performance_history': self.performance_history,
            'best_result': {
                'shrinkage': float(self.lab_results['actual_shrinkage'].min())
                             if len(self.lab_results) > 0 else None,
                'parameters': self.lab_results.loc[
                    self.lab_results['actual_shrinkage'].idxmin()
                ].to_dict() if len(self.lab_results) > 0 else None
            },
            'learning_metrics': {
                'mae': float(self.lab_results['error'].abs().mean())
                       if len(self.lab_results) > 0 else None,
                'rmse': float(np.sqrt((self.lab_results['error'] ** 2).mean()))
                        if len(self.lab_results) > 0 else None
            }
        }

        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)

        print(f"📄 Learning report saved to: {report_file}")
        return str(report_file)


def interactive_session():
    """
    Interactive session for iterative learning
    """
    system = IterativeLearningSystem()

    while True:
        print(f"\n{'='*60}")
        print(" ITERATIVE LEARNING SYSTEM")
        print(f"{'='*60}")
        print(f" Current Iteration: {system.iteration_count}")
        print(f" Lab Results Collected: {len(system.lab_results)}")
        print(f"{'='*60}\n")
        print("1. Start New Iteration (Get Parameters for Lab)")
        print("2. Enter Lab Results")
        print("3. Retrain Model with Feedback")
        print("4. Analyze Learning Progress")
        print("5. Export Learning Report")
        print("6. Exit")
        print()

        choice = input("Select option (1-6): ").strip()

        if choice == '1':
            recommendation = system.start_new_iteration()

        elif choice == '2':
            try:
                actual = float(input("Enter actual shrinkage from lab (%): "))
                notes = input("Notes (optional): ").strip()
                system.add_lab_result(actual, notes=notes)

                # Ask if ready to retrain
                if len(system.lab_results) >= 5:
                    retrain = input("\nRetrain model with new data? (y/n): ").lower()
                    if retrain == 'y':
                        system.retrain_with_feedback()

            except ValueError:
                print("Invalid input. Please enter a number.")

        elif choice == '3':
            system.retrain_with_feedback()

        elif choice == '4':
            system.analyze_learning_progress()

        elif choice == '5':
            system.export_learning_report()

        elif choice == '6':
            print("\nExiting iterative learning system")
            break

        else:
            print("Invalid choice. Please select 1-6")


if __name__ == "__main__":
    print("🚀 Starting Iterative Learning System")
    interactive_session()