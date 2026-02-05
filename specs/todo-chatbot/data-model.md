# Data Model for Todo AI Chatbot – Phase III

## Entity: Task
**Fields**:
- user_id: Integer (Foreign Key to User)
- id: Integer (Primary Key, Auto-increment)
- title: String (255 characters max, required)
- description: Text (Optional)
- completed: Boolean (Default: False)
- created_at: DateTime (Default: Current timestamp)
- updated_at: DateTime (Default: Current timestamp)

**Relationships**:
- Belongs to: User (via user_id)
- Belongs to: User's conversation context

**Validation Rules**:
- Title must not be empty
- user_id must reference existing user
- Cannot complete a task that doesn't exist

**State Transitions**:
- Active → Completed (when complete_task tool is called)
- Completed → Active (when update_task tool is called with completed=False)

## Entity: Conversation
**Fields**:
- user_id: Integer (Foreign Key to User)
- id: Integer (Primary Key, Auto-increment)
- created_at: DateTime (Default: Current timestamp)
- updated_at: DateTime (Default: Current timestamp)

**Relationships**:
- Belongs to: User (via user_id)
- Has many: Messages (via conversation_id foreign key)

**Validation Rules**:
- user_id must reference existing user

## Entity: Message
**Fields**:
- user_id: Integer (Foreign Key to User)
- id: Integer (Primary Key, Auto-increment)
- conversation_id: Integer (Foreign Key to Conversation)
- role: String (Enum: 'user' or 'assistant', required)
- content: Text (required)
- created_at: DateTime (Default: Current timestamp)

**Relationships**:
- Belongs to: User (via user_id)
- Belongs to: Conversation (via conversation_id)
- Belongs to: User's conversation context

**Validation Rules**:
- role must be either 'user' or 'assistant'
- content must not be empty
- conversation_id must reference existing conversation
- user_id must reference existing user

## Entity: User (Implicit)
**Fields**:
- id: Integer (Primary Key, Auto-increment)
- created_at: DateTime
- updated_at: DateTime

**Relationships**:
- Has many: Tasks (via user_id foreign key)
- Has many: Conversations (via user_id foreign key)
- Has many: Messages (via user_id foreign key)

## Indexes
- Task: INDEX(user_id) for efficient user task retrieval
- Task: INDEX(user_id, completed) for efficient filtered queries
- Conversation: INDEX(user_id) for efficient user conversation retrieval
- Message: INDEX(conversation_id) for efficient conversation message retrieval
- Message: INDEX(user_id, conversation_id) for efficient user message retrieval

## Constraints
- Foreign Key constraint on Task.user_id referencing User.id
- Foreign Key constraint on Message.conversation_id referencing Conversation.id
- Foreign Key constraint on Message.user_id referencing User.id
- Foreign Key constraint on Conversation.user_id referencing User.id
- Check constraint on Message.role to ensure only 'user' or 'assistant' values