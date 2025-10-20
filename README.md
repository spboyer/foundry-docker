# foundry-docker

A Dockerized environment for running and experimenting with language models using Hugging Face Transformers and DialoGPT.

## Features
- Pre-configured Docker setup for language model experimentation
- Includes scripts for starting and testing the environment
- Data and model management for Hugging Face Transformers
- Easy configuration via `config/model_config.json`

## Folder Structure
- `client.py` — Client script for interacting with the model
- `docker-compose.yml` — Multi-container orchestration
- `Dockerfile` — Container build instructions
- `Makefile` — Common development commands
- `requirements.txt` — Python dependencies
- `start.sh` — Startup script
- `config/` — Model configuration files
- `data/` — Data and model files (Hugging Face, etc.)
- `logs/` — Log files
- `scripts/` — Utility scripts
- `src/` — Main application code
- `ui/` — (Optional) UI components

## Quick Start
1. **Clone the repository:**
   ```sh
   git clone https://github.com/spboyer/foundry-docker.git
   cd foundry-docker
   ```
2. **Build and start the containers:**
   ```sh
   docker-compose up --build
   ```
3. **Access the environment:**
   - Use the provided scripts or connect to the running containers as needed.

## Requirements
- Docker
- Docker Compose

## License
MIT License