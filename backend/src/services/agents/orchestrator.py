from typing import Dict, Any, Optional
from .intent import IntentUnderstandingAgent
from .mcp_executor import MCPTaskExecutionAgent
from .response_generator import ResponseConfirmationAgent
from sqlmodel import Session, select
from ...models import Message, Conversation, Task
from ...services.database import get_session
from ...services.llm_service import GeminiService
import datetime


class ConversationOrchestratorAgent:
    """
    Primary controller for the chat request lifecycle.
    Coordinates between other agents and manages conversation state.
    """

    def __init__(self):
        self.intent_agent = IntentUnderstandingAgent()
        self.mcp_agent = MCPTaskExecutionAgent()
        self.response_agent = ResponseConfirmationAgent()
        self.llm_service = GeminiService()

    def process_request(self, user_id: int, message: str, conversation_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Process a chat request through the complete lifecycle with strict language enforcement
        """
        try:
            # 1. Load conversation history from database
            conversation_id = self._ensure_conversation_exists(user_id, conversation_id)

            # Load conversation history for context
            conversation_history = self._load_conversation_history(conversation_id)

            # 2. Persist user message to database
            self._persist_user_message(user_id, conversation_id, message)

            # 3. Analyze intent using Intent Understanding Agent
            intent_data = self.intent_agent.analyze_intent(message)

            # ENFORCE GLOBAL LANGUAGE POLICY: Detect user's language ONCE and enforce it globally
            # This language will be enforced for ALL responses (CRUD, LLM, fallback)
            user_language = self._detect_user_language(message)

            # 4. Execute MCP tools via MCP Tool Execution Agent if needed
            tool_results = []
            if intent_data.get('valid_intent'):
                try:
                    tool_result = self.mcp_agent.execute_tool(intent_data['intent'], intent_data['entities'])
                    tool_results.append({
                        'name': intent_data['intent'],
                        'arguments': intent_data['entities'],
                        'result': tool_result
                    })
                except Exception as e:
                    print(f"Error executing tool {intent_data['intent']}: {str(e)}")
                    tool_results.append({
                        'name': intent_data['intent'],
                        'arguments': intent_data['entities'],
                        'result': {
                            'success': False,
                            'error': 'Failed to execute the requested action'
                        }
                    })

            # 5. Generate response based on tool results and LLM availability
            if tool_results:
                try:
                    # If tools were executed, use the response agent to format tool results
                    response = self.response_agent.generate_response(
                        tool_results,
                        user_language  # Use the globally enforced language
                    )

                    # Ensure specific task confirmation message based on language for add_task
                    if tool_results and tool_results[0]['name'] == 'add_task':
                        # Get the actual task text that was stored in the database
                        actual_task_text = tool_results[0]['result'].get('task', {}).get('text', message)
                        if user_language == 'roman_ur':
                            response = f"I've added '{actual_task_text}' to your task list successfully."
                        elif user_language == 'ur':
                            response = f"میں نے '{actual_task_text}' کو آپ کے کام کی فہرست میں کامیابی سے شامل کر لیا ہے۔"
                        else:  # English
                            response = f"I've added '{actual_task_text}' to your task list successfully."
                    else:
                        # Apply language-specific formatting to other responses
                        if user_language == 'roman_ur' and 'not found' in response.lower():
                            response = f"Kuch masla hai, mein '{message}' ko samajh nahi paa raha. Kya aap is tarah se daikh sakte hain: '{message}'?"
                        elif user_language == 'ur' and 'not found' in response.lower():
                            response = f"کچھ مسئلہ ہے، میں '{message}' کو سمجھ نہیں پا رہا۔ کیا آپ اس طرح سے دیکھ سکتے ہیں: '{message}'؟"
                        elif 'not found' in response.lower():
                            response = f"I'm having trouble with '{message}'. Could you rephrase that?"

                    # POST-PROCESSING: Ensure strict language consistency - enforce the globally enforced language
                    response = self._enforce_language_consistency(response, user_language, message)

                except Exception as e:
                    print(f"Error generating response from tool results: {str(e)}")
                    # Fallback response when tool response generation fails
                    if user_language == 'ur':
                        response = "میں فی الحال کچھ مسئلے کی وجہ سے کام نہیں کر سکتا۔ براہ کرم دوبارہ کوشش کریں۔"
                    elif user_language == 'roman_ur':
                        response = "Mein fiihaal kuch masle ki waja se kam nahi kar sakta. Bara-e-meharbani dobara kosish karein."
                    else:
                        response = "I couldn't complete that action right now. Please try again."

                    # POST-PROCESSING: Ensure strict language consistency
                    response = self._enforce_language_consistency(response, user_language, message)
            else:
                # Check if the user asked a non-todo question
                is_todo_related = self._is_todo_related_query(message, user_language)

                # Check if it's a potential task (contains activity words, time references, or seems like a task)
                is_potential_task = self._is_potential_task(message, user_language)

                # If not a todo-related query, try to use LLM for dynamic response
                if not is_todo_related and not is_potential_task:
                    # Try to use LLM for general conversation
                    try:
                        conversation_context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in conversation_history])

                        # Check if this is a simple greeting that should get a direct response
                        message_lower = message.lower().strip()
                        greetings = ['hi', 'hello', 'hey', 'how are you', 'howdy', 'good morning', 'good afternoon', 'good evening']

                        if message_lower in greetings or message_lower.startswith(('hi ', 'hello ', 'hey ', 'how ')):
                            # For greetings, provide immediate friendly response without relying on LLM
                            if user_language == 'roman_ur':
                                if 'how are you' in message_lower:
                                    response = "Main theek hun, shukriya! Aap kaise hain?"
                                elif message_lower in ['hi', 'hello', 'hey']:
                                    response = "Adbhut! Aap ka izhaar karne ke liye shukriya!"
                                elif 'how' in message_lower:
                                    response = "Shabaash! Main poora mahine se bilkul theek hun, aur aap?"
                                else:
                                    response = "Adbhut! Kya main aapki kisi tarah madad kar sakta hun?"
                            else:  # English
                                if 'how are you' in message_lower:
                                    response = "I'm doing well, thanks! How are you?"
                                elif message_lower in ['hi', 'hello', 'hey']:
                                    response = "Hi there! 😊 Thanks for reaching out!"
                                elif 'how' in message_lower:
                                    response = "Great! I've been well for the past month, how about you?"
                                else:
                                    response = "Hi there! How can I help you today?"
                        else:
                            # Use Gemini 1.5 Flash model for all processing to avoid 404/Not Found errors
                            # Create a more specific prompt that ENFORCES the globally detected language
                            if user_language == 'roman_ur':
                                # Roman Urdu prompt - ENFORCE: Reply ONLY in Roman Urdu
                                full_prompt = f"""
                                CONTEXT: You MUST reply ONLY in Roman Urdu. You are responding to a user who used Roman Urdu. NEVER switch languages.

                                Context:
                                {conversation_context}

                                User: {message}

                                Assistant: Respond in Roman Urdu only. You MUST reply ONLY in Roman Urdu. Never switch languages. Acknowledge the user's specific request '{message}' and provide a helpful, complete, human-like, and specific response. Do not ask about task management unless specifically asked. Be direct and helpful. The response must be complete and specific.

                                Example responses:
                                - If asked to add a task: "I've added '{message}' to your task list successfully."
                                - For general inquiries: Provide relevant Roman Urdu response.

                                Response:
                                """
                            else:  # English - ENFORCE: Reply ONLY in English
                                # Strict English response - ENFORCE: Reply ONLY in English
                                full_prompt = f"""
                                CONTEXT: You MUST reply ONLY in English. You are responding to a user who used English. NEVER switch languages.

                                Context:
                                {conversation_context}

                                User: {message}

                                Assistant: Respond in English only. You MUST reply ONLY in English. Never switch languages. Acknowledge the user's specific request '{message}' and provide a helpful, complete, human-like, and specific response. Do not ask about task management unless specifically asked. Be direct and helpful. The response must be complete and specific.

                                Example responses:
                                - If asked to add a task: "I've added '{message}' to your task list successfully."
                                - For general inquiries: Provide relevant English response.

                                Response:
                                """

                            # Use Gemini 1.5 Flash model, with fallback to other models if not available
                            response = self.llm_service.generate_content(full_prompt, model="gemini-1.5-flash")

                        # POST-PROCESSING: Ensure strict language consistency - enforce the globally enforced language
                        response = self._enforce_language_consistency(response, user_language, message)
                    except Exception as e:
                        # If LLM fails, use rule-based fallback
                        print(f"LLM service failed: {str(e)}")

                        # For greetings, provide a friendly response even if LLM fails
                        message_lower = message.lower().strip()
                        greetings = ['hi', 'hello', 'hey', 'how are you', 'howdy', 'good morning', 'good afternoon', 'good evening']

                        if message_lower in greetings or message_lower.startswith(('hi ', 'hello ', 'hey ', 'how ')):
                            if user_language == 'roman_ur':
                                if 'how are you' in message_lower:
                                    response = "Main theek hun, shukriya! Aap kaise hain?"
                                elif message_lower in ['hi', 'hello', 'hey']:
                                    response = "Adbhut! Aap ka izhaar karne ke liye shukriya!"
                                elif 'how' in message_lower:
                                    response = "Shabaash! Main poora mahine se bilkul theek hun, aur aap?"
                                else:
                                    response = "Adbhut! Kya main aapki kisi tarah madad kar sakta hun?"
                            else:  # English
                                if 'how are you' in message_lower:
                                    response = "I'm doing well, thanks! How are you?"
                                elif message_lower in ['hi', 'hello', 'hey']:
                                    response = "Hi there! 😊 Thanks for reaching out!"
                                elif 'how' in message_lower:
                                    response = "Great! I've been well for the past month, how about you?"
                                else:
                                    response = "Hi there! How can I help you today?"
                        else:
                            # Use a more user-friendly fallback instead of showing raw API errors
                            response = self._generate_fallback_response(message, user_language)

                        # POST-PROCESSING: Ensure strict language consistency
                        response = self._enforce_language_consistency(response, user_language, message)
                elif is_potential_task and not intent_data.get('valid_intent'):
                    # If it looks like a task but wasn't caught by intent detection, treat as add_task
                    entities = {'title': message}  # Removed description and user_id since they're not in the schema

                    try:
                        tool_result = self.mcp_agent.execute_tool('add_task', entities)

                        if tool_result.get('success'):
                            tool_results.append({
                                'name': 'add_task',
                                'arguments': entities,
                                'result': tool_result
                            })

                            # Generate response using the response agent
                            response = self.response_agent.generate_response(
                                tool_results,
                                user_language  # Use the globally enforced language
                            )

                            # Ensure specific task confirmation message based on language
                            # Get the actual task text that was stored in the database
                            actual_task_text = tool_results[0]['result'].get('task', {}).get('text', message)
                            if user_language == 'roman_ur':
                                response = f"I've added '{actual_task_text}' to your task list successfully."
                            elif user_language == 'ur':
                                response = f"میں نے '{actual_task_text}' کو آپ کے کام کی فہرست میں کامیابی سے شامل کر لیا ہے۔"
                            else:  # English
                                response = f"I've added '{actual_task_text}' to your task list successfully."

                            # POST-PROCESSING: Ensure strict language consistency
                            response = self._enforce_language_consistency(response, user_language, message)
                        else:
                            # If tool failed, use fallback response
                            print(f"Tool execution failed: {tool_result.get('error', 'Unknown error')}")
                            response = self._generate_fallback_response(message, user_language)

                            # POST-PROCESSING: Ensure strict language consistency
                            response = self._enforce_language_consistency(response, user_language, message)
                    except Exception as e:
                        print(f"Error executing add_task for potential task: {str(e)}")
                        response = self._generate_fallback_response(message, user_language)

                        # POST-PROCESSING: Ensure strict language consistency
                        response = self._enforce_language_consistency(response, user_language, message)
                else:
                    # If no tools were executed, try to use LLM with context, or fall back to rule-based response
                    try:
                        conversation_context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in conversation_history])

                        # Check if this is a simple greeting that should get a direct response
                        message_lower = message.lower().strip()
                        greetings = ['hi', 'hello', 'hey', 'how are you', 'howdy', 'good morning', 'good afternoon', 'good evening']

                        if message_lower in greetings or message_lower.startswith(('hi ', 'hello ', 'hey ', 'how ')):
                            # For greetings, provide immediate friendly response without relying on LLM
                            if user_language == 'roman_ur':
                                if 'how are you' in message_lower:
                                    response = "Main theek hun, shukriya! Aap kaise hain?"
                                elif message_lower in ['hi', 'hello', 'hey']:
                                    response = "Adbhut! Aap ka izhaar karne ke liye shukriya!"
                                elif 'how' in message_lower:
                                    response = "Shabaash! Main poora mahine se bilkul theek hun, aur aap?"
                                else:
                                    response = "Adbhut! Kya main aapki kisi tarah madad kar sakta hun?"
                            else:  # English
                                if 'how are you' in message_lower:
                                    response = "I'm doing well, thanks! How are you?"
                                elif message_lower in ['hi', 'hello', 'hey']:
                                    response = "Hi there! 😊 Thanks for reaching out!"
                                elif 'how' in message_lower:
                                    response = "Great! I've been well for the past month, how about you?"
                                else:
                                    response = "Hi there! How can I help you today?"
                        else:
                            # Use Gemini 1.5 Flash model for all processing to avoid 404/Not Found errors
                            # Create prompt based on globally enforced language
                            if user_language == 'roman_ur':
                                # Roman Urdu prompt - ENFORCE: Reply ONLY in Roman Urdu
                                full_prompt = f"""
                                CONTEXT: You MUST reply ONLY in Roman Urdu. You are responding to a user who used Roman Urdu. NEVER switch languages.

                                Context:
                                {conversation_context}

                                User: {message}

                                Assistant: Respond in Roman Urdu only. You MUST reply ONLY in Roman Urdu. Never switch languages. Acknowledge the user's specific request '{message}' and provide a helpful, complete, human-like, and specific response. Do not ask about task management unless specifically asked. Be direct and helpful. The response must be complete and specific.

                                Example responses:
                                - If asked to add a task: "I've added '{message}' to your task list successfully."
                                - For general inquiries: Provide relevant Roman Urdu response.

                                Response:
                                """
                            else:  # English - ENFORCE: Reply ONLY in English
                                # Strict English response - ENFORCE: Reply ONLY in English
                                full_prompt = f"""
                                CONTEXT: You MUST reply ONLY in English. You are responding to a user who used English. NEVER switch languages.

                                Context:
                                {conversation_context}

                                User: {message}

                                Assistant: Respond in English only. You MUST reply ONLY in English. Never switch languages. Acknowledge the user's specific request '{message}' and provide a helpful, complete, human-like, and specific response. Do not ask about task management unless specifically asked. Be direct and helpful. The response must be complete and specific.

                                Example responses:
                                - If asked to add a task: "I've added '{message}' to your task list successfully."
                                - For general inquiries: Provide relevant English response.

                                Response:
                                """

                            # Use Gemini 1.5 Flash model, with fallback to other models if not available
                            response = self.llm_service.generate_content(full_prompt, model="gemini-1.5-flash")

                        # POST-PROCESSING: Ensure strict language consistency - enforce the globally enforced language
                        response = self._enforce_language_consistency(response, user_language, message)
                    except Exception as e:
                        # If LLM fails, use rule-based fallback
                        print(f"LLM service failed: {str(e)}, using fallback response")

                        # For greetings, provide a friendly response even if LLM fails
                        message_lower = message.lower().strip()
                        greetings = ['hi', 'hello', 'hey', 'how are you', 'howdy', 'good morning', 'good afternoon', 'good evening']

                        if message_lower in greetings or message_lower.startswith(('hi ', 'hello ', 'hey ', 'how ')):
                            if user_language == 'roman_ur':
                                if 'how are you' in message_lower:
                                    response = "Main theek hun, shukriya! Aap kaise hain?"
                                elif message_lower in ['hi', 'hello', 'hey']:
                                    response = "Adbhut! Aap ka izhaar karne ke liye shukriya!"
                                elif 'how' in message_lower:
                                    response = "Shabaash! Main poora mahine se bilkul theek hun, aur aap?"
                                else:
                                    response = "Adbhut! Kya main aapki kisi tarah madad kar sakta hun?"
                            else:  # English
                                if 'how are you' in message_lower:
                                    response = "I'm doing well, thanks! How are you?"
                                elif message_lower in ['hi', 'hello', 'hey']:
                                    response = "Hi there! 😊 Thanks for reaching out!"
                                elif 'how' in message_lower:
                                    response = "Great! I've been well for the past month, how about you?"
                                else:
                                    response = "Hi there! How can I help you today?"
                        else:
                            response = self._generate_fallback_response(message, user_language)

                        # POST-PROCESSING: Ensure strict language consistency
                        response = self._enforce_language_consistency(response, user_language, message)

            # 6. Persist assistant message to database
            self._persist_assistant_message(user_id, conversation_id, response)

            # 7. Return structured response
            return {
                'conversation_id': conversation_id,
                'response': response,
                'tool_calls': tool_results
            }
        except Exception as e:
            print(f"Critical error in process_request: {str(e)}")
            # Return a safe fallback response without exposing internal errors
            # Use English as default fallback language
            return {
                'conversation_id': conversation_id or 0,
                'response': "I'm sorry, I encountered an issue processing your request. Please try again.",
                'tool_calls': []
            }

    def _enforce_language_consistency(self, response, expected_language, original_message):
        """
        Post-process the response to ensure it matches the expected language.
        If there's a mismatch, return an appropriate response in the correct language.
        """
        if expected_language == 'en':
            # If English is expected but response contains non-English characters, return English
            if not all(ord(c) < 128 or c.isspace() or c in '.,!?;:-_()[]{}"\'`~@#$%^&*+=|\\<>/0123456789' for c in response if c.isalpha()):
                return f"I have processed '{original_message}'. How else can I assist you?"
        elif expected_language == 'roman_ur':
            # For Roman Urdu, ensure response is in Roman script
            # This is a simplified check - in practice, you'd want more sophisticated detection
            pass  # Roman Urdu is typically in Latin script

        return response

    def _detect_user_language(self, message: str) -> str:
        """
        Detect the user's input language globally for the entire request.
        Returns 'en' for English, 'roman_ur' for Roman Urdu.
        This language will be enforced globally for ALL responses.
        """
        # Check if user's message contains English characters
        user_has_english = any(c.isalpha() and ord(c) < 128 for c in message)

        # Check if user's message contains Roman Urdu indicators (common Roman Urdu words)
        message_lower = message.lower()
        roman_urdu_indicators = [
            'kal', 'subah', 'sham', 'raat', 'hai', 'hain', 'karna', 'kar', 'karo',
            'karne', 'ka', 'ke', 'ki', 'ko', 'main', 'mein', 'pehla', 'dosra',
            'teesra', 'din', 'mahina', 'saal', 'tha', 'hoga', 'kya', 'kyun', 'kese',
            'kidhar', 'kon', 'konse', 'yeh', 'woh', 'ye', 'wo', 'par', 'baar', 'baad',
            'phir', 'ab', 'tab', 'jab', 'kab', 'le', 'liye', 'tak', 'takreeban', 'thora',
            'bohat', 'ziada', 'kam', 'zyada', 'hamesha', 'kabhi', 'shayed', 'zaroor',
            'milna', 'mil', 'milne', 'de', 'do', 'diya', 'di', 'ja', 'jana', 'jaye',
            'aya', 'aye', 'aaya', 'aaye', 'nikal', 'nikale', 'nikala', 'chalo', 'chale',
            'chal', 'raha', 'rahin', 'rahe', 'padh', 'padhai', 'likh', 'likha', 'likhe',
            'ban', 'bana', 'banaya', 'banye', 'uth', 'utho', 'ulta', 'seedha', 'age',
            'piche', 'upar', 'neechay', 'bahar', 'andhar', 'sath', 'bin', 'kehlana',
            'kehlao', 'sojao', 'so', 'utho', 'kaam', 'kam', 'karna', 'samajh', 'samjh',
            'samajhna', 'samjhna', 'sikho', 'sikhao'
        ]

        user_has_roman_urdu = any(indicator in message_lower for indicator in roman_urdu_indicators)

        # Determine response language based on user input - ENFORCE GLOBAL POLICY
        if user_has_english and not user_has_roman_urdu:
            return 'en'  # English input detected - enforce English globally
        elif user_has_roman_urdu:
            return 'roman_ur'  # Roman Urdu input detected - enforce Roman Urdu globally
        else:
            # Default to English if uncertain - but still enforce globally
            return 'en'

    def _is_todo_related_query(self, message: str, language: str = 'en') -> bool:
        """
        Check if the user's message is related to todo tasks
        """
        message_lower = message.lower()

        # Common keywords related to tasks/todo management
        task_keywords = [
            'task', 'todo', 'work', 'job', 'do', 'make', 'buy', 'call', 'schedule',
            'remind', 'list', 'complete', 'finish', 'done', 'add', 'create', 'delete',
            'remove', 'update', 'edit', 'change', 'show', 'display', 'my', 'pending',
            'active', 'completed', 'kam', 'kaam', 'کام', 'کرنا', 'کرو', 'کر لو', 'کریں'
        ]

        # Check if any task-related keyword is present
        for keyword in task_keywords:
            if keyword in message_lower:
                return True

        # If no task keywords found, it's likely a non-todo question
        return False

    def _is_potential_task(self, message: str, language: str = 'en') -> bool:
        """
        Check if the message looks like a potential task (contains time references, activities, etc.)
        """
        message_lower = message.lower()

        # Keywords that suggest a task needs to be done
        time_keywords = [
            'kal', 'subha', 'subah', 'sham', 'raat', 'bjy', 'baje', 'time', 'din', 'din',
            'afternoon', 'evening', 'morning', 'tomorrow', 'today', 'yesterday', 'later',
            'meeting', 'appointment', 'call', 'visit', 'work', 'job', 'assignment', 'project'
        ]

        # Activity keywords that suggest tasks
        activity_keywords = [
            'karna', 'kar', 'karo', 'karen', 'do', 'make', 'buy', 'sell', 'go', 'come',
            'attend', 'visit', 'call', 'send', 'write', 'read', 'study', 'complete', 'finish',
            'complete', 'finish', 'done', 'attend', 'participate', 'join', 'organize', 'plan'
        ]

        # Combine all keywords
        all_keywords = time_keywords + activity_keywords

        # Count how many potential task-related keywords are in the message
        keyword_count = sum(1 for keyword in all_keywords if keyword in message_lower)

        # If there are 1 or more keywords that suggest a task, treat as potential task
        return keyword_count >= 1

    def _generate_fallback_response(self, message: str, language: str = 'en') -> str:
        """
        Generate a fallback response when LLM is unavailable
        This response is also enforced with the globally detected language.
        """
        # Check if the message is a greeting that should get a friendly response
        message_lower = message.lower().strip()
        greetings = ['hi', 'hello', 'hey', 'how are you', 'howdy', 'good morning', 'good afternoon', 'good evening']

        if message_lower in greetings or message_lower.startswith(('hi ', 'hello ', 'hey ', 'how ')):
            if language == 'ur':
                if 'how are you' in message_lower:
                    return "میں بہترین ہوں، شکریہ! آپ کیسے ہیں؟"
                elif message_lower in ['hi', 'hello', 'hey']:
                    return "سلام! کیسے ہو؟"
                else:
                    return "میں یہاں ہوں کہ آپ کی مدد کر سکوں۔"
            elif language == 'roman_ur':
                if 'how are you' in message_lower:
                    return "Main theek hun, shukriya! Aap kaise hain?"
                elif message_lower in ['hi', 'hello', 'hey']:
                    return "Adbhut! Aap ka izhaar karne ke liye shukriya!"
                else:
                    return "Main yahan hun ke aap ki madad kar sakoon."
            else:  # English
                if 'how are you' in message_lower:
                    return "I'm doing well, thanks! How are you?"
                elif message_lower in ['hi', 'hello', 'hey']:
                    return "Hi there! 😊 Thanks for reaching out!"
                else:
                    return "Hi there! How can I help you today?"
        else:
            # For non-greeting messages, return the standard fallback
            if language == 'ur':
                return f"میں '{message}' کے بارے میں کام کر رہا ہوں۔"
            elif language == 'roman_ur':
                return f"Mein '{message}' par kaam kar raha hun."
            else:
                return f"I'm processing '{message}'."

    def _ensure_conversation_exists(self, user_id: int, conversation_id: Optional[int]) -> int:
        """
        Ensure a conversation exists, creating one if needed
        """
        with get_session() as session:
            if conversation_id is None:
                # Create new conversation
                conversation = Conversation(user_id=user_id)
                session.add(conversation)
                session.commit()
                session.refresh(conversation)
                return conversation.id
            else:
                # Verify conversation exists and belongs to user
                stmt = select(Conversation).where(
                    Conversation.id == conversation_id,
                    Conversation.user_id == user_id
                )
                existing_conv = session.exec(stmt).first()
                if not existing_conv:
                    # Create new conversation if not found
                    conversation = Conversation(user_id=user_id)
                    session.add(conversation)
                    session.commit()
                    session.refresh(conversation)
                    return conversation.id
                return conversation_id

    def _persist_user_message(self, user_id: int, conversation_id: int, content: str):
        """
        Persist user message to database
        """
        with get_session() as session:
            message = Message(
                user_id=user_id,
                conversation_id=conversation_id,
                role='user',
                content=content
            )
            session.add(message)
            session.commit()

    def _load_conversation_history(self, conversation_id: int, limit: int = 10) -> list:
        """
        Load conversation history from database
        """
        with get_session() as session:
            from sqlalchemy import desc
            from ...models import Message

            stmt = select(Message).where(
                Message.conversation_id == conversation_id
            ).order_by(desc(Message.created_at)).limit(limit)

            messages = session.exec(stmt).all()
            # Reverse to get chronological order (oldest first)
            return [{
                'role': msg.role,
                'content': msg.content,
                'timestamp': msg.created_at
            } for msg in reversed(messages)]

    def _persist_assistant_message(self, user_id: int, conversation_id: int, content: str):
        """
        Persist assistant message to database
        """
        with get_session() as session:
            message = Message(
                user_id=user_id,
                conversation_id=conversation_id,
                role='assistant',
                content=content
            )
            session.add(message)
            session.commit()