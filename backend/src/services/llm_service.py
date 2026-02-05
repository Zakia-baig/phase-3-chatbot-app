import os
from typing import Dict, Any, List
import google.generativeai as genai  # Use the stable package


class GeminiService:
    """
    Service to interact with Google Gemini API
    """

    def __init__(self):
        from dotenv import load_dotenv
        load_dotenv()  # Load environment variables from .env file

        api_key = os.getenv("GEMINI_API_KEY")

        # Key Debugging
        api_key_found = api_key is not None and len(api_key.strip()) > 0
        print(f"DEBUG: API Key Found: {api_key_found}")

        if api_key_found:
            print(f"DEBUG: API Key starts with: {api_key[:5]}...")

        if not api_key_found:
            print("ERROR: GEMINI_API_KEY environment variable not set. Gemini service will not work.")
            self.model = None
            return

        # Configure the API key
        genai.configure(api_key=api_key)

        # Try the most compatible model first - specifically use gemini-1.5-flash
        model_names_to_try = [
            'gemini-1.5-flash',
            'gemini-1.5-flash-latest',
            'gemini-1.0-pro',
            'gemini-pro'
        ]

        self.model = None
        for model_name in model_names_to_try:
            try:
                print(f"DEBUG: Trying Model: {model_name}")
                self.model = genai.GenerativeModel(model_name)
                print(f"Gemini API initialized successfully with {model_name}")
                break
            except Exception as model_error:
                print(f"Failed to initialize with model {model_name}: {model_error}")
                continue

        if self.model is None:
            print("ERROR: Could not initialize any available Gemini model")

    def generate_content(self, prompt: str, model: str = None) -> str:
        """
        Generate content using Google Gemini
        """
        if self.model is None and model is None:
            return "Gemini API is not configured. Please set the GEMINI_API_KEY environment variable."

        # If a specific model is requested, create a temporary model instance
        if model is not None:
            try:
                temp_model = genai.GenerativeModel(model)
                response = temp_model.generate_content(prompt)
                result = response.text if response.text else "I couldn't generate a response properly."
                return result
            except Exception as e:
                print(f"Error with specific model {model}: {str(e)}")
                # Check if it's a model not found error
                error_str = str(e).lower()
                if "model" in error_str and ("not found" in error_str or "404" in error_str):
                    # Try to fall back to a default available model
                    if self.model is not None:
                        print(f"Falling back to default model for {model} request")
                        try:
                            response = self.model.generate_content(prompt)
                            result = response.text if response.text else "I couldn't generate a response properly."
                            return result
                        except Exception as fallback_error:
                            print(f"Fallback also failed: {fallback_error}")

                    # If no default model is available or fallback failed, return a user-friendly message
                    if "404 models/gemini-1.5-flash is not found" in str(e):
                        print("Specific model gemini-1.5-flash not available, using default model if possible")
                        # Try to find an available model from the list
                        available_models = [
                            'gemini-1.5-flash',
                            'gemini-1.5-pro',
                            'gemini-1.0-pro',
                            'gemini-pro'
                        ]

                        for alt_model_name in available_models:
                            try:
                                alt_model = genai.GenerativeModel(alt_model_name)
                                response = alt_model.generate_content(prompt)
                                result = response.text if response.text else "I couldn't generate a response properly."
                                print(f"Successfully used alternative model: {alt_model_name}")
                                return result
                            except:
                                continue

                        # If all alternatives fail, return a generic response
                        return "I'm currently experiencing some technical difficulties. Please try again later."
                    else:
                        return "I'm currently experiencing some technical difficulties. Please try again later."
                # Fall back to default model if specific model fails
                if self.model is None:
                    return "Gemini API is not configured. Please set the GEMINI_API_KEY environment variable."

        try:
            response = self.model.generate_content(prompt)
            result = response.text if response.text else "I couldn't generate a response properly."

            # Allow the LLM to respond naturally to various queries
            return result
        except Exception as e:
            print(f"Error calling Gemini API: {str(e)}")
            import traceback
            traceback.print_exc()  # Print full traceback for debugging

            error_msg = str(e)
            # Check if it's a model not found error
            if "model" in error_msg.lower() and ("not found" in error_msg.lower() or "404" in error_msg.lower()):
                # Try to find an available model from the list
                available_models = [
                    'gemini-1.5-flash',
                    'gemini-1.5-pro',
                    'gemini-1.0-pro',
                    'gemini-pro'
                ]

                for alt_model_name in available_models:
                    try:
                        alt_model = genai.GenerativeModel(alt_model_name)
                        response = alt_model.generate_content(prompt)
                        result = response.text if response.text else "I couldn't generate a response properly."
                        print(f"Successfully used alternative model: {alt_model_name}")
                        return result
                    except:
                        continue

                # If all alternatives fail, return a user-friendly message
                return "I'm currently experiencing some technical difficulties. Please try again later."
            elif "API key" in error_msg.lower() or "invalid" in error_msg.lower():
                return "Error: Invalid API Key. Please check your GEMINI_API_KEY in the .env file."
            elif "quota" in error_msg.lower() or "billing" in error_msg.lower():
                return "Error: Billing issue or quota exceeded. Please check your Google Cloud billing setup."
            elif "permission" in error_msg.lower():
                return "Error: Permission denied. Please check API key permissions."
            elif "connection" in error_msg.lower() or "network" in error_msg.lower():
                return "Error: Connection issue. Please check your internet connection."
            else:
                # For other errors, return a user-friendly message instead of raw error
                return "I'm currently experiencing some technical difficulties. Please try again later."

    def chat_completion(self, messages: List[Dict[str, str]]) -> str:
        """
        Simulate a chat completion using the conversation history
        """
        if self.model is None:
            return "Gemini API is not configured. Please set the GEMINI_API_KEY environment variable."

        # Convert messages to a single prompt for Gemini
        conversation_text = ""
        for msg in messages:
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            conversation_text += f"{role.capitalize()}: {content}\n"

        # Add instruction for the AI to respond appropriately
        prompt = f"{conversation_text}\n\nAssistant:"

        return self.generate_content(prompt)