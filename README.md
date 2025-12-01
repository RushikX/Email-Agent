# Email Productivity Agent

A full-stack AI-powered email productivity assistant that helps you manage, categorize, and respond to emails efficiently using Google Gemini AI and Supabase.

## Project Introduction

The Email Productivity Agent is an intelligent email management system that:

- **Prompt-driven categorization** - Emails are categorized using customizable AI prompts (important, urgent, newsletter, spam, to-do, other)
- **On-demand analysis** - Load emails first, then analyze them when ready using the "Analyze All Emails" button
- **Extracts action items** from emails to help you stay on top of tasks
- **Generates draft replies** with customizable tones
- **Provides an AI chat interface** for querying specific emails or asking inbox-wide questions
- **Email Analytics Dashboard** with visual insights and statistics
- **Smart Filters** for advanced email filtering
- **Bulk Actions** for managing multiple emails at once
- **Manages drafts** with an intuitive interface

The system uses a flexible prompt-driven architecture where you control how emails are categorized and processed by customizing AI prompts, making your inbox highly adaptable to different use cases.

## Tech Stack

### Backend

- **FastAPI** - Modern Python web framework
- **Python 3.8+** - Programming language
- **Supabase** - PostgreSQL database and backend services
- **Google Gemini API** - Large Language Model for AI features
- **Uvicorn** - ASGI server

### Frontend

- **React 18** - UI library
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework
- **Zustand** - State management
- **Axios** - HTTP client
- **React Router** - Client-side routing

### Database

- **Supabase (PostgreSQL)** - Cloud database with real-time capabilities

## Features

### Core Features

- **Email Management**: View, search, and manage emails in an intuitive inbox interface
- **Prompt-Driven Categorization**: Emails are categorized using customizable AI prompts that you control
- **On-Demand Analysis**: Load emails first, then analyze them when ready using "Analyze All Emails" button
- **Action Items Extraction**: Automatically identifies tasks and action items from emails
- **Draft Generation**: AI-powered draft generation with customizable tones
- **AI Agent Chat**: Interactive chat interface to query specific emails or ask inbox-wide questions

## How to Run Backend

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Step-by-Step Setup

1. **Navigate to backend directory:**

   ```bash
   cd backend
   ```

2. **Create a virtual environment (recommended):**

   ```bash
   # On Windows
   python -m venv venv
   venv\Scripts\activate

   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Create environment file:**

   Create a `.env` file in the `backend` directory:

   ```bash
   # On Windows
   type nul > .env

   # On macOS/Linux
   touch .env
   ```

5. **Configure environment variables:**

   **Example `.env` file:**

   ```env
   PORT=8000
   GEMINI_API_KEY=AIzaSyD1234567890abcdefghijklmnopqrstuvwxyz
   SUPABASE_URL=https://abcdefghijklmnop.supabase.co
   SUPABASE_KEY=
   ```

6. **Run the backend server:**

   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

   The backend will be available at:

   - API: `http://localhost:8000`
   - API Docs: `http://localhost:8000/docs`
   - Health Check: `http://localhost:8000/api/health`

## How to Run Frontend

### Prerequisites

- Node.js 16+ and npm

### Step-by-Step Setup

1. **Navigate to frontend directory:**

   ```bash
   cd frontend
   ```

2. **Install dependencies:**

   ```bash
   npm install
   ```

3. **Create environment file:**

   Create a `.env` file in the `frontend` directory:

   ```bash
   # On Windows
   echo VITE_API_URL=http://localhost:8000/api > .env

   # On macOS/Linux
   echo "VITE_API_URL=http://localhost:8000/api" > .env
   ```

   **Note:** If your backend runs on a different port, update the URL accordingly.

4. **Run the development server:**

   ```bash
   npm run dev
   ```

   The frontend will be available at `http://localhost:5173`

5. **Build for production:**

   ```bash
   npm run build
   ```

## How to Load Mock Inbox

### Step-by-Step Process

#### Step 1: Load Emails (No Categories)

**Option 1: Using the Frontend**

1. Start both backend and frontend servers (see "How to Run Backend" and "How to Run Frontend" sections)
2. Navigate to `http://localhost:5173`
3. Click **"Load Mock Inbox"** button on the Inbox page
4. Wait for emails to load (this extracts basic information only)

**Option 2: Using API Directly**

```bash
curl -X POST http://localhost:8000/api/emails/load_mock?clear_existing=true
```

**What Happens During Initial Load:**

1. **Loads emails** from `/inbox/mock_inbox.json`
2. **For each email:**
   - Extracts basic fields: sender, subject, timestamp, body
   - Sets `category` to `None` (no categorization yet)
   - Sets `action_items` to empty array
   - Stores in Supabase `emails` table

**Expected Output After Loading:**

- Emails appear in inbox **without category tags**
- Basic information (sender, subject, body, timestamp) is visible
- No AI processing happens at this stage

#### Step 2: Analyze Emails (Apply Categories)

**Using the Frontend:**

1. After emails are loaded, click **"Analyze All Emails"** button on the Inbox page
2. The system will process each email using your **Categorization Prompt**
3. Categories will appear on each email card as they're processed
4. Processing respects API rate limits (4-second delay between emails)

**Using API Directly:**

```bash
curl -X POST http://localhost:8000/api/emails/analyze-all
```

**What Happens During Analysis:**

1. **For each email:**
   - Fetches the current **Categorization Prompt** from database
   - Uses Gemini AI to categorize the email based on the prompt
   - Updates the email's `category` field in the database
   - Processes emails one by one with rate limiting (4 seconds between emails)

**Expected Output After Analysis:**

- Emails now have **category tags** (important, newsletter, spam, to-do, etc.)
- Categories match your **Categorization Prompt** logic
- Categories update in real-time as processing completes

### Important Notes

- **Initial Load**: Emails load without categories for better control
- **Categorization**: Happens on-demand via "Analyze All Emails" button
- **Prompt-Driven**: Categories are determined by your **Categorization Prompt**, not hardcoded
- **Rate Limiting**: 4-second delay between emails to comply with Gemini API limits (15 RPM)
- **Real-Time Updates**: Categories appear as they're processed, not all at once

## How to Configure Prompts

### Prompt System Overview

The system uses three types of prompts stored in the `prompts` table that control AI behavior:

1. **Categorization Prompt** - Determines how emails are categorized (used by "Analyze All Emails")
2. **Action Item Prompt** - Extracts tasks and action items from emails
3. **Auto-Reply Draft Prompt** - Controls the tone and style of generated email replies

### Accessing the Prompt Brain

**Via Frontend:**

1. Navigate to **"Prompt Brain"** page from the sidebar
2. View and edit all three prompts in separate text areas
3. Click **"Save Prompt"** for each prompt you modify
4. Changes are saved to the database immediately

**Via API:**

```bash
# Get all prompts
GET /api/prompts

# Update a specific prompt
PUT /api/prompts/{prompt_id}
Content-Type: application/json

{
  "categorization": "Your categorization prompt here...",
  "action_item": "Your action item prompt here...",
  "auto_reply": "Your auto-reply prompt here..."
}
```

### Default Prompts

Default prompts are automatically created when:

- Database is initialized
- First GET request to `/api/prompts` is made

Default prompts are defined in `backend/app/utils/prompt_templates.py`

### Customizing Prompts

#### Step-by-Step Guide

1. **Navigate to Prompt Brain:**

   - Click "Prompt Brain" in the sidebar
   - You'll see three prompt editors

2. **Edit Categorization Prompt:**

   - This prompt controls how emails are categorized
   - Use variables: `{from_name}`, `{from_email}`, `{subject}`, `{body}`
   - Define your categories and their criteria
   - Click "Save Prompt" when done

3. **Edit Action Item Prompt:**

   - Controls how action items are extracted
   - Use the same variables as above
   - Specify the format you want (JSON, list, etc.)

4. **Edit Auto-Reply Draft Prompt:**

   - Controls draft generation tone and style
   - Use the same variables
   - Define response requirements

5. **Apply Changes:**
   - After saving prompts, go back to Inbox
   - Click "Analyze All Emails" to apply new categorization logic
   - Emails will be re-categorized using your updated prompt

### Example Categorization Prompt

```
Categorize this email into one of these categories:
- important: Work-related emails requiring attention
- urgent: Time-sensitive emails requiring immediate action (deadlines, meetings today, critical issues)
- newsletter: Subscription emails, updates, and informational content
- spam: Unwanted promotional or suspicious emails
- to-do: Emails with actionable tasks or requests
- other: Everything else

Email from {from_name} ({from_email})
Subject: {subject}
Body: {body}

Respond with only the category name (lowercase, no punctuation).
```

### Example Action Item Prompt

```
Extract action items from this email. List each actionable task on a new line with a dash.

Email from {from_name} ({from_email})
Subject: {subject}
Body: {body}

If no action items are found, respond with "No action items found".
```

### Example Auto-Reply Draft Prompt

```
Draft a professional email reply based on the following email thread.

From: {from_name} ({from_email})
Subject: {subject}
Body: {body}

Write a concise, professional reply that:
- Acknowledges the sender
- Addresses the main points
- Maintains a professional tone
- Includes a clear call to action if needed

Reply:
```

### How Prompts Affect Behavior

- **Categorization Prompt**: Used when you click "Analyze All Emails" - determines email categories
- **Action Item Prompt**: Used during email analysis to extract tasks
- **Auto-Reply Prompt**: Used when generating drafts via Agent Chat or Drafts page

**Key Point**: By updating the Categorization Prompt and then clicking "Analyze All Emails", you can change how emails are classified without modifying any code!

## Usage Examples

### Complete Workflow Example

#### 1. Initial Setup and Loading

```bash
# Step 1: Load emails (without categories)
POST /api/emails/load_mock?clear_existing=true

# Step 2: Get all emails (they won't have categories yet)
GET /api/emails
```

**Frontend Workflow:**

1. Navigate to Inbox page (`http://localhost:5173`)
2. Click **"Load Mock Inbox"** button
3. Wait for emails to appear (no category tags visible)
4. Click **"Analyze All Emails"** to categorize them

#### 2. Configuring Prompts

**Via Frontend:**

1. Navigate to **"Prompt Brain"** page
2. Edit the **Categorization Prompt** to define your categories:

   ```
   Categorize this email into one of these categories:
   - important: Work-related emails requiring attention
   - urgent: Time-sensitive emails requiring immediate action
   - newsletter: Subscription emails and updates
   - spam: Unwanted promotional or suspicious emails
   - to-do: Emails with actionable tasks
   - other: Everything else

   Email from {from_name} ({from_email})
   Subject: {subject}
   Body: {body}

   Respond with only the category name (lowercase, no punctuation).
   ```

3. Click **"Save Prompt"**
4. Return to Inbox and click **"Analyze All Emails"** to apply changes

**Via API:**

```bash
# Get current prompts
GET /api/prompts

# Update categorization prompt
PUT /api/prompts/{prompt_id}
{
  "categorization": "Your updated prompt here...",
  "action_item": "...",
  "auto_reply": "..."
}
```

#### 3. Email Management

**Viewing and Filtering:**

```bash
# Get all emails
GET /api/emails

# Get specific email
GET /api/emails/{email_id}

# Get email analytics
GET /api/emails/analytics
```

**Frontend:**

- Use **Smart Filters** to filter by:
  - Category (important, urgent, newsletter, spam, to-do, other)
  - Action items (with/without)
  - Draft status
  - Date range (today, last 7 days, last 30 days)
- Use search bar to find emails by subject or sender
- Select multiple emails for bulk actions

#### 4. Bulk Actions

```bash
# Perform bulk action on multiple emails
POST /api/emails/bulk-action
{
  "email_ids": ["email-001", "email-002", "email-003"],
  "action": "delete"  # Options: delete, mark_read, mark_unread
}
```

**Frontend:**

1. Select emails using checkboxes
2. Click **"Bulk Actions"** dropdown
3. Choose action (Delete, Mark as Read, Mark as Unread)
4. Confirm action

#### 5. Using the AI Agent Chat

**Email-Specific Queries:**

```bash
# Ask a question about a specific email
POST /api/agent/query
{
  "email_id": "email-001",
  "query": "Summarize this email"
}
```

**Frontend:**

1. Navigate to **"Agent Chat"** page
2. Select an email from the list (or navigate to `/agent/{email_id}`)
3. Use preset queries or type custom questions:
   - "Summarize this email"
   - "What tasks do I need to do?"
   - "Draft a reply"
   - "Is this urgent?"
4. View AI responses in the chat interface

**Inbox-Wide Queries (No Email Selection Required):**

```bash
# Ask about all emails (no email_id needed)
POST /api/agent/query
{
  "query": "Show me all urgent emails"
}
```

**Frontend:**

1. Navigate to **"Agent Chat"** page (without selecting an email)
2. Type inbox-wide queries:
   - "Show me all urgent emails"
   - "List all spam emails"
   - "Find all important emails"
   - "Show all newsletter emails"
   - "Display all to-do emails"
3. Agent will search across all emails and return results

#### 6. Draft Generation

**Via Agent Chat:**

1. Select an email in Agent Chat
2. Type: "Draft a reply based on my tone - professional but friendly"
3. Agent generates draft using your Auto-Reply Prompt

**Via Drafts Page:**

```bash
# Generate a draft
POST /api/drafts/generate
{
  "email_id": "email-001",
  "tone": "professional",
  "length": "medium"
}

# Save the draft
POST /api/drafts
{
  "email_id": "email-001",
  "subject": "Re: Project Update",
  "body": "Thank you for the update...",
  "to": ["recipient@example.com"],
  "status": "draft"
}
```

**Frontend:**

1. Go to **"Drafts"** page
2. Select an email
3. Choose tone (professional, casual, friendly)
4. Click **"Generate Draft"**
5. Edit subject and body as needed
6. Click **"Save Draft"**

**Note:** Draft generation is disabled for spam/scam emails for safety.
