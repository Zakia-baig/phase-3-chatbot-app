import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';

const HomePage = () => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      text: 'Hello! I\'m your Todo AI assistant. You can manage your tasks in English or Urdu.',
      sender: 'assistant',
      timestamp: '' // Will be set on client side
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [currentUser] = useState({ id: 1 }); // Default user ID
  const [currentConversationId, setCurrentConversationId] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [newTask, setNewTask] = useState('');

  const scrollRef = useRef(null);

  // Initialize the welcome message timestamp on client side
  useEffect(() => {
    if (typeof window !== 'undefined' && messages.length > 0 && messages[0].timestamp === '') {
      setMessages(prevMessages =>
        prevMessages.map((msg, index) =>
          index === 0 ? { ...msg, timestamp: new Date().toISOString() } : msg
        )
      );
    }

    // Also update any tasks that have empty timestamps
    if (typeof window !== 'undefined' && tasks.some(task => task.createdAt === '')) {
      setTasks(prevTasks =>
        prevTasks.map(task =>
          task.createdAt === '' ? { ...task, createdAt: new Date().toISOString() } : task
        )
      );
    }
  }, []);

  // Auto-scroll to latest message whenever messages array updates
  useEffect(() => {
    // Use requestAnimationFrame to ensure DOM is updated before scrolling
    // Only run on client side
    if (typeof window !== 'undefined') {
      requestAnimationFrame(() => {
        if (scrollRef.current) {
          scrollRef.current.scrollIntoView({ behavior: 'smooth' });
        }
      });
    }
  }, [messages]);

  // Function to detect if text is in Urdu (Pure Urdu script)
  const isUrduText = (text) => {
    // Urdu characters range from U+0600 to U+06FF
    const urduRegex = /[\u0600-\u06FF]/;
    const urduChars = (text.match(urduRegex) || []).length;
    const totalChars = text.replace(/\s/g, '').length;

    return totalChars > 0 && (urduChars / totalChars) > 0.3;
  };

  // Function to determine text direction based on content
  const getTextDirection = (text) => {
    // Urdu characters range from U+0600 to U+06FF
    const urduRegex = /[\u0600-\u06FF]/;
    const urduChars = (text.match(urduRegex) || []).length;
    const totalChars = text.replace(/\s/g, '').length;

    // Check for Roman Urdu patterns (common Roman Urdu words)
    const textLower = text.toLowerCase();
    const romanUrduIndicators = [
      'kal', 'subah', 'sham', 'raat', 'hai', 'hain', 'karna', 'kar', 'karo',
      'karne', 'ka', 'ke', 'ki', 'ko', 'maiں', 'main', 'mein', 'pehla', 'dosra',
      'teesra', 'din', 'mahina', 'saal', 'tha', 'hoga', 'kya', 'kyun', 'kese',
      'kidhar', 'kon', 'konse', 'yeh', 'woh', 'ye', 'wo', 'par', 'baar', 'baad',
      'phir', 'ab', 'tab', 'jab', 'kab', 'le', 'do', 'diya', 'di', 'ja', 'jana', 'jaye',
      'aya', 'aye', 'aaya', 'aaye', 'nikal', 'nikale', 'nikala', 'chalo', 'chale',
      'chal', 'raha', 'rahin', 'rahe', 'padh', 'padhai', 'likh', 'likha', 'likhe',
      'ban', 'bana', 'banaya', 'banye', 'uth', 'utho', 'ulta', 'seedha', 'age',
      'piche', 'upar', 'neechay', 'bahar', 'andhar', 'sath', 'bin', 'kehlana',
      'kehlao', 'sojao', 'so', 'utho', 'kaam', 'kam', 'karna', 'samajh', 'samjh',
      'samajhna', 'samjhna', 'sikho', 'sikhao'
    ];

    // Count Roman Urdu indicator words
    const romanUrduWordCount = romanUrduIndicators.filter(word => textLower.includes(word)).length;

    // Return 'rtl' if there are Urdu characters, otherwise 'ltr' (handles Roman Urdu as LTR)
    // Roman Urdu (English letters) should remain LTR, only pure Urdu script should be RTL
    return (totalChars > 0 && (urduChars / totalChars) > 0.3) ? 'rtl' : 'ltr';
  };

  // Helper function to generate unique IDs safely for SSR
  const generateId = () => {
    if (typeof window !== 'undefined') {
      return Date.now();
    }
    // Fallback for server-side rendering
    return Math.floor(Math.random() * 1000000000000);
  };

  // Helper function to create message objects with proper timestamp handling
  const createMessageWithTimestamp = (id, text, sender) => {
    if (typeof window !== 'undefined') {
      return {
        id,
        text,
        sender,
        timestamp: new Date().toISOString()
      };
    }
    return {
      id,
      text,
      sender,
      timestamp: '' // Will be set client-side
    };
  };

  // Function to add a new task (only called from sidebar)
  const addTaskFromSidebar = async (taskText) => {
    if (!taskText.trim()) return;

    const taskId = generateId();
    const newTaskItem = {
      id: taskId,
      text: taskText.trim(),
      completed: false,
      createdAt: typeof window !== 'undefined' ? new Date().toISOString() : ''
    };

    // Add task to state
    setTasks(prevTasks => [...prevTasks, newTaskItem]);

    // Clear input
    setNewTask('');

    // Close sidebar after adding task
    setSidebarOpen(false);

    // DO NOT add confirmation message to chat when added from sidebar
  };

  
  // Function to update a task
  const updateTask = (taskId, newText, fromChat = false, userMessage = "") => {
    if (!newText.trim()) return;

    setTasks(prevTasks =>
      prevTasks.map(task =>
        task.id === taskId
          ? { ...task, text: newText.trim(), updatedAt: new Date().toISOString() }
          : task
      )
    );

    // Only add confirmation message to chat if update was initiated from chat
    if (fromChat) {
      const language = detectLanguage(userMessage || newText);
      const confirmationMessage = createMessageWithTimestamp(
        generateId(),
        language === 'roman_ur'
          ? `Task update ho gaya: "${newText.trim()}"`
          : `Task updated to: "${newText.trim()}"`,
        'assistant'
      );

      setMessages(prevMessages => [...prevMessages, confirmationMessage]);
    }
  };

  // Function to delete a task
  const deleteTask = (taskId, fromChat = false, userMessage = "") => {
    setTasks(prevTasks => prevTasks.filter(task => task.id !== taskId));

    // Only add confirmation message to chat if deletion was initiated from chat
    if (fromChat) {
      const language = detectLanguage(userMessage || "");
      const confirmationMessage = createMessageWithTimestamp(
        generateId(),
        language === 'roman_ur'
          ? 'Task delete ho gaya!'
          : 'Task deleted successfully!',
        'assistant'
      );

      setMessages(prevMessages => [...prevMessages, confirmationMessage]);
    }
  };

  
  // Function to detect language based on user input
  const detectLanguage = (message) => {
    // First check for pure Urdu script (Arabic/Persian characters)
    const urduRegex = /[\u0600-\u06FF]/;
    const urduChars = (message.match(urduRegex) || []).length;
    const totalChars = message.replace(/\s/g, '').length;

    // If more than 30% of characters are Urdu script, it's pure Urdu
    if (totalChars > 0 && (urduChars / totalChars) > 0.3) {
      return 'ur';
    }

    // Check for Roman Urdu patterns (common Roman Urdu words)
    const lowerMsg = message.toLowerCase();

    // Define Roman Urdu words that are distinctly different from English
    // Avoid common words that might overlap with English
    const romanUrduWords = [
      'mein', 'mai', 'main', 'tum', 'aap', 'wo', 'yeh', 'ye', 'vo', 'hai', 'hain', 'tha', 'thi',
      'kar', 'karo', 'karni', 'karni hai', 'kia', 'kiya', 'kya', 'kara', 'krna', 'kr',
      'raha', 'rahi', 'rahe', 'hova', 'hua', 'huye',
      'ho', 'hoo', 'hon', 'hogya', 'hoja', 'ho jaye',
      'ka', 'ke', 'ki', 'kae', 'ko',
      'par', 'pe', 'baar', 'bar', 'waqt', 'waqt pe',
      'se', 'sa', 'sy', 'sey', 'kehlana', 'bolna', 'khabar', 'batana',
      'kaam', 'kam', 'karna', 'krna',
      'kal', 'aaj', 'aj', 'subha', 'sham', 'raat',
      'aur', 'wrna', 'warna', 'lekin', 'magar',
      'hum', 'hm', 'ham', 'tm', 'app'
    ];

    // Check for Roman Urdu words with word boundaries to avoid partial matches
    const foundWords = romanUrduWords.filter(word =>
      new RegExp('\\b' + word + '\\b', 'i').test(lowerMsg)
    );

    // If at least 1 clearly identified Roman Urdu word is found, consider it Roman Urdu
    if (foundWords.length >= 1) {
      return 'roman_ur';
    }

    // Default to English
    return 'en';
  };

  // Function to parse chat intent
  const parseIntent = (message) => {
    const lowerMsg = message.toLowerCase().trim();

    // Greetings should always be treated as chat
    const greetings = ['hi', 'hello', 'hey', 'how are you', 'howdy', 'good morning', 'good afternoon', 'good evening'];
    if (greetings.includes(lowerMsg) || (lowerMsg === 'how' || lowerMsg.startsWith('how ') || lowerMsg.startsWith('what '))) {
      return {
        action: 'chat',
        data: {
          message: message
        }
      };
    }

    // Check if it's an ADD command - Support multiple patterns: "add task <text>", "add my task <text>", "add a task <text>"
    const addPatterns = [
      /^(?:add\s+my\s+task\s+)(.+)/i,    // "add my task buy fruits"
      /^(?:add\s+a\s+task\s+)(.+)/i,     // "add a task buy fruits"
      /^(?:add\s+task\s+)(.+)/i,         // "add task buy fruits"
    ];

    for (const pattern of addPatterns) {
      const addMatch = message.match(pattern);
      if (addMatch && addMatch[1]) {
        return {
          action: 'add',
          data: {
            text: addMatch[1].trim()
          }
        };
      }
    }

    // Check if it's a DELETE command - Support multiple patterns: "delete task <text>", "delete my task <text>", etc.
    const deletePatterns = [
      /^(?:delete\s+my\s+task\s+)(.+)/i,    // "delete my task buy fruits"
      /^(?:delete\s+a\s+task\s+)(.+)/i,     // "delete a task buy fruits"
      /^(?:delete\s+task\s+)(.+)/i,         // "delete task buy fruits"
    ];

    for (const pattern of deletePatterns) {
      const deleteMatch = message.match(pattern);
      if (deleteMatch && deleteMatch[1]) {
        return {
          action: 'delete',
          data: {
            text: deleteMatch[1].trim()
          }
        };
      }
    }

    // Check if it's an UPDATE command - Support multiple patterns: "update task <old> to <new>", "update my task <old> to <new>", etc.
    const updatePatterns = [
      /^(?:update\s+my\s+task\s+)(.+?)\s+to\s+(.+)$/i,    // "update my task old to new"
      /^(?:update\s+a\s+task\s+)(.+?)\s+to\s+(.+)$/i,     // "update a task old to new"
      /^(?:update\s+task\s+)(.+?)\s+to\s+(.+)$/i,         // "update task old to new"
    ];

    for (const pattern of updatePatterns) {
      const updateMatch = message.match(pattern);
      if (updateMatch && updateMatch[1] && updateMatch[2]) {
        return {
          action: 'update',
          data: {
            oldText: updateMatch[1].trim(),
            newText: updateMatch[2].trim()
          }
        };
      }
    }

    // For simple task phrases like "buy laptop", "go shopping", etc., let backend handle them
    // This allows proper synchronization with the sidebar through tool calls
    // Only exact command patterns (add task, delete task, update task) are handled locally

    // If no exact command pattern matched, treat as normal chat (backend will determine if it's a task)
    return {
      action: 'chat',
      data: {
        message: message
      }
    };
  };

  // Function to execute chat command based on intent
  const executeChatCommand = (intent, message) => {
    const language = detectLanguage(message);

    switch (intent.action) {
      case 'add':
        if (intent.data.text) {
          // Check if task already exists
          const taskExists = tasks.some(task =>
            task.text.toLowerCase().trim() === intent.data.text.toLowerCase().trim()
          );

          if (taskExists) {
            // Add error message to chat
            const errorMessage = createMessageWithTimestamp(
              generateId(),
              language === 'roman_ur'
                ? `Task "${intent.data.text}" pehle se maujood hai.`
                : `Task "${intent.data.text}" already exists.`,
              'assistant'
            );

            setMessages(prevMessages => [...prevMessages, errorMessage]);
            return false;
          }

          const newTask = {
            id: generateId(),
            text: intent.data.text,
            completed: false,
            createdAt: typeof window !== 'undefined' ? new Date().toISOString() : ''
          };

          setTasks(prevTasks => [...prevTasks, newTask]);

          // Add success message to chat in the same language as user input
          const confirmationMessage = createMessageWithTimestamp(
            generateId(),
            language === 'roman_ur'
              ? `Task jama ho gaya: "${intent.data.text}"`
              : `Task added: "${intent.data.text}"`,
            'assistant'
          );

          setMessages(prevMessages => [...prevMessages, confirmationMessage]);
          return true;
        }
        break;

      case 'delete':
        const taskToDelete = tasks.find(task =>
          task.text.toLowerCase().includes(intent.data.text.toLowerCase())
        );

        if (taskToDelete) {
          // Use the shared deleteTask function with fromChat=true to trigger confirmation
          // But we'll handle the message ourselves to control language
          setTasks(prevTasks => prevTasks.filter(task => task.id !== taskToDelete.id));

          // Add success message to chat in the same language as user input
          const confirmationMessage = createMessageWithTimestamp(
            generateId(),
            language === 'roman_ur'
              ? `Task delete ho gaya: "${taskToDelete.text}"`
              : `Task deleted: "${taskToDelete.text}"`,
            'assistant'
          );

          setMessages(prevMessages => [...prevMessages, confirmationMessage]);
          return true;
        } else {
          // Add error message to chat
          const errorMessage = createMessageWithTimestamp(
            generateId(),
            language === 'roman_ur'
              ? `Task "${intent.data.text}" nahi mila.`
              : `Task "${intent.data.text}" not found.`,
            'assistant'
          );

          setMessages(prevMessages => [...prevMessages, errorMessage]);
          return false;
        }

      case 'update':
        const taskToUpdate = tasks.find(task =>
          task.text.toLowerCase().includes(intent.data.oldText.toLowerCase())
        );

        if (taskToUpdate) {
          // Check if updated task already exists
          const updatedTaskExists = tasks.some(task =>
            task.id !== taskToUpdate.id &&
            task.text.toLowerCase().trim() === intent.data.newText.toLowerCase().trim()
          );

          if (updatedTaskExists) {
            // Add error message to chat
            const errorMessage = {
              id: generateId(),
              text: language === 'roman_ur'
                ? `Task "${intent.data.newText}" pehle se maujood hai.`
                : `Task "${intent.data.newText}" already exists.`,
              sender: 'assistant',
              timestamp: new Date().toISOString()
            };

            setMessages(prevMessages => [...prevMessages, errorMessage]);
            return false;
          }

          setTasks(prevTasks =>
            prevTasks.map(task =>
              task.id === taskToUpdate.id
                ? { ...task, text: intent.data.newText, updatedAt: new Date().toISOString() }
                : task
            )
          );

          // Add success message to chat in the same language as user input
          const confirmationMessage = createMessageWithTimestamp(
            generateId(),
            language === 'roman_ur'
              ? `Task update ho gaya: "${taskToUpdate.text}" → "${intent.data.newText}"`
              : `Task updated: "${taskToUpdate.text}" → "${intent.data.newText}"`,
            'assistant'
          );

          setMessages(prevMessages => [...prevMessages, confirmationMessage]);
          return true;
        } else {
          // Add error message to chat
          const errorMessage = createMessageWithTimestamp(
            generateId(),
            language === 'roman_ur'
              ? `Task "${intent.data.oldText}" nahi mila.`
              : `Task "${intent.data.oldText}" not found.`,
            'assistant'
          );

          setMessages(prevMessages => [...prevMessages, errorMessage]);
          return false;
        }

      case 'chat':
        // This shouldn't happen as chat intents are handled separately
        break;

      default:
        return false;
    }

    return false;
  };

  // Function to send message - properly separates task and chat paths
  const sendMessageToBackend = async (message) => {
    setIsLoading(true);

    try {
      // Parse the message FIRST to see if it's a task command
      const intent = parseIntent(message);

      if (intent.action !== 'chat') {
        // TASK PATH: Handle task commands (add, delete, update) locally WITHOUT calling LLM
        // But also send the request to the backend to persist in the database
        const success = executeChatCommand(intent, message);

        // Send the task command to the backend for persistence in the database
        try {
          // Send the original message to the backend to trigger proper processing
          const response = await axios.post(
            `${process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'}/api/${currentUser.id}/chat`,
            {
              message: message, // Send the original command
              conversation_id: currentConversationId
            },
            {
              headers: {
                'Content-Type': 'application/json'
              }
            }
          );

          const { conversation_id, tool_calls } = response.data;

          // Update conversation ID if it's the first message
          if (!currentConversationId) {
            setCurrentConversationId(conversation_id);
          }

          // Process tool calls to synchronize tasks between chat and sidebar
          if (tool_calls && tool_calls.length > 0) {
            tool_calls.forEach(tool_call => {
              const { name, result } = tool_call;

              if (result && result.success) {
                if (name === 'add_task' && result.task) {
                  // Sync with the database version to ensure consistency
                  // Since we already added the task locally via executeChatCommand,
                  // we just need to update the local task with the database ID if needed
                  const dbTask = {
                    id: result.task.id,
                    text: result.task.title || result.task.text,
                    completed: result.task.completed || false,
                    createdAt: result.task.created_at || new Date().toISOString(),
                    updatedAt: result.task.updated_at
                  };

                  setTasks(prevTasks => {
                    // Find the task that was just added locally (same text content)
                    const localTaskIndex = prevTasks.findIndex(task =>
                      task.text === dbTask.text &&
                      // Match by text content since we want to update the locally added task
                      // that has a temporary ID with the database-stored version
                      !isNaN(task.id) // temporary IDs are numeric timestamps
                    );

                    if (localTaskIndex !== -1) {
                      // Replace the locally added task with the database version (which has the real ID)
                      const updatedTasks = [...prevTasks];
                      updatedTasks[localTaskIndex] = dbTask;
                      return updatedTasks;
                    } else {
                      // If not found in local tasks, add it (edge case)
                      return [...prevTasks, dbTask];
                    }
                  });
                } else if (name === 'delete_task') {
                  // Remove task from our local state based on backend response
                  const taskIdToDelete = tool_call.arguments?.task_id;
                  if (taskIdToDelete) {
                    setTasks(prevTasks => prevTasks.filter(task => task.id !== taskIdToDelete));
                  }
                } else if (name === 'update_task' && result.task) {
                  // Update task in our local state based on backend response
                  const updatedTask = {
                    id: result.task.id,
                    text: result.task.title || result.task.text,
                    completed: result.task.completed,
                    createdAt: result.task.created_at,
                    updatedAt: result.task.updated_at
                  };

                  setTasks(prevTasks =>
                    prevTasks.map(task =>
                      task.id === updatedTask.id ? updatedTask : task
                    )
                  );
                }
              }
            });
          }

          // DO NOT add bot response to messages for task commands to prevent duplicate messages
          // The confirmation message is already added in executeChatCommand above
        } catch (backendError) {
          console.error('Error sending task to backend for persistence:', backendError);

          // Still show a success message to the user even if backend sync fails
          const language = detectLanguage(message);
          const errorMessage = {
            id: generateId(),
            text: language === 'roman_ur'
            ? `Task locally saved but sync to database failed: ${message}`
            : `Task locally saved but sync to database failed: ${message}`,
            sender: 'assistant',
            timestamp: new Date().toISOString()
          };

          setMessages(prevMessages => [...prevMessages, errorMessage]);
        }

        // For task commands, we're done after local execution
        setIsLoading(false);
        return intent.action;
      }

      // CHAT PATH: Only if it's a normal chat message, send to backend
      const response = await axios.post(
        `${process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'}/api/${currentUser.id}/chat`,
        {
          message: message,
          conversation_id: currentConversationId
        },
        {
          headers: {
            'Content-Type': 'application/json'
          }
        }
      );

      const { conversation_id, response: botResponse, tool_calls } = response.data;

      // Update conversation ID if it's the first message
      if (!currentConversationId) {
        setCurrentConversationId(conversation_id);
      }

      // Process tool calls to synchronize tasks between chat and sidebar
      if (tool_calls && tool_calls.length > 0) {
        tool_calls.forEach(tool_call => {
          const { name, result } = tool_call;

          if (result && result.success) {
            if (name === 'add_task' && result.task) {
              // Add task to our local state only if it doesn't already exist
              const newTask = {
                id: result.task.id,
                text: result.task.title || result.task.text,
                completed: result.task.completed || false,
                createdAt: result.task.created_at || new Date().toISOString(),
                updatedAt: result.task.updated_at
              };

              setTasks(prevTasks => {
                // Check if task already exists to prevent duplicates
                const taskExists = prevTasks.some(task =>
                  task.text.toLowerCase().trim() === newTask.text.toLowerCase().trim()
                );

                if (!taskExists) {
                  return [...prevTasks, newTask];
                }
                return prevTasks; // Return unchanged if task already exists
              });
            } else if (name === 'delete_task') {
              // Remove task from our local state
              const taskIdToDelete = tool_call.arguments?.task_id;
              if (taskIdToDelete) {
                setTasks(prevTasks => prevTasks.filter(task => task.id !== taskIdToDelete));
              }
            } else if (name === 'update_task' && result.task) {
              // Update task in our local state
              const updatedTask = {
                id: result.task.id,
                text: result.task.title || result.task.text,
                completed: result.task.completed,
                createdAt: result.task.created_at,
                updatedAt: result.task.updated_at
              };

              setTasks(prevTasks =>
                prevTasks.map(task =>
                  task.id === updatedTask.id ? updatedTask : task
                )
              );
            }
          }
        });
      }

      // Add bot response to messages
      const botMessage = createMessageWithTimestamp(
        generateId(),
        botResponse,
        'assistant'
      );

      setMessages(prevMessages => [
        ...prevMessages,
        botMessage
      ]);

      return botResponse;
    } catch (error) {
      console.error('Error sending message:', error);

      // TASK PATH ERROR: If it was a task command, we don't want to show API errors
      const intent = parseIntent(message);
      if (intent.action !== 'chat') {
        // This was supposed to be a task command but something went wrong
        // We already handled the task locally, so just finish loading
        setIsLoading(false);
        return intent.action;
      }

      // CHAT PATH ERROR: For chat messages, provide a more helpful response
      // Check if it's a network error (backend not running)
      let errorMessage = "Sorry, I couldn't process that right now.";

      if (error.code === 'ERR_NETWORK' || error.message.includes('Network Error')) {
        // Backend server is not running
        errorMessage = "Chat service unavailable. Please start the backend server. For now, try using task commands like 'add task buy groceries'.";

        // Provide a simulated response based on the message
        if (message.toLowerCase().includes('hello') || message.toLowerCase().includes('hi')) {
          errorMessage = "Hi there! I'm your Todo AI assistant. The backend server is currently offline. You can still manage tasks using commands like 'add task [task name]', 'delete task [task name]', or 'update task [old task] to [new task]'.";
        } else if (message.toLowerCase().includes('help')) {
          errorMessage = "I can help you manage tasks! Even though the backend is offline, you can use these commands:\n- 'add task [task name]' to add a task\n- 'delete task [task name]' to delete a task\n- 'update task [old task] to [new task]' to update a task";
        }
      }

      // Add fallback response to messages
      const errorResponseMessage = createMessageWithTimestamp(
        generateId(),
        errorMessage,
        'assistant'
      );

      setMessages(prevMessages => [
        ...prevMessages,
        errorResponseMessage
      ]);

      return errorMessage;
    } finally {
      setIsLoading(false);
    }
  };

  // Handler for sending messages
  const handleSend = async (e) => {
    e.preventDefault();

    // Block empty messages and ensure only actual user input is sent
    if (!inputMessage.trim()) return;

    const userMessage = inputMessage.trim();

    // Add user message to chat
    const userMessageObj = createMessageWithTimestamp(
      generateId(),
      userMessage,
      'user'
    );

    setMessages(prevMessages => [
      ...prevMessages,
      userMessageObj
    ]);

    // Clear input immediately after sending
    setInputMessage('');

    // Process the message (could be a command or regular chat)
    await sendMessageToBackend(userMessage);
  };

  // Handler for adding task
  const handleAddTask = (e) => {
    e.preventDefault();
    addTaskFromSidebar(newTask);
  };

  // Determine if any message contains Urdu text for RTL
  const hasUrduText = messages.some(msg => isUrduText(msg.text));

  return (
    <div className="main-wrapper">
      {/* Sidebar */}
      <div className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
        <div className="sidebar-header">
          <h2>📋 My Tasks</h2>
        </div>

        <div className="task-list">
          {tasks.map((task) => (
            <div key={task.id} className="task-card">
              <div className="task-card-content">
                <input
                  type="checkbox"
                  checked={task.completed || false}
                  onChange={(e) => {
                    // Toggle completion status
                    setTasks(prevTasks =>
                      prevTasks.map(t =>
                        t.id === task.id
                          ? { ...t, completed: e.target.checked }
                          : t
                      )
                    );
                  }}
                  className="task-checkbox"
                />
                <div className="task-text-container">
                  <div className="task-text">{task.text}</div>
                  <div className="task-date">
                    {typeof window !== 'undefined' && task.createdAt ?
                      new Date(task.createdAt).toLocaleDateString() :
                      ''}
                  </div>
                </div>
              </div>
              <div className="task-card-actions">
                <button
                  onClick={() => {
                    if (typeof window !== 'undefined') {
                      const newText = prompt('Edit task:', task.text);
                      if (newText !== null && newText.trim() !== '') {
                        updateTask(task.id, newText.trim(), false); // fromChat = false for sidebar action
                      }
                    }
                  }}
                  className="edit-task-btn"
                  title="Edit task"
                >
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/>
                    <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/>
                  </svg>
                </button>
                <button
                  onClick={() => deleteTask(task.id, false)} // fromChat = false for sidebar action
                  className="delete-task-btn"
                  title="Delete task"
                >
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M3 6h18"/>
                    <path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/>
                    <path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/>
                  </svg>
                </button>
              </div>
            </div>
          ))}

          {tasks.length === 0 && (
            <div className="empty-state">
              <div>No tasks yet.</div>
              <div className="empty-state-subtext">Add tasks via the chat</div>
            </div>
          )}
        </div>
      </div>

      {/* Main Chat Area */}
      <div style={{
        flex: 1,
        display: 'flex',
        flexDirection: 'column',
        height: '100vh',
        backgroundImage: 'linear-gradient(135deg, rgba(37, 99, 235, 0.05) 0%, rgba(124, 58, 237, 0.05) 50%, rgba(236, 72, 153, 0.05) 100%), radial-gradient(circle at 10% 20%, rgba(37, 99, 235, 0.1) 0%, transparent 20%), radial-gradient(circle at 90% 80%, rgba(124, 58, 237, 0.1) 0%, transparent 20%)',
        fontFamily: '"Inter", "Poppins", "Segoe UI", Tahoma, Geneva, Verdana, sans-serif',
        overflow: 'hidden'
      }}>
        {/* Premium Header */}
        <div style={{
          background: 'linear-gradient(135deg, #2563eb 0%, #7c3aed 50%, #ec4899 100%)',
          color: 'white',
          padding: '24px 24px',
          textAlign: 'center',
          position: 'relative',
          boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
          backdropFilter: 'blur(10px)',
          backgroundClip: 'padding-box'
        }}>
          <div style={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            background: 'linear-gradient(135deg, rgba(37, 99, 235, 0.2) 0%, rgba(124, 58, 237, 0.2) 50%, rgba(236, 72, 153, 0.2) 100%)',
            borderRadius: 'inherit'
          }} />
          <div style={{ position: 'relative', zIndex: 1 }}>
            <h1 style={{
              fontSize: '28px',
              fontWeight: '700',
              marginBottom: '4px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              gap: '12px',
              fontFamily: '"Inter", "Poppins", sans-serif'
            }}>
              <span style={{
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                width: '44px',
                height: '44px',
                backgroundColor: 'rgba(255, 255, 255, 0.2)',
                borderRadius: '16px',
                fontSize: '22px',
                backdropFilter: 'blur(10px)'
              }}>
                📝
              </span>
              TaskMaster Pro
            </h1>
            <p style={{
              fontSize: '14px',
              opacity: 0.9,
              fontWeight: '300',
              letterSpacing: '0.5px',
              fontFamily: '"Inter", "Poppins", sans-serif'
            }}>
              Intelligent Task Management in English &amp; Urdu
            </p>
          </div>
        </div>

        {/* Chat Messages Container */}
        <div className="chat-container">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`message-bubble ${msg.sender === 'user' ? 'user-message' : 'assistant-message'}`}
              style={{
                direction: getTextDirection(msg.text),
                textAlign: getTextDirection(msg.text) === 'rtl' ? 'right' : 'left',
              }}
            >
              <div className="sender-info">
                <span style={{ fontSize: '20px' }}>
                  {msg.sender === 'user' ? '👤 You' : '🤖 Assistant'}
                </span>
              </div>
              <div className="message-text">
                {msg.text}
              </div>
              <div className="timestamp">
                {typeof window !== 'undefined' && msg.timestamp ?
                  new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) :
                  ''}
              </div>
            </div>
          ))}

          {isLoading && (
            <div
              className="message-bubble assistant-message"
              style={{
                direction: 'ltr', // Loading indicator should always be LTR
                textAlign: 'left',
              }}
            >
              <div className="sender-info">
                <span style={{ fontSize: '20px' }}>🤖 Assistant</span>
              </div>
              <div className="loading-indicator">
                <div className="loading-dot"></div>
                <div className="loading-dot"></div>
                <div className="loading-dot"></div>
              </div>
            </div>
          )}
          <div ref={scrollRef} style={{ height: '1px', visibility: 'hidden' }} />
        </div>

        {/* Input Form */}
        <form
          onSubmit={handleSend}
          className="input-form"
        >
          <div className="input-wrapper">
            <textarea
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              placeholder="Type your task here…"
              disabled={isLoading}
              className="input-field"
              rows="1"
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSend(e);
                }
              }}
            />
            {inputMessage.trim() && (
              <button
                type="button"
                onClick={() => setInputMessage('')}
                style={{
                  position: 'absolute',
                  right: '16px',
                  top: '50%',
                  transform: 'translateY(-50%)',
                  background: 'transparent',
                  border: 'none',
                  color: '#9ca3af',
                  cursor: 'pointer',
                  fontSize: '20px',
                  padding: '4px'
                }}
              >
                ✕
              </button>
            )}
          </div>
          <button
            type="submit"
            disabled={isLoading}
            className="send-button"
          >
            {isLoading ? 'Sending...' : '🚀 Send'}
          </button>
        </form>
      </div>

      {/* Toggle Sidebar Button */}
      <button
        onClick={() => setSidebarOpen(!sidebarOpen)}
        style={{
          position: 'fixed',
          left: sidebarOpen ? '320px' : '0px',
          top: '50%',
          transform: 'translateY(-50%)',
          background: 'linear-gradient(135deg, #2563eb 0%, #7c3aed 100%)',
          color: 'white',
          border: 'none',
          padding: '12px 8px',
          borderRadius: '0 8px 8px 0',
          cursor: 'pointer',
          zIndex: 20,
          transition: 'left 0.3s ease'
        }}
      >
        {sidebarOpen ? '◀' : '▶'}
      </button>
    </div>
  );
};

export default HomePage;