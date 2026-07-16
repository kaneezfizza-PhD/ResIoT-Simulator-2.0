# ResIoT Simulator 2.0

> **An Agentic AI-Enabled Multi-Agent Simulator for End-to-End IoT Resilience**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)]()
[![License](https://img.shields.io/badge/License-MIT-green.svg)]()
[![Version](https://img.shields.io/badge/Version-2.0-orange.svg)]()

---

## Overview

ResIoT Simulator 2.0 is a modular research platform for evaluating **Agentic AI-enabled resilience in Internet of Things (IoT) systems**.

The simulator models the complete IoT lifecycle using specialized intelligent agents that collaboratively detect faults, diagnose failures, select recovery strategies, and autonomously restore system operation.

Unlike conventional simulators that rely solely on synthetic fault injection, ResIoT Simulator 2.0 also supports **user-labelled fault datasets** and **automatic fault detection from raw IoT datasets**, making it suitable for both simulation-based research and real-world evaluation.

---

## Architecture

<p align="center">

<img src="docs/images/resiot_architecture.png" width="900">

</p>

---

## Key Features

✔ Multi-Agent IoT Resilience Framework

✔ Agentic AI-based Autonomous Recovery

✔ Five-stage IoT Lifecycle Support

✔ Three Execution Modes

✔ Automatic Raw IoT Fault Detection

✔ Knowledge Base Driven Recovery

✔ Rule-Based and ML-Based Baselines

✔ Communication Overhead Evaluation

✔ Scalability Analysis

✔ Publication-quality Figures

---

# IoT Lifecycle

| Stage | Functional Layer | Supported Faults |
|--------|------------------|------------------|
| AS1 | Data Sensing | Sensor Drift, Sensor Noise, Missing Data |
| AS2 | Data Transmission | Communication Loss, Packet Delay, Gateway Failure |
| AS3 | Data Analytics | Analytics Failure, Model Drift |
| AS4 | Information Transmission | Information Delay |
| AS5 | Actuation | Actuator Failure |

**Total Supported Fault Types:** **10**

---

# Execution Modes

## 1. Synthetic Fault Simulation

Generates heterogeneous IoT faults for evaluating resilience strategies.

Outputs include

- Mean Time To Detect (MTTD)
- Mean Time To Recover (MTTR)
- Recovery Success
- Communication Overhead
- Learning Performance
- Scalability

---

## 2. User Labelled Fault Dataset

Allows researchers to evaluate ResIoT using labelled fault datasets.

Example

```text
Timestamp,DeviceID,Fault

2026-07-01 10:00,Sensor01,SensorDrift
2026-07-01 10:05,Gateway01,CommunicationLoss
```

---

## 3. Raw IoT Dataset Analysis

Accepts generic IoT telemetry.

The simulator automatically

- detects anomalies
- classifies faults
- maps events into the IoT lifecycle
- executes recovery
- generates evaluation metrics
- exports figures

No manual fault labelling is required.

---

# Repository Structure

```text
ResIoT-Simulator-2.0/

├── main.py
├── experiments.py
├── plotting.py
├── environment.py
├── orchestrator.py
├── knowledge_base.py
├── scenario.py
├── baselines.py
│
├── data_adapters/
│
├── input/
│
├── outputs/
│
├── docs/
│
└── README.md
```

---

# Installation

Clone the repository

```bash
git clone https://github.com/<your-username>/ResIoT-Simulator-2.0.git

cd ResIoT-Simulator-2.0
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

# Running the Simulator

```bash
python main.py
```

Choose one of the three execution modes.

```text
1. Synthetic Fault Simulation

2. User Labelled Fault Dataset

3. Raw IoT Dataset Analysis
```

---

# Example Outputs

The simulator automatically exports

### CSV Results

```
outputs/csv/
```

including

- comparison.csv
- learning_curve.csv
- scalability.csv
- communication_overhead.csv
- resiot_results.csv
- resiot_raw_data_results.csv

---

### Figures

```
outputs/figures/
```

including

- Overall Comparison
- Learning Curve
- MTTD Comparison
- MTTR Comparison
- Success Rate
- Communication Overhead
- Scalability
- Fault-wise Recovery
- Raw Fault Distribution
- Stage Distribution
- Recovery Success
- Confidence Evolution
- Timeline
- Stage Heatmap

---

# Research Contributions

ResIoT Simulator 2.0 provides

- Agentic AI-enabled autonomous resilience
- End-to-end IoT lifecycle modelling
- Automatic heterogeneous fault detection
- Modular data adapter framework
- Knowledge Base driven adaptive recovery
- Comparative evaluation against Rule-Based and ML-Based baselines
- Extensible architecture for future research

---

# Future Extensions

Researchers can easily extend the simulator by

- adding new fault detectors
- supporting new IoT domains
- integrating streaming data
- implementing new recovery policies
- developing new evaluation metrics
- adding reinforcement learning agents

---

# Citation

If you use this simulator in your research, please cite:

```bibtex
@article{fizza2026resiot,
  title={ResIoT: An Agentic AI-Empowered Multi-Agent Framework for End-to-End IoT Resilience},
  author={Fizza, Kaneez and others},
  journal={IEEE Internet Computing},
  year={2026}
}
```

---

# License

This project is released for academic and research purposes under the MIT License.

---

# Author

**Dr. Kaneez Fizza**

Department of Computing Technologies

Swinburne University of Technology

Melbourne, Australia

---

# Acknowledgements

ResIoT Simulator 2.0 was developed to support research on **Agentic AI**, **Multi-Agent Systems**, and **Self-Healing Internet of Things**. It provides a reproducible research platform for evaluating heterogeneous IoT faults, autonomous recovery strategies, and resilient IoT architectures.

---

## Version

**Current Release:** **Version 2.0**
