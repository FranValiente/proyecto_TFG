# ECG Feature Analysis for Arrhythmia Detection with Machine Learning

Code for the Bachelor's Thesis (TFG) *"Análisis de variables del ECG para la detección de arritmias con aprendizaje automático"* (Biomedical Engineering, University of Alicante, June 2025).

## Overview

Published arrhythmia-detection models are trained on very different sets of ECG features. This project proposes a data-driven criterion for choosing them. It:

1. Processes large public 12-lead ECG datasets.
2. Extracts time- and frequency-domain descriptors from every record.
3. Builds a tabular database.
4. Reduces its dimensionality with feature selection.
5. Compares several classifiers for binary arrhythmia detection.
6. Ranks the selected features by SHAP importance, using the best model.

The most relevant variables found were heart rate, P- and T-wave amplitudes, PR interval duration, cycle length (CL), and the mean per-beat Pearson correlation coefficient. Their normal and pathological values agree with the literature.

## Pipeline

```
PhysioNet/CinC 2020 + Chapman-Shaoxing-Ningbo ECGs (WFDB: .mat + .hea)
        │
        ▼
Filtering / denoising (NeuroKit2)
        │
        ▼
Feature extraction
  ├─ P, Q, R, S, T wave amplitudes and intervals (PR, QT, QRS, RR, CL)
  ├─ Heart rate variability (HRV)
  ├─ Spectral analysis (mean / median / dominant frequency)
  └─ Vectorcardiogram (VCG): signal-averaged ECG (late potentials), spectral area ratios
        │
        ▼
Tabular database (88,165 ECGs, 300+ features)
        │
        ▼
Feature selection (GrootCV)
        │
        ▼
Classifiers: kNN, Random Forest, AdaBoost, HistGradientBoosting, LightGBM, XGBoost
(10-fold cross-validation, Wilcoxon test)
        │
        ▼
Explainability: SHAP on the best model
```

## Data

- **PhysioNet/Computing in Cardiology Challenge 2020** training collection (CPSC, CPSC-Extra, PTB, PTB-XL, Georgia). The INCART subset was excluded because of its low sampling rate (257 Hz), long recordings and small size.
- **Chapman University / Shaoxing and Ningbo hospitals** 12-lead ECG database (Zheng et al., 2022).
- Records are in WFDB format. Diagnoses are SNOMED-CT codes, and the ECGs are sampled at 500 Hz.
- ECGs labelled *Unknown*, and records with SNOMED code `251139008` (suspected electrode misplacement), were removed.
- The final tabular database can be downloaded from [Google Drive](https://drive.google.com/file/d/1mFfMgEbSx1W-qJYIOAJ_Oa6tMp3hpPN3/view?usp=sharing).

## Repository structure

```
code/
├── ConditionNames_SNOMED-CT.csv   # Mapping: diagnosis acronym / full name / SNOMED-CT code
├── read_hea.py                    # Reads WFDB header (.hea) metadata: age, sex, Dx, etc.
├── createDB.py                    # Processes all ECGs and builds the tabular feature database
├── PQRSTwavesChar.py              # P, Q, R, S, T wave characterization: amplitudes and intervals
├── HRV.py                         # Heart rate variability features
├── spectralAnalysis.py            # Frequency-domain analysis of the ECG signal
├── VCG.py                         # ECG-to-VCG transformation and VCG features (SAECG, late potentials)
├── sel_features.py                # Feature selection with GrootCV
├── sel_5_25_total.txt             # List of selected features
├── modelos.ipynb                  # Training, cross-validation and comparison of classifiers
└── shap_importances.ipynb         # SHAP feature importance and contribution plots
```

## Extracted features

| Group | Examples |
|---|---|
| Wave amplitudes | Mean P, Q, R, S, T amplitudes per lead |
| Intervals | PR, QT, QRS, RR, cycle length (CL), QT dispersion |
| HRV | Time-domain heart rate variability statistics |
| Spectral | Mean, median and dominant frequency of the power spectral density |
| VCG / SAECG | QRSd, LAS40, RMS40, spectral area ratio (20–50 Hz vs 0–20 Hz) |
| Other | Kurtosis, mean Pearson correlation per beat, heart rate |

## Usage

```bash
git clone https://github.com/FranValiente/proyecto_TFG.git
cd proyecto_TFG/code
pip install numpy pandas scipy scikit-learn neurokit2 wfdb shap lightgbm xgboost arfs jupyter
```

> Dependency versions and script arguments are not pinned in this repository; adjust paths and parameters to your environment.

## Future work

- Long-duration ECGs to compute frequency-domain HRV features.
- Newer ECG delineation and QRS detectors, such as those evaluated with the JF-score.
- A multilabel classification approach.
- Hyperparameter tuning on the selected features.
- An explainable deep-learning model built on the most relevant features.

## Author and supervisors

- **Author:** Francisco José Valiente Tornel
- **Supervisors:** Josep David Ballester Berman and Juan Ramón Rico Juan, University of Alicante
