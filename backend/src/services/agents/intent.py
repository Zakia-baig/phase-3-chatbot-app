import re
from typing import Dict, Any, Optional


class IntentUnderstandingAgent:
    """
    Understand user intent and language (English or Urdu).
    Maps natural language to appropriate MCP tools.
    """

    def __init__(self):
        # Define patterns for different intents in English, Urdu, and mixed language
        self.patterns = {
            'add_task': [
                r'add.*task.*to\s+(.+)',  # "add a task to buy groceries"
                r'add\s+my\s+task\s+(.+)',  # "add my task shopping" - specific pattern for the example
                r'create.*task.*to\s+(.+)',  # "create a task to call mom"
                r'new.*task.*to\s+(.+)',  # "new task to schedule meeting"
                r'add.*task.*for\s+(.+)',  # "add task for shopping"
                r'add.*task\s+(.+)',  # "add task milk buying"
                r'buy\s+(.+)',  # "buy laptop" - simple command
                r'purchase\s+(.+)',  # "purchase groceries"
                r'get\s+(.+)',  # "get milk"
                r'prepare\s+(.+)',  # "prepare lecture"
                r'schedule\s+(.+)',  # "schedule meeting"
                r'call\s+(.+)',  # "call mom"
                r'make\s+(.+)',  # "make appointment"
                r'do\s+(.+)',  # "do homework"
                r'complete\s+(.+)',  # "complete assignment"
                r'finish\s+(.+)',  # "finish project"
                r'work.*on\s+(.+)',  # "work on presentation"
                # Removed problematic patterns that caused the bug:
                # r'buy.*(.+)',      # This was capturing only the last character
                # r'purchase.*(.+)', # This was capturing only the last character
                # r'get.*(.+)',      # This was capturing only the last character
                # r'prepare.*(.+)',  # This was capturing only the last character
                # r'schedule.*(.+)', # This was capturing only the last character
                # r'call.*(.+)',     # This was capturing only the last character
                # r'make.*(.+)',     # This was capturing only the last character
                # r'do.*(.+)',       # This was capturing only the last character
                # r'complete.*(.+)', # This was capturing only the last character
                # r'finish.*(.+)',   # This was capturing only the last character
                # r'work.*on.*(.+)', # This was capturing only the last character
                r'نئے.*کام.*کا.*اندراج.*کریں.*(.+)',  # Urdu for adding tasks
                r'کام.*شامل.*کریں.*(.+)',  # Urdu for adding tasks
                r'کام.*ڈالو.*(.+)',  # Roman Urdu "kam daloo"
                r'ek.*task.*add.*karo.*(.+)',  # Mixed "ek task add karo"
                r'task.*add.*kardo.*(.+)',  # Mixed "task add kardo"
            ],
            'list_tasks': [
                r'(show|list|display|my)\s*(all\s*)?(tasks|todos|to-dos)',  # "show my tasks"
                r'(show|list|display)\s*(completed|done)\s*(tasks|todos)',  # "show completed tasks"
                r'(show|list|display)\s*(pending|active)\s*(tasks|todos)',  # "show pending tasks"
                r'mere.*tasks.*dikhao',  # Roman Urdu "mere tasks dikhao"
                r'mere.*pending.*tasks.*dikhao',  # Roman Urdu "mere pending tasks dikhao"
                r'میرے.*کام.*دکھاؤ',  # Urdu for "show my tasks"
                r'سارے.*کام.*دکھاؤ',  # Urdu for "show all tasks"
                r'pending.*tasks.*dikhao',  # Roman Urdu "pending tasks dikhao"
            ],
            'complete_task': [
                r'(mark|complete|finish|done).*task.*(\d+)',  # "mark task 3 as complete"
                r'(mark|complete|finish|done).*task.*id.*(\d+)',  # "mark task id 3 as complete"
                r'kam.*(\d+).*complete.*kardo',  # Mixed "kam 3 complete kardo"
                r'کام\s*(\d+)\s*مکمل\s*کریں',  # Urdu for "complete task X"
                r'task.*(\d+).*poora.*karo',  # Mixed "task 3 poora karo"
            ],
            'delete_task': [
                r'(delete|remove|cancel|eliminate).*task.*(\d+)',  # "delete task 5"
                r'delete.*this.*task',  # "delete this task"
                r'remove.*this.*task',  # "remove this task"
                r'یہ.*کام.*delete.*کر.*دو',  # Urdu for "delete this task"
                r'کام.*(\d+).*حذف.*کریں',  # Urdu for "delete task X"
                r'task.*(\d+).*delete.*kardo',  # Mixed "task 3 delete kardo"
                r'kam.*(\d+).*remove.*kardo',  # Mixed "kam 3 remove kardo"
            ],
            'update_task': [
                r'(change|update|modify|edit).*task.*(\d+)',  # "change task 1"
                r'(change|update|modify|edit).*task.*title',  # "change task title"
                r'(change|update|modify|edit).*task.*description',  # "change task description"
                r'کام.*کا.*عنوان.*تبدیل.*کریں',  # Urdu for "change task title"
                r'task.*(\d+).*update.*karo',  # Mixed "task 3 update karo"
            ]
        }

    def analyze_intent(self, user_message: str) -> Dict[str, Any]:
        """
        Analyze the user message to determine intent and extract entities
        """
        # Detect language (simple heuristic based on character ranges)
        detected_language = self._detect_language(user_message)

        # Determine intent and extract entities
        intent, entities = self._extract_intent_and_entities(user_message.lower().strip())

        return {
            'detected_language': detected_language,
            'intent': intent,
            'entities': entities,
            'valid_intent': intent is not None
        }

    def _detect_language(self, text: str) -> str:
        """
        Detect if the text is in English, Roman Urdu, or Urdu based on character ranges and common words.
        For Roman Urdu (English letters but Urdu meaning), return 'roman_ur'.
        """
        # Urdu characters range from U+0600 to U+06FF
        urdu_chars = sum(1 for char in text if '\u0600' <= char <= '\u06FF')
        total_chars = len([char for char in text if char.isalpha()])

        # Check for Roman Urdu patterns (English letters but common Roman Urdu words)
        text_lower = text.lower()
        roman_urdu_indicators = [
            'kal', 'subah', 'subha', 'sham', 'raat', 'hai', 'hain', 'karna', 'kar', 'karo',
            'karne', 'ka', 'ke', 'ki', 'ko', 'maiں', 'main', 'mein', 'pehla', 'dosra',
            'teesra', 'din', 'mahina', 'saal', 'tha', 'hoga', 'hogi', 'kya', 'kyun', 'kese',
            'kidhar', 'kon', 'konse', 'yeh', 'woh', 'ye', 'wo', 'par', 'baar', 'baad',
            'phir', 'ab', 'tab', 'jab', 'kab', 'le', 'liye', 'tak', 'takreeban', 'thora',
            'bohat', 'ziada', 'kam', 'zyada', 'hamesha', 'kabhi', 'shayed', 'zaroor',
            'milna', 'mil', 'milne', 'de', 'do', 'diya', 'di', 'ja', 'jana', 'jaye',
            'aya', 'aye', 'aaya', 'aaye', 'nikal', 'nikale', 'nikala', 'chalo', 'chale',
            'chal', 'raha', 'rahin', 'raha', 'rahin', 'rahe', 'padh', 'padhai', 'likh',
            'likha', 'likhe', 'ban', 'bana', 'banaya', 'banye', 'uth', 'utho', 'ulta',
            'seedha', 'age', 'piche', 'upar', 'neechay', 'bahar', 'andhar', 'sath', 'bin',
            'kehlana', 'kehlao', 'sojao', 'so', 'utho', 'kaam', 'kam', 'karna', 'samajh',
            'samjh', 'samajhna', 'samjhna', 'sikho', 'sikhao', 'sikha', 'taraqi', 'madad',
            'zarurat', 'waqt', 'kaam', 'mehnat', 'irtiqa', 'taleem', 'zindagi', 'paisa',
            'ghar', 'family', 'dost', 'dushman', 'khushi', 'gham', 'tashreef', 'mehman'
        ]

        # Count Roman Urdu indicator words
        roman_urdu_word_count = sum(1 for word in roman_urdu_indicators if word in text_lower)

        # Also check for common Roman Urdu phrases or sentence patterns
        roman_urdu_patterns = [
            'mein ', 'tum ', 'wo ', 'yeh ', 'kya ', 'kyun ', 'kahan ', 'kab ', 'kaise ',
            'hota hai', 'hoti hai', 'hote hain', 'karunga', 'karungi', 'karogi', 'karoge',
            'karta hun', 'kartay hain', 'karti hai', 'karte hain', 'chahye', 'chahiye'
        ]

        pattern_matches = sum(1 for pattern in roman_urdu_patterns if pattern in text_lower)

        if total_chars > 0 and (urdu_chars / total_chars) > 0.3:
            return 'ur'
        elif roman_urdu_word_count > 0 or pattern_matches > 0:
            return 'roman_ur'
        else:
            # For mixed language or English dominant, return 'en'
            # This allows the system to work with mixed English-Urdu commands
            return 'en'

    def _extract_intent_and_entities(self, text: str) -> tuple[Optional[str], Dict[str, Any]]:
        """
        Extract intent and entities from the text
        """
        for intent, patterns in self.patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    groups = match.groups()

                    # Different intents have different entity structures
                    if intent == 'add_task':
                        # Extract task title/description
                        title = groups[0].strip() if groups else ""
                        return intent, {'title': title, 'description': None}

                    elif intent == 'list_tasks':
                        # Check if filtering for completed/active
                        if 'completed' in text or 'done' in text or 'مکمل' in text:
                            return intent, {'completed_only': True, 'active_only': False}
                        elif 'pending' in text or 'active' in text or 'زیر التوا' in text:
                            return intent, {'completed_only': False, 'active_only': True}
                        else:
                            return intent, {'completed_only': False, 'active_only': False}

                    elif intent in ['complete_task', 'delete_task']:
                        # Extract task ID
                        task_id_str = groups[0] if groups else None
                        if task_id_str and task_id_str.isdigit():
                            return intent, {'task_id': int(task_id_str)}
                        else:
                            # If no specific ID, return generic intent for clarification
                            return intent, {}

                    elif intent == 'update_task':
                        # Extract task ID if available
                        task_id_str = groups[0] if len(groups) > 0 else None
                        if task_id_str and task_id_str.isdigit():
                            return intent, {'task_id': int(task_id_str)}
                        else:
                            return intent, {}

        # If no pattern matched, return unknown intent
        return None, {}

    def normalize_mixed_language(self, text: str) -> str:
        """
        Normalize mixed English-Urdu commands
        Currently just returns the text as-is, but can be enhanced
        """
        return text