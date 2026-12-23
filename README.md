# Swiggy Care Copilot

## Overview
A customer-care system for food delivery. It predicts refund risk, sorts support
tickets, answers policy questions and joins these in one agent.
All data is synthetic. No real Swiggy customer data is used.

## Setup
    pip install -r requirements.txt

## How to reproduce
Run these from the main project folder, in this order:

    python src/generate_data.py
    python src/data.py
    python src/features.py
    python src/eda.py
    python -m src.segments
    python -m src.train
    python -m src.train_text

## Repository layout
- data/raw: files made by the generator, never edited
- data/processed: cleaned files and feature files
- src: Python code
- models: saved models
- prompts: the system prompt
- docs: reports
- notebooks: optional exploration

## Versions used
- Python 3.13.18
- NumPy 2.4.6
- pandas 2.2.3
