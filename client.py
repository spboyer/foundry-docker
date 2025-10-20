#!/usr/bin/env python3
"""
Simple client to test the Foundry local model server
"""

import requests
import json
import sys
import time

class FoundryClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def health_check(self):
        """Check if the server is healthy"""
        try:
            response = requests.get(f"{self.base_url}/health")
            return response.json() if response.status_code == 200 else None
        except requests.exceptions.RequestException:
            return None
    
    def chat_completion(self, message, max_tokens=150, temperature=0.7, top_p=0.9):
        """Send a chat completion request"""
        payload = {
            "message": message,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": top_p
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={"Content-Type": "application/json"},
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            return None
    
    def generate_text(self, message, max_tokens=150, temperature=0.7):
        """Send a simple text generation request"""
        payload = {
            "message": message,
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/generate",
                headers={"Content-Type": "application/json"},
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
            return None

def wait_for_server(client, max_wait=120):
    """Wait for the server to be ready"""
    print("Waiting for server to start...")
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        health = client.health_check()
        if health:
            print(f"Server is ready! Model: {health.get('model', 'unknown')}")
            return True
        
        print(".", end="", flush=True)
        time.sleep(2)
    
    print(f"\nServer not ready after {max_wait} seconds")
    return False

def interactive_mode(client):
    """Run in interactive mode"""
    print("\n=== Foundry Local Model - Interactive Mode ===")
    print("Type 'quit' to exit, 'help' for commands")
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            elif user_input.lower() == 'help':
                print("\nCommands:")
                print("  help - Show this help")
                print("  health - Check server health")
                print("  quit/exit/q - Exit the program")
                print("  Any other text - Send as message to the model")
                continue
            elif user_input.lower() == 'health':
                health = client.health_check()
                print(f"Health: {json.dumps(health, indent=2)}")
                continue
            elif not user_input:
                continue
            
            print("Assistant: ", end="", flush=True)
            
            # Send the message
            response = client.chat_completion(user_input)
            
            if response:
                print(response.get('response', 'No response'))
                
                # Show usage stats
                usage = response.get('usage', {})
                if usage:
                    print(f"\n[Tokens - Prompt: {usage.get('prompt_tokens', 0)}, "
                          f"Completion: {usage.get('completion_tokens', 0)}, "
                          f"Total: {usage.get('total_tokens', 0)}]")
            else:
                print("Failed to get response")
                
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"\nError: {e}")

def test_mode(client):
    """Run test examples"""
    print("\n=== Testing Foundry Local Model ===")
    
    test_messages = [
        "Hello! How are you today?",
        "Explain what artificial intelligence is in simple terms.",
        "Write a short poem about technology.",
        "What are the benefits of renewable energy?",
        "Can you help me write a Python function to calculate fibonacci numbers?"
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n--- Test {i}/{len(test_messages)} ---")
        print(f"Question: {message}")
        print("Response: ", end="", flush=True)
        
        response = client.chat_completion(message, max_tokens=200)
        
        if response:
            print(response.get('response', 'No response'))
        else:
            print("Failed to get response")
        
        time.sleep(1)  # Brief pause between requests

def main():
    if len(sys.argv) > 1:
        base_url = sys.argv[1]
    else:
        base_url = "http://localhost:8000"
    
    client = FoundryClient(base_url)
    
    # Wait for server to be ready
    if not wait_for_server(client):
        print("Could not connect to server. Make sure it's running with:")
        print("  docker-compose up")
        sys.exit(1)
    
    # Choose mode
    if len(sys.argv) > 2 and sys.argv[2] == 'test':
        test_mode(client)
    else:
        interactive_mode(client)

if __name__ == "__main__":
    main()