#!/usr/bin/env python3
"""
Cement Superplasticizer Neural Network
Domain-specific neural network with physics-informed constraints
"""

import numpy as np
import csv
import json
from pathlib import Path

class SimpleNeuralNetwork:
    """Simple neural network for cement superplasticizer prediction"""

    def __init__(self, input_size, hidden_sizes=[64, 32], output_size=1, learning_rate=0.01):
        self.learning_rate = learning_rate

        # Initialize weights and biases
        layers = [input_size] + hidden_sizes + [output_size]
        self.weights = []
        self.biases = []

        for i in range(len(layers) - 1):
            # Xavier initialization
            w = np.random.randn(layers[i], layers[i+1]) * np.sqrt(2.0 / layers[i])
            b = np.zeros((1, layers[i+1]))
            self.weights.append(w)
            self.biases.append(b)

    def sigmoid(self, x):
        # Stable sigmoid
        return np.where(x >= 0,
                       1 / (1 + np.exp(-x)),
                       np.exp(x) / (1 + np.exp(x)))

    def sigmoid_derivative(self, x):
        s = self.sigmoid(x)
        return s * (1 - s)

    def relu(self, x):
        return np.maximum(0, x)

    def relu_derivative(self, x):
        return (x > 0).astype(float)

    def forward(self, X):
        """Forward pass"""
        self.activations = [X]
        self.z_values = []

        current_input = X

        for i in range(len(self.weights)):
            z = current_input @ self.weights[i] + self.biases[i]
            self.z_values.append(z)

            if i < len(self.weights) - 1:  # Hidden layers
                a = self.relu(z)
            else:  # Output layer
                a = z  # Linear activation for regression

            self.activations.append(a)
            current_input = a

        return self.activations[-1]

    def backward(self, X, y, output):
        """Backward pass"""
        m = X.shape[0]

        # Calculate gradients
        dW = [np.zeros_like(w) for w in self.weights]
        db = [np.zeros_like(b) for b in self.biases]

        # Output layer gradient
        dz = (output - y) / m

        # Backpropagate
        for i in range(len(self.weights) - 1, -1, -1):
            dW[i] = self.activations[i].T @ dz
            db[i] = np.sum(dz, axis=0, keepdims=True)

            if i > 0:  # Not input layer
                da = dz @ self.weights[i].T
                if i < len(self.weights) - 1:  # Hidden layers
                    dz = da * self.relu_derivative(self.z_values[i-1])
                else:
                    dz = da

        return dW, db

    def update_weights(self, dW, db):
        """Update weights and biases"""
        for i in range(len(self.weights)):
            self.weights[i] -= self.learning_rate * dW[i]
            self.biases[i] -= self.learning_rate * db[i]

    def train(self, X, y, epochs=1000, batch_size=32, verbose=True):
        """Train the neural network"""
        n_samples = X.shape[0]
        losses = []

        for epoch in range(epochs):
            # Shuffle data
            indices = np.random.permutation(n_samples)
            X_shuffled = X[indices]
            y_shuffled = y[indices]

            total_loss = 0

            # Mini-batch gradient descent
            for i in range(0, n_samples, batch_size):
                end_idx = min(i + batch_size, n_samples)
                X_batch = X_shuffled[i:end_idx]
                y_batch = y_shuffled[i:end_idx]

                # Forward pass
                output = self.forward(X_batch)

                # Calculate loss (MSE)
                loss = np.mean((output - y_batch) ** 2)
                total_loss += loss

                # Backward pass
                dW, db = self.backward(X_batch, y_batch, output)

                # Update weights
                self.update_weights(dW, db)

            avg_loss = total_loss / (n_samples // batch_size + 1)
            losses.append(avg_loss)

            if verbose and epoch % 100 == 0:
                print(f"  Epoch {epoch:4d}: Loss = {avg_loss:.6f}")

        return losses

    def predict(self, X):
        """Make predictions"""
        return self.forward(X)

class CementNeuralNetwork:
    """Cement-specific neural network with domain constraints"""

    def __init__(self):
        self.dataset_path = "ml_datasets/hybrid_cement_superplasticizer_ml_ready.csv"
        self.model = None
        self.feature_stats = {}

        # Cement domain constraints
        self.domain_constraints = {
            'slump_flow': {
                'min': 50,    # mm
                'max': 500,   # mm
                'typical_range': (100, 300)
            },
            'yield_stress': {
                'min': 0,     # Pa
                'max': 1000,  # Pa
                'typical_range': (10, 100)
            }
        }

    def load_and_preprocess_data(self, target='slump_flow'):
        """Load and preprocess data for specific target"""
        print(f"📊 Loading data for target: {target}")

        data = []
        with open(self.dataset_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append(row)

        # Feature engineering for cement domain
        input_features = [
            'molecular_weight', 'side_chain_length', 'dosage',
            'water_cement_ratio', 'temperature'
        ]

        # Extract clean samples
        X_list = []
        y_list = []

        def safe_float(val):
            try:
                return float(val) if val and val != 'None' and val != '' else None
            except:
                return None

        for sample in data:
            # Get target value
            target_val = safe_float(sample.get(target))
            if target_val is None:
                continue

            # Apply domain constraints
            constraints = self.domain_constraints.get(target, {})
            if 'min' in constraints and target_val < constraints['min']:
                continue
            if 'max' in constraints and target_val > constraints['max']:
                continue

            # Get input features
            features = []
            all_valid = True

            for feature in input_features:
                feat_val = safe_float(sample.get(feature))
                if feat_val is None:
                    all_valid = False
                    break
                features.append(feat_val)

            if all_valid:
                X_list.append(features)
                y_list.append([target_val])  # Make it 2D for consistency

        if len(X_list) < 10:
            print(f"  ❌ Insufficient data: {len(X_list)} samples")
            return None, None, None

        X = np.array(X_list)
        y = np.array(y_list)

        print(f"  ✅ Prepared {len(X)} samples")
        print(f"  📊 Features: {len(input_features)}")
        print(f"  🎯 Target range: {y.min():.2f} - {y.max():.2f}")

        # Normalize features
        X_mean = np.mean(X, axis=0)
        X_std = np.std(X, axis=0)
        X_std[X_std == 0] = 1  # Avoid division by zero

        X_normalized = (X - X_mean) / X_std

        # Store normalization stats
        self.feature_stats = {
            'mean': X_mean,
            'std': X_std,
            'feature_names': input_features
        }

        return X_normalized, y, input_features

    def create_domain_specific_model(self, input_size):
        """Create cement domain-specific neural network"""
        print("🧠 Creating domain-specific neural network...")

        # Architecture designed for cement properties
        # - Input layer: polymer and experimental parameters
        # - Hidden layers: capture non-linear material interactions
        # - Output layer: predict specific cement property

        hidden_sizes = [128, 64, 32]  # Deeper network for complex material science
        learning_rate = 0.001  # Conservative learning rate for stability

        self.model = SimpleNeuralNetwork(
            input_size=input_size,
            hidden_sizes=hidden_sizes,
            output_size=1,
            learning_rate=learning_rate
        )

        print(f"  ✅ Model architecture: {input_size} → {' → '.join(map(str, hidden_sizes))} → 1")
        return self.model

    def train_with_domain_knowledge(self, X, y, target_name, epochs=2000):
        """Train model with cement domain knowledge"""
        print(f"🏋️ Training model for {target_name}...")

        # Split data
        n_train = int(0.8 * len(X))
        indices = np.random.permutation(len(X))

        X_train = X[indices[:n_train]]
        y_train = y[indices[:n_train]]
        X_val = X[indices[n_train:]]
        y_val = y[indices[n_train:]]

        print(f"  📊 Training: {len(X_train)} samples")
        print(f"  🧪 Validation: {len(X_val)} samples")

        # Train model
        losses = self.model.train(X_train, y_train, epochs=epochs, verbose=True)

        # Evaluate
        train_pred = self.model.predict(X_train)
        val_pred = self.model.predict(X_val)

        # Calculate metrics
        train_r2 = self.calculate_r2(y_train, train_pred)
        val_r2 = self.calculate_r2(y_val, val_pred)

        train_mae = np.mean(np.abs(y_train - train_pred))
        val_mae = np.mean(np.abs(y_val - val_pred))

        print(f"\n📈 Training Results:")
        print(f"  Training R²: {train_r2:.4f}")
        print(f"  Validation R²: {val_r2:.4f}")
        print(f"  Training MAE: {train_mae:.4f}")
        print(f"  Validation MAE: {val_mae:.4f}")

        return {
            'train_r2': train_r2,
            'val_r2': val_r2,
            'train_mae': train_mae,
            'val_mae': val_mae,
            'final_loss': losses[-1] if losses else 0
        }

    def calculate_r2(self, y_true, y_pred):
        """Calculate R-squared"""
        ss_res = np.sum((y_true - y_pred) ** 2)
        ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
        return 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

    def evaluate_improvement(self, results):
        """Evaluate improvement over baseline models"""
        print(f"\n🔍 IMPROVEMENT ANALYSIS:")
        print("=" * 30)

        baseline_r2 = -0.068  # From our previous baseline test

        if results['val_r2'] > 0.7:
            print("🎉 EXCELLENT: Neural network performs very well!")
            print(f"  Validation R²: {results['val_r2']:.4f} (vs baseline: {baseline_r2:.4f})")
            print("  ✅ NO FURTHER FINETUNING NEEDED")
            recommendation = "DEPLOY_MODEL"

        elif results['val_r2'] > 0.4:
            print("✅ GOOD: Significant improvement over baseline")
            print(f"  Validation R²: {results['val_r2']:.4f} (vs baseline: {baseline_r2:.4f})")
            print("  🔧 CONSIDER: Hyperparameter tuning, ensemble methods")
            recommendation = "OPTIMIZE_FURTHER"

        elif results['val_r2'] > baseline_r2:
            print("⚠️  MODERATE: Some improvement over baseline")
            print(f"  Validation R²: {results['val_r2']:.4f} (vs baseline: {baseline_r2:.4f})")
            print("  🔧 RECOMMENDED: Advanced finetuning techniques")
            recommendation = "ADVANCED_FINETUNING"

        else:
            print("❌ POOR: No improvement over baseline")
            print(f"  Validation R²: {results['val_r2']:.4f} (vs baseline: {baseline_r2:.4f})")
            print("  🔧 REQUIRED: Fundamental model redesign")
            recommendation = "REDESIGN_NEEDED"

        return recommendation

def main():
    """Main execution"""

    print("🧠 CEMENT NEURAL NETWORK")
    print("=" * 30)

    # Create neural network
    cement_nn = CementNeuralNetwork()

    # Test on slump flow (our best target)
    target = 'slump_flow'

    # Load and preprocess data
    X, y, features = cement_nn.load_and_preprocess_data(target)

    if X is None:
        print("❌ No data available for modeling")
        return

    # Create model
    cement_nn.create_domain_specific_model(X.shape[1])

    # Train with domain knowledge
    results = cement_nn.train_with_domain_knowledge(X, y, target)

    # Evaluate improvement
    recommendation = cement_nn.evaluate_improvement(results)

    # Save results
    Path("neural_network_results").mkdir(exist_ok=True)

    final_results = {
        'target': target,
        'model_performance': results,
        'recommendation': recommendation,
        'feature_names': features,
        'data_samples': len(X)
    }

    with open('neural_network_results/cement_nn_results.json', 'w') as f:
        json.dump(final_results, f, indent=2)

    print(f"\n💾 Results saved to neural_network_results/")

    # Final recommendation
    print(f"\n💡 FINAL RECOMMENDATION:")
    print("-" * 25)

    if recommendation == "DEPLOY_MODEL":
        print("✅ Neural network is ready for deployment!")
        print("  • Excellent performance achieved")
        print("  • No additional finetuning needed")

    elif recommendation == "OPTIMIZE_FURTHER":
        print("🔧 Continue with optimization:")
        print("  • Try different architectures")
        print("  • Hyperparameter tuning")
        print("  • Ensemble with other models")

    elif recommendation == "ADVANCED_FINETUNING":
        print("🎯 Advanced finetuning required:")
        print("  • Physics-informed constraints")
        print("  • Transfer learning from cement literature")
        print("  • Multi-task learning")

    else:
        print("🔬 Fundamental approach change needed:")
        print("  • Review data quality and feature engineering")
        print("  • Consider expert system approach")
        print("  • Integrate theoretical models")

    print(f"\n🎉 Neural network analysis complete!")

if __name__ == "__main__":
    main()