# DeepQShield

**AI-Assisted Image Forensics with Quantum Machine Learning and Secure Evidence Verification**

## Project Overview

DeepQShield is an AI-powered image forensics platform designed to analyze images for potential AI-generated or manipulated content. It combines multiple independent deep-learning detectors, ensemble analysis, quantum machine learning experiments, and cryptographic evidence verification.

The platform aims to support transparent image analysis and secure evidence handling.

## Live Demo

- **Vercel:** https://deepqshield.vercel.app
- **GitHub Pages:** https://netal1221.github.io/DeepQShield/

## Key Features

- Multi-model image analysis using independent detection models.
- Ensemble-based prediction using the top-performing model results.
- Deep-learning models including EfficientNet-B4, ResNet-50, and Vision Transformer.
- Quantum machine-learning experimentation using PennyLane.
- Image hash generation using SHA-256 and SHA-384.
- Cryptographic signatures and evidence verification.
- Evidence vault for storing and managing analysis records.
- Benchmarking and model performance comparison.
- REST API built with FastAPI.
- React-based interactive frontend.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Deep Learning | PyTorch |
| Quantum ML | PennyLane |
| Image Processing | Pillow |
| Cryptography | Python cryptographic libraries |
| Testing | Pytest |

## Project Structure

```text
DeepQShield/
│
├── backend/
│   ├── app/
│   │   ├── benchmarks/
│   │   ├── crypto/
│   │   ├── forensics/
│   │   ├── models/
│   │   ├── pipeline/
│   │   ├── reports/
│   │   ├── routers/
│   │   ├── social/
│   │   └── vault/
│   └── run_backend.py
│
├── frontend/
│   └── src/
│       └── pages/
│
├── data/
├── notebooks/
├── scripts/
├── requirements.txt
├── requirements-cpu.txt
├── verify_evidence_cli.py
└── README.md
```

## Local Setup

### 1. Clone the Repository

```bash
git clone https://github.com/netal1221/DeepQShield.git
cd DeepQShield
```

### 2. Backend Setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python backend/run_backend.py
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

## Analysis Workflow

1. Upload an image through the frontend.
2. The backend processes the image and generates its cryptographic hashes.
3. Independent detection models analyze the image.
4. Model predictions and confidence values are collected.
5. The ensemble component combines selected model results.
6. The platform displays the analysis output.
7. Evidence-related cryptographic information supports integrity verification.

## Research Focus

The project explores the combination of:

- Multi-model AI-generated image detection.
- Quantum-classical machine-learning experimentation.
- Ensemble-based image analysis.
- Cryptographic evidence integrity and verification.

It focuses on bringing image forensics, experimental quantum machine learning, and secure evidence handling into a unified platform.

## Testing

Backend tests are available in:

```text
backend/tests/
```

Run tests using:

```bash
pytest
```

## Important Note

DeepQShield is an academic and research-oriented project. Detection results are model-dependent and should not be treated as definitive proof of image authenticity. Cryptographic hashes verify file integrity, not whether an image is genuine.

## Acknowledgment

Developed as an academic project with assistance from AI-powered development tools, including Google Antigravity.

---

**Repository:** https://github.com/netal1221/DeepQShield<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/cdc9f804-ebdb-43ca-a0bf-9846d5310727" />
