from typing import Dict, Any, List


class ResponseConfirmationAgent:
    """
    Generate friendly, user-facing responses.
    Converts tool results into human-friendly messages in the appropriate language.
    """

    def generate_response(self, tool_results: List[Dict[str, Any]], language: str = 'en') -> str:
        """
        Generate a user-friendly response based on tool results
        """
        try:
            if not tool_results:
                # If no tools were called, generate a more flexible response that acknowledges the input
                if language == 'ur':
                    return "میں آپ کے کمانڈ کی تشریح میں مشکل محسوس کر رہا ہوں۔ کیا آپ اسے دوبارہ بیان کر سکتے ہیں؟"
                elif language == 'roman_ur':
                    return "Mein apke message ki tafseer mein mushkilat ka samna kar raha hun. Kya aap us ko dobara bayan kar sakte hain?"
                else:
                    return "I'm trying to understand your request. Could you please rephrase it or be more specific?"

            # Process the first tool result (in a more complex system, we might process all results)
            result = tool_results[0]['result']

            if result.get('success'):
                message = result.get('message', '')

                # If the language is Urdu or Roman Urdu, translate or adapt the message
                if language == 'ur':
                    # Translate common success messages to Urdu script
                    if 'added successfully' in message.lower() or 'save' in message.lower():
                        task_id = result.get('task_id', 'unknown')
                        return f"✅ کام کامیابی سے شامل کر دیا گیا - ID: {task_id}"
                    elif 'marked as completed' in message.lower():
                        return "✅ کام کامیابی سے مکمل کر دیا گیا"
                    elif 'deleted successfully' in message.lower():
                        return "✅ کام کامیابی سے حذف کر دیا گیا"
                    elif 'updated successfully' in message.lower():
                        return "✅ کام کامیابی سے اپ ڈیٹ کر دیا گیا"
                    elif 'listed' in message.lower() or 'found' in message.lower():
                        task_count = result.get('count', 0)
                        if task_count == 0:
                            return "آپ کے پاس کوئی کام نہیں ہیں۔"
                        else:
                            return f"میں نے {task_count} کام تلاش کیے"
                    else:
                        # Return original message if no specific translation
                        return f"✅ {message.replace('Task', 'کام').replace('completed', 'مکمل')}"
                elif language == 'roman_ur':
                    # Translate common success messages to Roman Urdu
                    if 'added successfully' in message.lower() or 'save' in message.lower():
                        task_id = result.get('task_id', 'unknown')
                        return f"Theek hai, task save kar liya hai! - ID: {task_id}"
                    elif 'marked as completed' in message.lower():
                        return "✅ Kam kamyaabi se mukammal kar diya gaya"
                    elif 'deleted successfully' in message.lower():
                        return "✅ Kam kamyaabi se hazf kar diya gaya"
                    elif 'updated successfully' in message.lower():
                        return "✅ Kam kamyaabi se update kar diya gaya"
                    elif 'listed' in message.lower() or 'found' in message.lower():
                        task_count = result.get('count', 0)
                        if task_count == 0:
                            return "Aap ke paas koi kam nahi hain."
                        else:
                            return f"Mein ne {task_count} kam talash kiye"
                    else:
                        # Return message adapted for Roman Urdu
                        return f"Theek hai, task save kar liya hai!"
                else:
                    # English response
                    if 'added successfully' in message.lower() or 'save' in message.lower():
                        task_id = result.get('task_id', 'unknown')
                        return f"✅ {message} - Task ID: {task_id}"
                    else:
                        return f"✅ {message}"
            else:
                # Handle error case
                error_msg = result.get('error', 'An error occurred')

                # Log the actual error for debugging
                print(f"Tool execution failed: {error_msg}")

                if language == 'ur':
                    return "میں فی الحال کچھ مسئلے کی وجہ سے کام نہیں کر سکتا۔ براہ کرم دوبارہ کوشش کریں۔"
                elif language == 'roman_ur':
                    return "Mein fiihaal kuch masle ki waja se kam nahi kar sakta. Bara-e-meharbani dobara kosish karein."
                else:
                    return "I couldn't complete that action right now. Please try again."
        except Exception as e:
            print(f"Error in generate_response: {str(e)}")
            # Safe fallback response
            if language == 'ur':
                return "میں فی الحال کچھ مسئلے کی وجہ سے کام نہیں کر سکتا۔ براہ کرم دوبارہ کوشش کریں۔"
            elif language == 'roman_ur':
                return "Mein fiihaal kuch masle ki waja se kam nahi kar sakta. Bara-e-meharbani dobara kosish karein."
            else:
                return "I couldn't complete that action right now. Please try again."

    def format_task_list(self, tasks: List[Dict[str, Any]], language: str = 'en') -> str:
        """
        Format a list of tasks for display to the user
        """
        if not tasks:
            if language == 'ur':
                return "آپ کے پاس کوئی کام نہیں ہیں۔"
            else:
                return "You have no tasks."

        if language == 'ur':
            response = "آپ کے کام:\n"
            for i, task in enumerate(tasks, 1):
                status = "مکمل" if task.get('completed', False) else "زیر التوا"
                response += f"{i}. {task.get('title', 'بغیر عنوان')} [{status}]\n"
        else:
            response = "Your tasks:\n"
            for i, task in enumerate(tasks, 1):
                status = "completed" if task.get('completed', False) else "pending"
                response += f"{i}. {task.get('title', 'No title')} [{status}]\n"

        return response

    def generate_follow_up_suggestions(self, language: str = 'en') -> str:
        """
        Generate follow-up suggestions for the user
        """
        if language == 'ur':
            return "کیا میں آپ کا کوئی اور کام کر سکتا ہوں؟"
        else:
            return "Is there anything else I can help you with?"