"""
AI service integration layer.
"""
import time
import openai
import anthropic
from django.conf import settings
from .models import Conversation, Message, UsageEvent


class AIService:
    """Unified AI service for interacting with different providers."""
    
    def __init__(self):
        self.openai_client = None
        self.anthropic_client = None
        
        if settings.OPENAI_API_KEY:
            openai.api_key = settings.OPENAI_API_KEY
            self.openai_client = openai
        
        if settings.ANTHROPIC_API_KEY:
            self.anthropic_client = anthropic.Anthropic(
                api_key=settings.ANTHROPIC_API_KEY
            )
    
    def generate_response(self, conversation, user_message, model):
        """Generate AI response for a conversation."""
        start_time = time.time()
        
        # Get conversation history
        messages = conversation.messages.order_by('created_at')
        message_history = []
        
        for msg in messages:
            message_history.append({
                'role': msg.role,
                'content': msg.content
            })
        
        # Add current user message
        message_history.append({
            'role': 'user',
            'content': user_message.content
        })
        
        # Route to appropriate provider
        provider_code = model.provider.code.lower()
        
        if provider_code == 'openai':
            return self._generate_openai_response(
                message_history, model, start_time
            )
        elif provider_code == 'anthropic':
            return self._generate_anthropic_response(
                message_history, model, start_time
            )
        else:
            raise ValueError(f"Unsupported provider: {provider_code}")
    
    def _generate_openai_response(self, messages, model, start_time):
        """Generate response using OpenAI API."""
        if not self.openai_client:
            raise ValueError("OpenAI API key not configured")
        
        try:
            response = self.openai_client.ChatCompletion.create(
                model=model.code,
                messages=messages,
                max_tokens=4000,
                temperature=0.7
            )
            
            latency_ms = int((time.time() - start_time) * 1000)
            
            return {
                'content': response.choices[0].message.content,
                'token_in': response.usage.prompt_tokens,
                'token_out': response.usage.completion_tokens,
                'points_charged': self._calculate_points(model, response.usage),
                'latency_ms': latency_ms,
                'request_id': response.id
            }
            
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    def _generate_anthropic_response(self, messages, model, start_time):
        """Generate response using Anthropic API."""
        if not self.anthropic_client:
            raise ValueError("Anthropic API key not configured")
        
        try:
            # Convert messages to Anthropic format
            system_message = None
            conversation_messages = []
            
            for msg in messages:
                if msg['role'] == 'system':
                    system_message = msg['content']
                else:
                    conversation_messages.append({
                        'role': msg['role'],
                        'content': msg['content']
                    })
            
            response = self.anthropic_client.messages.create(
                model=model.code,
                max_tokens=4000,
                messages=conversation_messages,
                system=system_message
            )
            
            latency_ms = int((time.time() - start_time) * 1000)
            
            return {
                'content': response.content[0].text,
                'token_in': response.usage.input_tokens,
                'token_out': response.usage.output_tokens,
                'points_charged': self._calculate_points(model, response.usage),
                'latency_ms': latency_ms,
                'request_id': response.id
            }
            
        except Exception as e:
            raise Exception(f"Anthropic API error: {str(e)}")
    
    def _calculate_points(self, model, usage):
        """Calculate points based on usage and model pricing."""
        # This is a simplified calculation
        # In production, you'd use the ModelPricing model
        if hasattr(usage, 'prompt_tokens') and hasattr(usage, 'completion_tokens'):
            # OpenAI format
            input_tokens = usage.prompt_tokens
            output_tokens = usage.completion_tokens
        elif hasattr(usage, 'input_tokens') and hasattr(usage, 'output_tokens'):
            # Anthropic format
            input_tokens = usage.input_tokens
            output_tokens = usage.output_tokens
        else:
            return 1  # Default minimum
        
        # Simple point calculation (1 point per 1000 tokens)
        points = (input_tokens + output_tokens) // 1000 + 1
        return max(points, 1)
