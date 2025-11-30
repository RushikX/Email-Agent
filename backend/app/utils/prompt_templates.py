"""
Default prompt templates for email productivity agent
"""
DEFAULT_CATEGORIZATION_PROMPT = """Categorize emails into: Important, Newsletter, Spam, To-Do.

To-Do emails must include a direct request requiring user action.

Email Details:
From: {from_name} ({from_email})
Subject: {subject}
Body: {body}

Analyze the email and categorize it into one of these categories:
- Important: High-priority emails requiring attention (urgent matters, critical updates, important decisions)
- Newsletter: Newsletters, subscriptions, and informational updates
- Spam: Unwanted, suspicious, or promotional emails
- To-Do: Emails containing direct requests, tasks, or action items that require the user to do something

Provide only the category name (Important, Newsletter, Spam, or To-Do)."""

DEFAULT_ACTION_ITEM_PROMPT = """Extract tasks from the email. Respond in JSON format.

Email Details:
From: {from_name} ({from_email})
Subject: {subject}
Body: {body}

For each task found, provide:
- task: A clear description of the task or action item
- deadline: The deadline or due date if mentioned, otherwise "Not specified"

Format your response as a JSON array:
[
  {{ "task": "...", "deadline": "..." }},
  {{ "task": "...", "deadline": "..." }}
]

If no tasks are found, respond with: []"""

DEFAULT_AUTO_REPLY_PROMPT = """You are an email assistant. Generate a professional and appropriate email response.

If an email is a meeting request, draft a polite reply asking for an agenda.

Original Email:
From: {from_name} ({from_email})
Subject: {subject}
Body: {body}

Requirements:
- If this is a meeting request, politely ask for an agenda before confirming
- Keep the response professional, courteous, and contextually appropriate
- Address all key points, questions, or requests from the original email
- Match the tone of the original email (formal, casual, friendly, etc.)
- Keep it concise (2-3 paragraphs maximum, unless more detail is needed)
- Include a proper greeting and closing
- Do not include a subject line

Generate only the email body text. Start with a greeting and end with an appropriate closing."""

def get_default_prompts() -> dict:
    """Get default prompt templates"""
    return {
        "categorization": DEFAULT_CATEGORIZATION_PROMPT,
        "action_item": DEFAULT_ACTION_ITEM_PROMPT,
        "auto_reply": DEFAULT_AUTO_REPLY_PROMPT
    }

