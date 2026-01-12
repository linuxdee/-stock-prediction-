# Stock Prediction System Design

**Date:** 2025-01-12
**Type:** Research/Learning Project
**Status:** Design Phase

---

## Overview

A progressive stock prediction system for research and learning, supporting multiple markets (US, China A-Shares, Hong Kong) with a three-phase architecture: Traditional ML → Deep Learning → Ensemble.

**Key Characteristics:**
- Research-focused with emphasis on learning
- Short-term prediction (1-5 days)
- Multi-market support
- Progressive complexity approach
- Comprehensive evaluation framework

---

## System Architecture

### Three-Phase Progressive Design

```
┌─────────────────────────────────────────────────────────────────┐
│                        Phase 1: Foundation                       │
├─────────────────────────────────────────────────────────────────┤
│  Data Layer      │  Feature Engineering  │  Traditional ML       │
│  - Multi-market  │  - 50+ indicators     │  - XGBoost            │
│  - ETL pipeline  │  - TA-Lib             │  - LightGBM           │
│  - Parquet store │  - Feature selection  │  - Random Forest      │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Phase 2: Extension                        │
├─────────────────────────────────────────────────────────────────┤
│  Sequence Prep  │  Deep Learning        │  Hybrid Ensemble       │
│  - Sliding window│  - LSTM/GRU           │  - ML + DL fusion      │
│  - Temporal split│  - Transformer        │  - Stacking            │
│  - Data cache    │  - Attention          │  - Dynamic weighting   │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Phase 3: Production                       │
├─────────────────────────────────────────────────────────────────┤
│  Model Mgmt     │  Inference            │  Monitoring            │
│  - MLflow        │  - REST API           │  - Drift detection     │
│  - Versioning    │  - Batch prediction   │  - Performance tracking│
│  - A/B testing   │  - Real-time support  │  - Alerting            │
└─────────────────────────────────────────────────────────────────┘
```

### Key Design Principles

1. **Modular:** Each phase builds on previous, can stop at any phase
2. **Incremental:** Features from Phase 1 become inputs for Phase 2
3. **Evaluated:** Every model undergoes rigorous backtesting
4. **Reproducible:** All experiments tracked with MLflow
5. **YAGNI:** Don't build Phase 3 until Phase 2 is validated

---

## Data Pipeline

### Data Sources

| Market | Source | Notes |
|--------|--------|-------|
| US Stocks | Alpha Vantage / Yahoo Finance | Free tier available |
| China A-Shares | Tushare Pro / AKShare | Tushare needs account |
| Hong Kong | Yahoo Finance | Universal fallback |
| Alternative | NewsAPI, Google News | For sentiment analysis (Phase 2) |

### Data Storage Structure

```
data/
├── raw/                  # Original fetched data
│   ├── us/               # US market data
│   ├── cn/               # China market data
│   └── hk/               # Hong Kong data
├── processed/            # Cleaned and aligned
│   └── combined.parquet  # Multi-market merged
├── features/             # Cached features
│   ├── technical/        # Technical indicators
│   └── derived/          # Computed features
├── models/               # Saved model artifacts
└── predictions/          # Historical predictions
```

### ETL Pipeline (Daily Batch)

1. **Fetch:** Parallel API calls with rate limiting
2. **Clean:** Handle missing data, splits, dividends
3. **Align:** Synchronize trading days across markets
4. **Feature Generation:** Compute 50+ indicators
5. **Split:** Time-series aware train/val/test

### Feature Engineering

**Price-Based:**
- Returns (1d, 5d, 10d, 20d)
- Log returns
- Price momentum
- Price acceleration

**Volume-Based:**
- On-Balance Volume (OBV)
- Volume rate of change
- Volume-price trend

**Technical Indicators (TA-Lib):**
- RSI(14), RSI(30)
- MACD, MACD Signal, MACD Histogram
- Bollinger Bands (20, ±2σ)
- Average True Range (ATR 14)
- Stochastic Oscillator
- Williams %R

**Market-Wide:**
- VIX (volatility index)
- Sector indices
- Market regime indicators
- Intermarket correlations

---

## Model Architecture

### Phase 1: Traditional ML (Baseline)

```
models/traditional/
├── xgboost_classifier.py      # Direction: up/down
├── xgboost_regressor.py       # Price prediction
├── lightgbm.py                # Faster training
└── random_forest.py           # Interpretable baseline
```

**Configuration:**
- **Target:** Next-day return direction OR 5-day cumulative return
- **Features:** Top 20 from SHAP feature selection
- **Validation:** Walk-forward time series CV
- **Tuning:** Optuna with pruning
- **Regularization:** L1/L2, early stopping

### Phase 2: Deep Learning

```
models/deep/
├── lstm.py                    # 2-layer LSTM + attention
├── transformer.py             # Temporal Fusion Transformer
├── gru.py                     # GRU alternative
└── hybrid.py                  # ML + DL ensemble
```

**Sequence Architecture:**
```
Input: (batch, 60, features)
  │
  ├─► Embedding Layer (categorical)
  │
  ├─► LSTM/Transformer Block (x2)
  │   ├─ 128 hidden units
  │   ├─ Multi-head attention
  │   └─ Dropout (0.2)
  │
  ├─► Dense Layer (64)
  │
  └─► Output Layer
      ├─ Sigmoid (direction)
      └─ Linear (price)
```

**Training:**
- Loss: Binary Crossentropy (direction) or MSE (price)
- Optimizer: AdamW (weight decay)
- LR Schedule: Cosine annealing with warmup
- Early Stopping: 10 epochs patience

### Phase 3: Ensemble

```
models/ensemble/
├── stacking.py                # Meta-learner
├── voting.py                  # Weighted voting
└── bayesian_weighted.py       # Dynamic optimization
```

**Ensemble Strategy:**
- Level 1: XGBoost, LightGBM, LSTM, Transformer
- Level 2: Linear meta-learner on Level 1 predictions
- Weights: Optimized on validation set

---

## Evaluation Framework

### Performance Metrics

**Prediction Accuracy:**
- Direction Accuracy
- Precision/Recall (buy signals)
- F1-Score
- Matthews Correlation Coefficient

**Financial Metrics:**
- Cumulative Return
- Sharpe Ratio (return/volatility)
- Maximum Drawdown
- Win Rate
- Profit Factor (gross wins/gross losses)

**Statistical Validation:**
- Pessimistic Return (with costs)
- Bootstrap Test (significance)
- Permutation Test (pattern validation)

### Backtesting Engine

```python
class Backtester:
    def __init__(self,
                 slippage: float = 0.001,
                 commission: float = 0.005,
                 position_size: float = 0.01,
                 stop_loss: float = 0.05):

    def run(self, predictions: pd.DataFrame, prices: pd.DataFrame):
        # Simulate trades
        # Apply transaction costs
        # Track portfolio value
        # Return performance metrics
```

**Realistic Constraints:**
- Slippage: 0.1% per trade
- Commission: $0.005/share or $1 minimum
- Position: 1% of portfolio per trade
- Stop Loss: 5% downside protection

### Baseline Comparisons

1. **Buy & Hold** (passive index)
2. **Random Prediction** (sanity check)
3. **Simple Momentum** (3-month return)
4. **Previous Day** (persistence)

### Model Selection Criteria

| Criterion | Threshold | Rationale |
|-----------|-----------|-----------|
| Sharpe Ratio | > Buy & Hold | Risk-adjusted return |
| Max Drawdown | < 25% | Risk control |
| Direction Acc | > 52% | Above random |
| Bootstrap p-value | < 0.05 | Statistical significance |

---

## Implementation Roadmap

### Week 1-4: Phase 1 Foundation

**Week 1: Data Infrastructure**
- Setup data fetching (US + China)
- Implement data cleaning and storage
- Create basic feature engineering (20 indicators)
- Unit tests for data pipeline

**Week 2: Baseline Models**
- Implement XGBoost classifier/regressor
- Walk-forward cross-validation
- Basic backtesting engine
- Evaluate against benchmarks

**Week 3: Feature Engineering**
- Add 30+ technical indicators
- Feature selection using SHAP
- Handle missing data and outliers
- Feature importance analysis

**Week 4: Model Optimization**
- Hyperparameter tuning with Optuna
- Ensemble multiple XGBoost models
- Comprehensive evaluation
- Document findings

### Week 5-8: Phase 2 Deep Learning

**Week 5-6: Deep Learning Models**
- LSTM implementation with PyTorch
- Transformer architecture
- Sequence preprocessing pipeline
- Training with early stopping

**Week 7-8: Hybrid Ensemble**
- Combine traditional ML + DL
- Stacking ensemble
- Compare all approaches
- Final model selection

### Week 9+: Phase 3 Production (Optional)

- MLflow integration
- REST API for inference
- Monitoring and alerting
- Model versioning

---

## Project Structure

```
stock-prediction/
├── data/
│   ├── raw/              # Original data
│   ├── processed/        # Cleaned data
│   └── features/         # Cached features
├── src/
│   ├── data/
│   │   ├── fetcher.py    # Data fetching
│   │   ├── cleaner.py    # Data cleaning
│   │   └── features.py   # Feature engineering
│   ├── models/
│   │   ├── traditional/  # XGBoost, LightGBM
│   │   ├── deep/         # LSTM, Transformer
│   │   └── ensemble/     # Ensemble methods
│   ├── evaluation/
│   │   ├── backtester.py # Backtesting
│   │   ├── metrics.py    # Performance metrics
│   │   └── visualizer.py # Plotting
│   └── utils/
│       ├── config.py     # Configuration
│       └── logging.py    # Logging setup
├── experiments/          # Jupyter notebooks
├── configs/              # YAML configs
├── docs/                 # Documentation
├── tests/                # Unit tests
├── requirements.txt
└── README.md
```

---

## Dependencies

```txt
# Core
pandas>=2.0.0
polars>=0.20.0
numpy>=1.24.0

# Machine Learning
scikit-learn>=1.3.0
xgboost>=2.0.0
lightgbm>=4.0.0

# Deep Learning
torch>=2.0.0
pytorch-lightning>=2.0.0

# Data Sources
yfinance>=0.2.0
tushare>=1.2.0
akshare>=1.10.0

# Technical Analysis
TA-Lib>=0.4.0
pandas-ta>=0.3.0

# Optimization
optuna>=3.3.0

# Experiment Tracking
mlflow>=2.8.0

# Visualization
matplotlib>=3.7.0
seaborn>=0.12.0
plotly>=5.17.0

# Utilities
pyyaml>=6.0
python-dotenv>=1.0.0
```

---

## Risks and Considerations

### Technical Risks

1. **Overfitting:** Financial data is noisy, models easily overfit
   - *Mitigation:* Walk-forward CV, regularization, out-of-sample testing

2. **Look-ahead Bias:** Using future data in features
   - *Mitigation:* Strict time-based splits, feature leakage checks

3. **Data Quality:** API failures, missing data
   - *Mitigation:* Redundant sources, validation checks

### Market Realities

1. **Market Efficiency:** Simple models often beat complex ones
2. **Transaction Costs:** Eliminate paper trading profits
3. **Regime Changes:** Models fail in market crashes
4. **No Guarantees:** Past performance ≠ future results

### Research Mindset

This is a **learning project**, not a money-printing machine. Focus on:
- Understanding why models succeed/fail
- Feature engineering skills
- Time-series cross-validation
- Backtesting methodology
- Ensemble techniques

---

## Next Steps

Ready to set up for implementation?

The recommended approach:
1. Create isolated git worktree for this project
2. Generate detailed implementation plan
3. Begin with Week 1: Data Infrastructure

Would you like me to proceed with setup?
