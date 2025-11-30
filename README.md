# Email Productivity Agent

A full-stack AI-powered email productivity assistant that helps you manage, categorize, and respond to emails efficiently using Google Gemini AI and Supabase.

## Project Introduction

The Email Productivity Agent is an intelligent email management system that:

- **Automatically categorizes** emails using hardcoded categories from mock data (work, personal, spam, newsletter, promotion)
- **Extracts action items** from emails to help you stay on top of tasks
- **Generates draft replies** with customizable tones
- **Provides an AI chat interface** for querying emails and getting insights
- **Email Analytics Dashboard** with visual insights and statistics
- **Smart Filters** for advanced email filtering
- **Bulk Actions** for managing multiple emails at once
- **AI-Powered Priority Scoring** to identify important emails
- **Manages drafts** with an intuitive interface

The system processes emails through an ingestion pipeline that uses AI to analyze and categorize content, making your inbox more manageable and actionable.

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

## Project Structure

```
email-productivity-agent/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── db.py                 # Supabase client setup
│   │   ├── llm.py                # Gemini LLM client wrapper
│   │   ├── models.py             # Database models
│   │   ├── schemas.py            # Pydantic schemas
│   │   ├── middleware.py         # Error handling middleware
│   │   ├── routers/              # API route handlers
│   │   │   ├── emails.py        # Email endpoints
│   │   │   ├── prompts.py       # Prompt management
│   │   │   ├── drafts.py        # Draft management
│   │   │   ├── agent.py         # AI agent queries
│   │   │   └── health.py        # Health check
│   │   ├── services/             # Business logic
│   │   │   ├── ingestion_service.py
│   │   │   ├── agent_service.py
│   │   │   └── draft_service.py
│   │   └── utils/                # Utilities
│   │       └── prompt_templates.py
│   ├── requirements.txt          # Python dependencies
│   ├── supabase_schema.sql       # Database schema
│   └── .env                      # Environment variables (create this)
├── frontend/
│   ├── src/
│   │   ├── pages/                # Page components
│   │   │   ├── InboxPage.jsx
│   │   │   ├── EmailDetailsPage.jsx
│   │   │   ├── AnalyticsPage.jsx
│   │   │   ├── PromptConfigPage.jsx
│   │   │   ├── AgentChatPage.jsx
│   │   │   └── DraftsPage.jsx
│   │   ├── components/           # Reusable components
│   │   │   ├── EmailList.jsx
│   │   │   ├── EmailCard.jsx
│   │   │   ├── SmartFilters.jsx
│   │   │   ├── BulkActions.jsx
│   │   │   ├── ChatUI.jsx
│   │   │   ├── DraftEditor.jsx
│   │   │   ├── PromptEditor.jsx
│   │   │   ├── Sidebar.jsx
│   │   │   ├── Layout.jsx
│   │   │   ├── Loader.jsx
│   │   │   ├── ErrorToast.jsx
│   │   │   └── SuccessToast.jsx
│   │   ├── services/             # API service wrappers
│   │   │   ├── api.js
│   │   │   ├── emailService.js
│   │   │   ├── promptService.js
│   │   │   ├── agentService.js
│   │   │   └── draftService.js
│   │   ├── store/                # State management
│   │   │   └── useStore.js
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── .env                      # Environment variables (create this)
├── inbox/
│   └── mock_inbox.json          # Sample email data with hardcoded categories
└── README.md
```

## Features

### Core Features

- **Email Management**: View, search, and manage emails in an intuitive inbox interface
- **AI Categorization**: Emails are automatically categorized using hardcoded categories from mock data
- **Action Items Extraction**: Automatically identifies tasks and action items from emails
- **Draft Generation**: AI-powered draft generation with customizable tones
- **AI Agent Chat**: Interactive chat interface to query and analyze emails

### New Features

- **Email Analytics Dashboard**:

  - Visual statistics and insights
  - Category distribution charts
  - Top senders analysis
  - Priority distribution
  - Recent email trends
  - Average action items per email

- **Smart Filters**:

  - Filter by category
  - Filter by priority
  - Filter by action items (with/without)
  - Filter by draft status
  - Filter by date range (today, last 7 days, last 30 days)
  - Active filter count indicator

- **Bulk Actions**:

  - Select multiple emails
  - Bulk mark as read/unread
  - Bulk delete
  - Select all functionality
  - Visual selection indicators

- **Priority Scoring**:
  - AI-powered priority calculation (0-100 score)
  - Factors: urgency keywords, category, action items, body complexity
  - Priority levels: urgent, high, medium, low
  - Color-coded priority badges on email cards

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

   Edit `.env` file in the `backend` directory with the following content:

   ```env
   # Server Configuration
   PORT=8000

   # Google Gemini API Key
   # Get your API key from: https://makersuite.google.com/app/apikey
   GEMINI_API_KEY=your_gemini_api_key_here

   # Supabase Configuration
   # Get these from your Supabase project: Settings → API
   # Example URL format: https://xxxxxxxxxxxxx.supabase.co
   SUPABASE_URL=https://your-project-id.supabase.co
   SUPABASE_KEY=your_supabase_anon_key_here
   ```

   **Example `.env` file:**

   ```env
   PORT=8000
   GEMINI_API_KEY=AIzaSyD1234567890abcdefghijklmnopqrstuvwxyz
   SUPABASE_URL=https://abcdefghijklmnop.supabase.co
   SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImFiY2RlZmdoaWprbG1ub3AiLCJyb2xlIjoiYW5vbiIsImlhdCI6MTYxNjIzOTAyMiwiZXhwIjoxOTMxODE1MDIyfQ.example_signature_here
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

   Or manually create `.env`:

   ```env
   VITE_API_URL=http://localhost:8000/api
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

## Environment Variables

### Backend (.env)

Create `backend/.env` file with the following variables:

```env
# Server Configuration
PORT=8000

# Google Gemini API Key
# Required for AI features (categorization, action items, drafts, priority scoring)
# Get from: https://makersuite.google.com/app/apikey
GEMINI_API_KEY=your_gemini_api_key_here

# Supabase Configuration
# Required for database operations
# Get from: Supabase Dashboard → Settings → API
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your_supabase_anon_key_here
```

**Supabase URL Format:**

- Format: `https://[project-id].supabase.co`
- Example: `https://abcdefghijklmnop.supabase.co`
- Where to find: Supabase Dashboard → Settings → API → Project URL

**Supabase Key Format:**

- Format: JWT token (long string starting with `eyJ...`)
- Example: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImFiY2RlZmdoaWprbG1ub3AiLCJyb2xlIjoiYW5vbiIsImlhdCI6MTYxNjIzOTAyMiwiZXhwIjoxOTMxODE1MDIyfQ.example_signature`
- Where to find: Supabase Dashboard → Settings → API → anon/public key

**Gemini API Key Format:**

- Format: Alphanumeric string starting with `AIza...`
- Example: `AIzaSyD1234567890abcdefghijklmnopqrstuvwxyz`
- Where to find: [Google AI Studio](https://makersuite.google.com/app/apikey)

### Frontend (.env)

Create `frontend/.env` file:

```env
# Backend API URL
# Update if backend runs on different port or host
VITE_API_URL=http://localhost:8000/api
```

**For production:**

```env
VITE_API_URL=https://your-backend-domain.com/api
```

## Supabase Setup Guide

### 1. Create a Supabase Project

1. Go to [supabase.com](https://supabase.com)
2. Sign up or log in
3. Click **"New Project"**
4. Fill in project details:
   - **Name**: `email-productivity-agent` (or any name)
   - **Database Password**: Choose a strong password (save it securely)
   - **Region**: Select closest to you
5. Wait for project to be created (2-3 minutes)

### 2. Get Your Supabase Credentials

1. In your Supabase project dashboard, go to **Settings** → **API**
2. Copy the following values:

   **Project URL:**

   - Format: `https://[project-id].supabase.co`
   - Example: `https://abcdefghijklmnop.supabase.co`
   - This goes in `SUPABASE_URL` in your `.env` file

   **anon/public key:**

   - Format: JWT token (long string)
   - Example: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`
   - This goes in `SUPABASE_KEY` in your `.env` file

### 3. Set Up Database Tables

1. In Supabase dashboard, go to **SQL Editor**
2. Click **"New Query"**
3. Open `backend/supabase_schema.sql` from your project
4. Copy and paste the entire SQL script into the editor
5. Click **"Run"** to execute

This will create:

- `prompts` table - Stores AI prompt templates
- `emails` table - Stores processed emails with categories, action items, drafts
- `drafts` table - Stores email drafts

### 4. Configure Row Level Security (RLS)

The schema includes RLS policies that allow all operations for development. For production:

1. Go to **Authentication** → **Policies**
2. Review and adjust policies as needed
3. Consider implementing user-based access control

### 5. Update Environment Variables

Add your Supabase credentials to `backend/.env`:

```env
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-anon-key-here
```

**Example:**

```env
SUPABASE_URL=https://abcdefghijklmnop.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImFiY2RlZmdoaWprbG1ub3AiLCJyb2xlIjoiYW5vbiIsImlhdCI6MTYxNjIzOTAyMiwiZXhwIjoxOTMxODE1MDIyfQ.example_signature
```

## Gemini API Setup

### 1. Get API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the generated API key

### 2. Configure Environment Variable

Add to `backend/.env`:

```env
GEMINI_API_KEY=your_api_key_here
```

**Example:**

```env
GEMINI_API_KEY=AIzaSyD1234567890abcdefghijklmnopqrstuvwxyz
```

### 3. API Limits

- **Free tier**: 15 requests per minute
- **Paid tier**: Higher rate limits available
- See [Gemini API documentation](https://ai.google.dev/docs) for details

**Note:** The priority scoring feature uses the Gemini API, so ensure you have sufficient quota.

## How to Load Mock Inbox

### Option 1: Using the Frontend

1. Start both backend and frontend servers
2. Navigate to `http://localhost:5173`
3. Click **"Load Mock Inbox"** button on the Inbox page
4. Wait for processing to complete

### Option 2: Using API Directly

```bash
curl -X POST http://localhost:8000/api/emails/load_mock?clear_existing=true
```

### What Happens During Ingestion

1. **Loads emails** from `/inbox/mock_inbox.json`
2. **For each email:**
   - Extracts sender, subject, timestamp, body
   - Uses hardcoded category from mock data (work, newsletter, personal, promotion, spam)
   - Calls LLM with action item extraction prompt
   - Stores results in Supabase `emails` table

**Note:** Categories are now taken directly from the mock data file, not generated by AI.

### Expected Output

You should see:

- Emails with categories from mock data (work, newsletter, personal, promotion, spam)
- Action items extracted for each email
- All emails stored in the database
- Analytics data available on the Analytics page

## How Prompts Work

### Prompt System Overview

The system uses three types of prompts stored in the `prompts` table:

1. **Categorization Prompt** - Used for action item extraction (categories come from mock data)
2. **Action Item Prompt** - Extracts tasks and action items from emails
3. **Auto-Reply Prompt** - Generates email draft responses

### Accessing Prompts

1. **Via Frontend:**

   - Navigate to **Prompts** page
   - View and edit all three prompts
   - Click **Save Prompts** to update

2. **Via API:**

   ```bash
   # Get prompts
   GET /api/prompts

   # Update prompts
   PUT /api/prompts/{id}
   ```

### Default Prompts

Default prompts are automatically created when:

- Database is initialized
- First GET request to `/api/prompts` is made

Default prompts are defined in `backend/app/utils/prompt_templates.py`

### Customizing Prompts

1. Go to **Prompts** page in frontend
2. Edit the text in any of the three textareas
3. Use variables: `{from_name}`, `{from_email}`, `{subject}`, `{body}`
4. Click **Save Prompts**

Example prompt template:

```
Analyze the following email:
From: {from_name} ({from_email})
Subject: {subject}
Body: {body}

Extract any action items or tasks mentioned in this email.
```

## Usage Examples

### 1. Load and View Emails

```bash
# Load mock inbox
POST /api/emails/load_mock?clear_existing=true

# Get all emails
GET /api/emails

# Get specific email
GET /api/emails/{email_id}
```

### 2. Email Analytics

```bash
# Get email analytics
GET /api/emails/analytics
```

**Response includes:**

- Total emails count
- Emails by category
- Emails by priority
- Emails with action items
- Recent emails (last 7 days)
- Top senders
- Category distribution percentages

### 3. Smart Filtering

Use the Smart Filters component in the frontend to filter emails by:

- Category
- Priority
- Action items presence
- Draft status
- Date range

### 4. Bulk Actions

```bash
# Perform bulk action on multiple emails
POST /api/emails/bulk-action
{
  "email_ids": ["email-001", "email-002", "email-003"],
  "action": "delete"  # Options: delete, mark_read, mark_unread, categorize
}
```

### 5. Priority Scoring

```bash
# Calculate priority score for an email
POST /api/emails/{email_id}/priority-score
```

**Response includes:**

- Priority score (0-100)
- Priority level (urgent, high, medium, low)
- Scoring factors breakdown

### 6. Query Email with AI Agent

```bash
# Ask a question about an email
POST /api/agent/query
{
  "email_id": "email-001",
  "query": "Summarize this email"
}
```

**Preset queries:**

- "Summarize this email"
- "What tasks do I need to do?"
- "Draft a reply"
- "Is this urgent?"

### 7. Generate Email Draft

```bash
# Generate a draft
POST /api/drafts/generate
{
  "email_id": "email-001",
  "tone": "polite"
}

# Save the draft
POST /api/drafts/save
{
  "email_id": "email-001",
  "subject": "Re: Project Update",
  "body": "Thank you for the update...",
  "metadata": {}
}
```

### 8. Frontend Workflows

**Inbox Management:**

1. Click "Load Mock Inbox" to process emails
2. Use Smart Filters to find specific emails
3. Search emails using the search bar
4. Select emails for bulk actions
5. Click any email to view details

**Email Analytics:**

1. Navigate to **Analytics** page from sidebar
2. View statistics and insights
3. See category distribution
4. Check top senders
5. Review priority distribution

**Email Analysis:**

1. Open an email from inbox
2. View priority score (calculated automatically)
3. Click "Ask Agent" to chat about the email
4. Use preset queries or type custom questions

**Draft Generation:**

1. Go to **Drafts** page
2. Select an email and choose tone
3. Click "Generate Draft"
4. Edit subject and body
5. Click "Save Draft"

**Prompt Configuration:**

1. Go to **Prompts** page
2. Edit any of the three prompts
3. Click "Save Prompts"

## API Endpoints Reference

### Health

- `GET /api/health` - Check service health

### Emails

- `GET /api/emails` - Get all emails
- `GET /api/emails/{id}` - Get specific email
- `POST /api/emails` - Create new email
- `PUT /api/emails/{id}` - Update email
- `POST /api/emails/load_mock` - Load and process mock inbox
- `GET /api/emails/analytics` - Get email analytics and statistics
- `POST /api/emails/bulk-action` - Perform bulk actions on emails
- `POST /api/emails/{id}/analyze` - Analyze email with AI
- `POST /api/emails/{id}/priority-score` - Calculate priority score

### Prompts

- `GET /api/prompts` - Get all prompts
- `POST /api/prompts` - Create new prompt
- `PUT /api/prompts/{id}` - Update prompt

### Agent

- `POST /api/agent/query` - Query email with AI
- `POST /api/agent/analyze` - Analyze email
- `POST /api/agent/generate-draft` - Generate draft (legacy)

### Drafts

- `GET /api/drafts` - Get all drafts
- `GET /api/drafts/{id}` - Get specific draft
- `POST /api/drafts/generate` - Generate new draft
- `POST /api/drafts/save` - Save draft
- `PUT /api/drafts/{id}` - Update draft
- `DELETE /api/drafts/{id}` - Delete draft

## Troubleshooting

### Backend Issues

**Problem: Module not found errors**

```bash
# Solution: Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

**Problem: Port 8000 already in use**

```bash
# Solution: Use a different port
uvicorn app.main:app --reload --port 8001
# Then update frontend/.env: VITE_API_URL=http://localhost:8001/api
```

**Problem: Supabase connection errors**

- Verify `SUPABASE_URL` format: `https://[project-id].supabase.co`
- Verify `SUPABASE_KEY` is the anon/public key (not service role key)
- Check if Supabase project is active
- Verify tables exist (run `supabase_schema.sql`)
- Check network connectivity
- Ensure URL doesn't have trailing slash

**Problem: Gemini API errors**

- Verify `GEMINI_API_KEY` is set correctly
- Check API key is valid at [Google AI Studio](https://makersuite.google.com/app/apikey)
- Verify you haven't exceeded rate limits (15 req/min for free tier)
- Check API key has proper permissions
- Ensure API key starts with `AIza`

**Problem: Database initialization fails**

- The app will continue with limited functionality
- Check Supabase dashboard for table existence
- Manually run `supabase_schema.sql` if needed
- Verify RLS policies are created

**Problem: Analytics endpoint returns 500 error**

- Ensure route order is correct (specific routes before `/{id}` routes)
- Check database connection
- Verify emails table exists and has data

### Frontend Issues

**Problem: Cannot connect to backend**

- Verify backend is running on port 8000
- Check `VITE_API_URL` in `.env` file matches backend port
- Check CORS settings in backend
- Verify no firewall blocking connection
- Ensure backend URL doesn't have trailing slash

**Problem: npm install fails**

- Clear npm cache: `npm cache clean --force`
- Delete `node_modules` and `package-lock.json`
- Run `npm install` again
- Check Node.js version (requires 16+)

**Problem: Build errors**

- Check for TypeScript/ESLint errors
- Verify all dependencies are installed
- Clear Vite cache: `rm -rf node_modules/.vite`

**Problem: Tailwind styles not working**

- Verify `tailwind.config.js` is configured
- Check `postcss.config.js` exists
- Restart dev server after config changes

**Problem: Analytics page not loading**

- Check browser console for errors
- Verify backend analytics endpoint is accessible
- Ensure emails are loaded first

### Database Issues

**Problem: Tables don't exist**

- Run `backend/supabase_schema.sql` in Supabase SQL Editor
- Verify RLS policies are created
- Check table permissions

**Problem: Data not persisting**

- Verify Supabase connection credentials
- Check RLS policies allow operations
- Verify foreign key constraints
- Ensure `SUPABASE_URL` format is correct

### AI/LLM Issues

**Problem: Slow responses**

- Gemini API has rate limits (15 req/min free tier)
- Check network latency
- Consider using async processing for bulk operations
- Priority scoring may take a few seconds per email

**Problem: Action items not extracted**

- Review action item prompt template
- Ensure prompt includes clear instructions
- Check if email actually contains action items
- Verify Gemini API key is valid

**Problem: Priority scoring fails**

- Check Gemini API key is set
- Verify API quota hasn't been exceeded
- Check email exists in database
- Review backend logs for errors

### General Issues

**Problem: Mock inbox not loading**

- Verify `inbox/mock_inbox.json` exists
- Check file path is correct
- Verify JSON format is valid
- Check backend logs for errors
- Ensure Gemini API key is set (required for action items)

**Problem: Chat history not persisting**

- Chat history is stored in browser localStorage
- Clear browser data will remove history
- History is per email ID

**Problem: Drafts not saving**

- Verify database connection
- Check `drafts` table exists
- Verify email_id exists in emails table
- Check for validation errors

**Problem: Filters not working**

- Ensure emails are loaded first
- Check browser console for errors
- Verify filter state is updating
- Clear filters and try again

## Development Tips

### Backend Development

- Use `--reload` flag for auto-reload on code changes
- Check API docs at `http://localhost:8000/docs` for interactive testing
- Enable debug logging by setting log level in `main.py`
- Test routes in correct order (specific routes before parameterized routes)

### Frontend Development

- Use React DevTools for debugging
- Check browser console for errors
- Use Zustand DevTools for state inspection
- Hot module replacement should work automatically
- Check Network tab for API call issues

### Testing API

Use the interactive API docs:

1. Navigate to `http://localhost:8000/docs`
2. Click on any endpoint
3. Click "Try it out"
4. Fill in parameters
5. Click "Execute"

### Environment Variables Best Practices

- Never commit `.env` files to version control
- Use `.env.example` files as templates
- Document all required environment variables
- Use different values for development and production
- Keep API keys secure and rotate them regularly

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues and questions:

1. Check the Troubleshooting section
2. Review API documentation at `/docs`
3. Check backend logs for error messages
4. Verify environment variables are set correctly
5. Ensure Supabase URL format is correct: `https://[project-id].supabase.co`
