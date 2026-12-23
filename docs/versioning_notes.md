## Versioning

- **Git:** source code, prompts, reports, README and requirements.txt. These are small text files.
- **DVC (or a similar tool):** data/raw, data/processed and the files in models. In a real project they become large and change often. Here they are small, and the brief asks for them in the repository, so they are in Git.
- **Why a model cannot be reproduced from code alone:** A trained model depends on the training dataset, preprocessing steps, selected features, model architecture, hyperparameters, random seed and software-library versions. Even when the source code remains unchanged, changes in these inputs can produce different model parameters and predictions. Therefore, Swiggy Care Copilot should maintain versioned datasets, model files, preprocessing logic and environment requirements to support reproducibility and reliable comparison between model versions.
