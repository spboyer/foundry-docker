import os
import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import torch
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    BitsAndBytesConfig,
    pipeline
)
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from loguru import logger
import json

# Configure logging
logging.basicConfig(level=logging.INFO)

@dataclass
class ModelConfig:
    """Configuration for the model setup"""
    model_name: str = "microsoft/DialoGPT-medium"  # Smaller alternative: "microsoft/DialoGPT-small"
    device: str = "auto"
    load_in_8bit: bool = True
    load_in_4bit: bool = False
    max_length: int = 2048
    temperature: float = 0.7
    top_p: float = 0.9
    do_sample: bool = True

class ChatRequest(BaseModel):
    message: str
    max_tokens: Optional[int] = 150
    temperature: Optional[float] = 0.7
    top_p: Optional[float] = 0.9

class ChatResponse(BaseModel):
    response: str
    model: str
    usage: Dict[str, int]

class FoundryModelServer:
    def __init__(self, config: ModelConfig):
        self.config = config
        self.tokenizer = None
        self.model = None
        self.pipeline = None
        self.load_model()
    
    def load_model(self):
        """Load the model and tokenizer"""
        try:
            logger.info(f"Loading model: {self.config.model_name}")
            
            # Configure quantization if needed
            quantization_config = None
            if self.config.load_in_4bit:
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_quant_type="nf4"
                )
            elif self.config.load_in_8bit:
                quantization_config = BitsAndBytesConfig(load_in_8bit=True)
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.config.model_name,
                trust_remote_code=True,
                cache_dir="/app/huggingface/transformers"
            )
            
            # Add padding token if it doesn't exist
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.config.model_name,
                quantization_config=quantization_config,
                device_map=self.config.device if self.config.device != "auto" else "auto",
                trust_remote_code=True,
                cache_dir="/app/huggingface/transformers",
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
            )
            
            # Create pipeline
            self.pipeline = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                device_map="auto" if torch.cuda.is_available() else None
            )
            
            logger.info("Model loaded successfully!")
            
        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            raise
    
    def generate_response(self, prompt: str, max_tokens: int = 150, temperature: float = 0.7, top_p: float = 0.9) -> str:
        """Generate a response using the loaded model"""
        try:
            # Format the prompt
            formatted_prompt = f"Human: {prompt}\nAssistant:"
            
            # Generate response
            response = self.pipeline(
                formatted_prompt,
                max_length=len(self.tokenizer.encode(formatted_prompt)) + max_tokens,
                temperature=temperature,
                top_p=top_p,
                do_sample=self.config.do_sample,
                pad_token_id=self.tokenizer.eos_token_id,
                num_return_sequences=1,
                return_full_text=False
            )
            
            generated_text = response[0]['generated_text']
            
            # Clean up the response
            if "Human:" in generated_text:
                generated_text = generated_text.split("Human:")[0]
            
            return generated_text.strip()
            
        except Exception as e:
            logger.error(f"Failed to generate response: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

# Initialize the model server
config = ModelConfig()
model_server = FoundryModelServer(config)

# FastAPI app
app = FastAPI(title="Foundry Local Model Server", version="1.0.0")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "model": config.model_name}

@app.post("/chat/completions", response_model=ChatResponse)
async def chat_completions(request: ChatRequest):
    """OpenAI-compatible chat completions endpoint"""
    try:
        response_text = model_server.generate_response(
            request.message,
            max_tokens=request.max_tokens or 150,
            temperature=request.temperature or 0.7,
            top_p=request.top_p or 0.9
        )
        
        return ChatResponse(
            response=response_text,
            model=config.model_name,
            usage={
                "prompt_tokens": len(model_server.tokenizer.encode(request.message)),
                "completion_tokens": len(model_server.tokenizer.encode(response_text)),
                "total_tokens": len(model_server.tokenizer.encode(request.message + response_text))
            }
        )
    
    except Exception as e:
        logger.error(f"Chat completion failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate")
async def generate_text(request: ChatRequest):
    """Simple text generation endpoint"""
    try:
        response_text = model_server.generate_response(
            request.message,
            max_tokens=request.max_tokens or 150,
            temperature=request.temperature or 0.7,
            top_p=request.top_p or 0.9
        )
        
        return {"generated_text": response_text}
    
    except Exception as e:
        logger.error(f"Text generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        access_log=True
    )