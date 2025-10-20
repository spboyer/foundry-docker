# Build and run the Foundry local model server
build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f foundry-local

test:
	./scripts/test.sh

clean:
	docker-compose down -v
	docker system prune -f

# Development commands
dev-build:
	docker build -t foundry-local:dev .

dev-run:
	docker run -it --rm \
		-p 8000:8000 \
		-v $(PWD)/data/huggingface:/app/huggingface \
		-v $(PWD)/src:/app/src \
		foundry-local:dev

# GPU commands
gpu-up:
	docker-compose -f docker-compose.yml -f docker-compose.gpu.yml up -d

# Health check
health:
	curl -s http://localhost:8000/health | jq

# Model management
download-model:
	docker-compose exec foundry-local python3 -c "\
		from transformers import AutoTokenizer, AutoModelForCausalLM; \
		import os; \
		model_name = os.getenv('MODEL_NAME', 'microsoft/DialoGPT-medium'); \
		print(f'Downloading {model_name}...'); \
		AutoTokenizer.from_pretrained(model_name, cache_dir='/app/huggingface/transformers'); \
		AutoModelForCausalLM.from_pretrained(model_name, cache_dir='/app/huggingface/transformers'); \
		print('Download complete!')"

.PHONY: build up down logs test clean dev-build dev-run gpu-up health download-model