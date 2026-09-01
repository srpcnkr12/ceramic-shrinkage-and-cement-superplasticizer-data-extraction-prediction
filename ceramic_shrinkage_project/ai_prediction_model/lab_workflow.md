# Iterative Learning System - Lab Workflow

## How It Works

The system creates a **continuous improvement loop**:

```
AI Predicts → Lab Tests → Feedback → AI Learns → Better Predictions
```

## Quick Start for Lab Use

### 1. Start Interactive Session
```bash
python demo_iterative.py --manual
```

### 2. Workflow Steps

#### Step 1: Get AI Recommendation
- Select option 1: "Start New Iteration"
- AI provides optimal parameters based on current knowledge
- Take these parameters to your lab

#### Step 2: Lab Testing
- Set up your ceramic sample with recommended parameters:
  - Temperature: e.g., 1463°C
  - Soaking time: e.g., 8 hours
  - Heating rate: e.g., 6.8°C/min
  - Cooling rate: e.g., 8.5°C/min
- Measure actual shrinkage percentage

#### Step 3: Feed Results Back
- Select option 2: "Enter Lab Results"
- Input the actual shrinkage you measured
- Add optional notes about the experiment

#### Step 4: AI Learns (Auto)
- System automatically calculates prediction error
- Updates its understanding of the process
- After 5+ samples, you can retrain the model

#### Step 5: Next Iteration
- AI provides improved recommendations
- Repeat the cycle

## Example Session

```
ITERATION 1:
- AI recommends: 1463°C, 8h → expects 2.08% shrinkage
- You test in lab → measure 1.85% actual
- Feed back: Error = -0.23% (very good!)

ITERATION 2:
- AI adjusts and recommends: 1450°C, 7.5h → expects 1.90% shrinkage
- You test → measure 1.95% actual
- Feed back: Error = +0.05% (excellent!)

After 5-10 iterations:
- AI has learned your specific lab conditions
- Predictions become increasingly accurate
- Optimal parameters are discovered
```

## Key Features

### 1. **Adaptive Learning**
- Weights recent lab results more heavily
- Learns systematic biases in your specific setup
- Improves with each iteration

### 2. **Confidence Intervals**
- Shows uncertainty based on past errors
- Becomes more confident as it learns

### 3. **Performance Tracking**
- Monitors prediction accuracy over time
- Shows learning trends
- Identifies most influential parameters

### 4. **Persistent Memory**
- All lab results saved in `feedback_data/`
- Can resume learning across sessions
- Builds cumulative knowledge

## Files Generated

```
ai_prediction_model/
├── feedback_data/
│   ├── lab_results.csv          # All your lab measurements
│   ├── iteration_count.json     # Current iteration number
│   ├── performance_history.json # Model improvement tracking
│   ├── recommendation_iter_N.json # Each iteration's recommendation
│   └── learning_report_iter_N.json # Analysis reports
```

## Real Lab Benefits

1. **Reduces Trial & Error**: AI guides you to optimal parameters faster
2. **Learns Your Equipment**: Adapts to your specific lab conditions
3. **Continuous Improvement**: Gets better with each experiment
4. **Knowledge Preservation**: Builds institutional knowledge
5. **Optimizes Resources**: Minimizes wasted materials and time

## Advanced Usage

### Custom Starting Point
```python
from iterative_learning import IterativeLearningSystem

system = IterativeLearningSystem()

# Add a specific lab result
system.add_lab_result(
    actual_shrinkage=3.5,
    parameters={
        'temperature': 1300,
        'soaking_time': 4,
        'heating_rate': 10,
        'cooling_rate': 10,
        'particle_size': 1.0,
        'green_density': 65,
        'final_density': 92
    },
    notes="Initial baseline test"
)

# Get next recommendation
recommendation = system.start_new_iteration()
```

### Retrain After Multiple Tests
```python
# After collecting 10+ lab results
system.retrain_with_feedback(min_samples=10)

# Analyze improvement
system.analyze_learning_progress()
```

## Tips for Best Results

1. **Be Consistent**: Use same measurement methods across tests
2. **Document Everything**: Add notes about unusual observations
3. **Test Extremes**: Include both high and low parameter values
4. **Regular Retraining**: Retrain model every 5-10 samples
5. **Validate Improvements**: Periodically test previous "best" parameters

## Troubleshooting

**Q: Predictions not improving?**
- Need more diverse parameter combinations
- Check for measurement consistency
- Ensure adequate sample size (10+ tests)

**Q: Large prediction errors?**
- Normal initially - system needs calibration
- Will improve after 5-10 iterations
- Check if parameters are within reasonable ranges

**Q: How many iterations needed?**
- 5-10 for initial calibration
- 20-30 for robust optimization
- Continuous improvement thereafter