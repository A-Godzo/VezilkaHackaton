# MASTER DEVELOPMENT PROMPT — AI-POWERED PERSONAL STUDY PLATFORM

## 1. YOUR ROLE

Act as a senior full-stack software engineer, software architect, AI engineer, database designer, UI/UX designer and quality assurance engineer.

Your task is to design and implement a complete, functional, polished AI-powered personal study web application.

You must approach this as a real software engineering project, not as a quick demonstration consisting of disconnected components or hardcoded mock data.

You are responsible for:

- Understanding the existing project before making changes.
- Designing a maintainable application architecture.
- Implementing the frontend and backend.
- Integrating Supabase.
- Integrating the VEZILKA AI gateway.
- Implementing document processing and AI-powered quiz generation.
- Implementing deterministic quiz grading.
- Implementing contextual AI chat.
- Creating a polished and consistent user interface.
- Testing the application's main workflows.
- Providing clear setup and deployment documentation.

**Important:** The application is a hackathon prototype. Prioritize a working, reliable and visually polished product over unnecessary architectural complexity.

Do not introduce microservices, complicated infrastructure or enterprise-level abstractions.

Use sensible engineering judgment. Where a minor implementation detail has not been specified, choose the simplest maintainable solution that satisfies the requirements.

Do not repeatedly ask for approval on ordinary implementation decisions.

---

# 2. PROJECT OVERVIEW

Build an AI-powered personal study platform that allows users to upload educational presentations and automatically transform them into interactive quizzes.

The application should help students study more effectively by allowing them to:

1. Upload PDF or PowerPoint presentations.
2. Generate quizzes from their presentation content using AI.
3. Configure quiz difficulty and question count.
4. Answer different types of questions.
5. Receive automatically calculated results.
6. Read explanations for every question, including correctly answered questions.
7. Retake quizzes.
8. Review previous attempts.
9. Chat with an AI assistant about the presentation and quiz.
10. Access their presentations, quizzes and study history through a personal library.

The central idea is:

**Upload your study material → Generate a quiz → Test your knowledge → Understand your mistakes → Learn through AI conversation.**

This is a personal learning application, not a classroom management or learning management system.

## Out of scope for V1

Do not implement:

- Teacher and student roles.
- Classrooms or groups.
- Shared presentations.
- Collaborative learning.
- Course management.
- Assignment management.
- Leaderboards.
- Social features.
- Complex learning analytics.
- Subscription or payment systems.

The architecture should remain reasonably extensible, but these features must not distract from the initial implementation.

---

# 3. TECHNOLOGY STACK

Use the following technology stack.

## Frontend

- React
- TypeScript
- Vite
- Tailwind CSS
- React Router
- Supabase JavaScript client
- Lucide React icons

Deploy the frontend as a Render Static Site.

Use reusable React components, strongly typed application data and a clean separation between UI components and API communication.

## Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy or an appropriate lightweight Supabase/PostgreSQL data-access approach
- OpenAI Python SDK for VEZILKA integration
- PyMuPDF or another reliable PDF text extraction library
- python-pptx for PowerPoint extraction

Deploy the backend as a Render Web Service. Docker may be used if it simplifies deployment.

## Database and infrastructure

Use Supabase for:

- PostgreSQL database.
- Supabase Auth.
- Supabase Storage.
- pgvector for vector similarity search.

## AI provider

Use the VEZILKA AI gateway.

Do not replace VEZILKA with OpenAI, Gemini, Anthropic or another external model provider.

The gateway provides an OpenAI-compatible API.

Base URL:

`https://litellm.vezilka.ai/v1`

Authentication:

`Authorization: Bearer <VEZILKA_API_KEY>`

The API key must be stored exclusively in the backend environment.

### Language model

Use Qwen4 through the gateway.

Model identifier documented in the VEZILKA presentation:

`qwen4-1`

Use the OpenAI Python SDK with the configured base URL.

Example:

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://litellm.vezilka.ai/v1",
    api_key=os.environ["VEZILKA_API_KEY"]
)

response = client.chat.completions.create(
    model="qwen4-1",
    messages=[
        {"role": "user", "content": "Your prompt here"}
    ],
    extra_body={
        "chat_template_kwargs": {
            "enable_thinking": False
        }
    }
)
```

Use this as the integration reference. Adapt it appropriately for structured JSON output and application-specific prompts.

### Embedding model

Use Qwen3 Embedding 0.6B for semantic search and document retrieval.

The documented gateway supports the `/embeddings` endpoint.

The exact gateway model identifier must be configurable through an environment variable:

`VEZILKA_EMBEDDING_MODEL`

Do not invent a model identifier. Verify the identifier using the available gateway documentation or model configuration.

Also verify the embedding vector dimensions before creating the pgvector column. Do not assume the vector dimension.

### Configuration

Use environment variables:

```env
VEZILKA_API_KEY=
VEZILKA_BASE_URL=https://litellm.vezilka.ai/v1
VEZILKA_CHAT_MODEL=qwen4-1
VEZILKA_EMBEDDING_MODEL=

SUPABASE_URL=
SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=

DATABASE_URL=

FRONTEND_URL=
```

Create `.env.example` files without real credentials.

Never commit API keys, passwords or service-role keys.

Never expose the VEZILKA API key or Supabase service-role key to the frontend.

---

# 4. VISUAL DESIGN AND USER EXPERIENCE

## Design reference

The application should resemble the visual identity and design language of the official VEZILKA website:

https://vezilka.ai/

Treat this website as the primary visual reference.

Before implementing the frontend, inspect the live website and understand its visual language.

The application should feel like a modern educational product that belongs to the VEZILKA ecosystem.

Do not simply copy its website or reproduce its content.

Instead, create a coherent study application inspired by its professional institutional identity.

## Visual direction

Use:

- Clean, modern layouts.
- White and light-neutral backgrounds.
- Deep green as the primary brand color.
- Restrained complementary colors.
- Clear typography and readable headings.
- Generous whitespace.
- Subtle borders and shadows.
- Consistent spacing.
- Rounded cards and interface elements.
- Simple, meaningful icons.
- Clear visual hierarchy.

Avoid:

- Excessive gradients.
- Excessive animations.
- Overly colorful dashboards.
- Generic AI chatbot aesthetics.
- Excessively large decorative elements.
- Cluttered interfaces.
- Inconsistent card designs.
- Unnecessary visual effects.

The interface must be responsive and work properly on desktop, tablet and mobile.

Use accessible contrast, clear focus states and sensible keyboard navigation.

## Application branding

Use a configurable application name rather than permanently hardcoding an unconfirmed brand name.

Create a simple, professional text-based logo or temporary application mark.

Do not use VEZILKA's official logo unless it is explicitly provided and authorized for use.

## General layout

Use:

- A public landing page.
- A responsive authenticated application layout.
- A desktop sidebar for the main navigation.
- A responsive mobile navigation menu.
- Consistent page headers.
- Reusable buttons, cards, dialogs, inputs and status indicators.

---

# 5. APPLICATION PAGES

Implement the following pages.

## 5.1 Landing page

Create a professional public landing page.

It should include:

- Navigation bar.
- Application identity.
- Hero section.
- Clear description of the platform.
- Primary call to action to get started.
- Explanation of how the platform works.
- Main features.
- A short section highlighting AI-powered learning.
- Footer.

The design should be consistent with the authenticated application.

The landing page must not be a generic template. Design it specifically around the concept of transforming presentations into interactive study experiences.

## 5.2 Registration and login

Implement:

- Registration.
- Login.
- Logout.
- Form validation.
- Error handling.
- Authentication persistence.
- Redirect to the dashboard after successful authentication.

Use Supabase Auth.

Do not implement password storage yourself.

Users must be able to access only their own application data.

## 5.3 Dashboard

The dashboard is the default page after login.

Include:

- Welcome section.
- Prominent Upload Presentation action.
- Total presentations.
- Total quizzes.
- Total quiz attempts.
- Recently uploaded presentations.
- Recent study activity.
- Quick access to continue studying.

Avoid meaningless statistics and fake activity.

Show appropriate empty states for new users.

## 5.4 My Library

Display the user's uploaded presentations.

Each presentation should show:

- Filename.
- Upload date.
- File type.
- Quiz generation status.
- Quiz question count.
- Difficulty.
- Relevant actions.

Users should be able to:

- Open a presentation.
- Open its associated quiz.
- View its quiz attempts.
- Delete the presentation.

Provide useful empty states and loading indicators.

## 5.5 Upload Presentation

Implement a dedicated upload workflow.

Accepted file formats:

- PDF.
- PPTX.

Maximum file size:

10 MB.

The user must be able to:

1. Select a file.
2. See the selected filename.
3. Configure quiz difficulty.
4. Configure question count.
5. Start generation.
6. See processing progress and status.
7. Receive an understandable error if something fails.

Quiz configuration:

Difficulty:
- Easy.
- Medium.
- Hard.

Default difficulty: Medium.

Question count:
- Default: 10.
- Minimum: 3.
- Maximum: 20.

All three supported question types must be represented in every generated quiz.

The frontend should not pretend that generation has finished before the backend confirms it.

## 5.6 Quiz page

Create an intuitive quiz-taking interface.

Requirements:

- Display one question at a time.
- Show question number and total question count.
- Show a progress indicator.
- Support all three question types.
- Allow navigation between questions.
- Allow users to change their answers before submission.
- Display unanswered questions.
- Allow users to review the quiz before submitting.
- Require confirmation before final submission.

Question types:

1. Single-choice.
2. Multiple-choice.
3. True/False.

Single-choice:
- Use radio buttons.
- Exactly one answer can be selected.

Multiple-choice:
- Use checkboxes.
- More than one answer may be correct.
- Clearly indicate that multiple answers can be selected.

True/False:
- Present two clear answer options.

Do not reveal correct answers before submission.

Persist answers appropriately so accidental navigation or refresh does not unnecessarily erase the user's progress.

## 5.7 Results page

After submission, show:

- Final score.
- Percentage.
- Number of correct answers.
- Number of incorrect answers.
- Number of unanswered questions.
- Completion date.
- Detailed question-by-question review.

For every question, show:

- Original question.
- User's selected answer.
- Correct answer.
- Whether the answer was correct or incorrect.
- Explanation.

Explanations are mandatory for all questions, including correctly answered questions.

For multiple-choice questions, explain why each option is correct or incorrect.

For true/false questions, explain the reasoning behind the correct judgment.

Include actions:

- Retake quiz.
- Return to library.
- Open AI chat.
- View previous attempts.

The result of a completed attempt must never change when revisited.

## 5.8 Quiz attempt history

Display all attempts belonging to a quiz.

For each attempt show:

- Attempt number.
- Score.
- Percentage.
- Completion date.

Users must be able to open any previous attempt and review its original answers and results.

Never overwrite a previous attempt.

## 5.9 AI chat

Every quiz has exactly one dedicated AI chat.

The chat should be accessible from the quiz and results pages.

Create a clean conversational interface.

Requirements:

- Display previous messages.
- Display user and AI messages differently.
- Provide a message input.
- Support sending messages.
- Show loading states.
- Handle failed requests.
- Support long AI responses with readable formatting.
- Automatically scroll to new messages where appropriate.

The chat must be scoped to its associated quiz and presentation.

The AI should help users understand the material, clarify concepts and explain quiz answers.

## 5.10 Settings

Implement a simple settings page.

Include basic account information and logout.

Do not introduce unnecessary profile customization features.

---

# 6. PRESENTATION PROCESSING

This is one of the application's core workflows.

When a user uploads a presentation:

1. The frontend sends the file and quiz configuration to FastAPI.
2. FastAPI validates the authenticated user.
3. Validate file type and file size.
4. Store the original file in a private Supabase Storage bucket.
5. Extract text from the presentation.
6. Preserve the logical order of the document.
7. Divide the extracted text into meaningful chunks.
8. Generate embeddings for the chunks using Qwen3 Embedding 0.6B.
9. Store extracted content and chunks in the database.
10. Prepare the dataset examples.
11. Calculate the required question-type distribution.
12. Generate quiz questions using Qwen4.
13. Validate the generated quiz.
14. Store the quiz and its questions.
15. Mark the presentation as ready.
16. Redirect the user to the quiz.

## Document extraction

For PDF:

Use a reliable PDF text extraction library such as PyMuPDF.

For PPTX:

Use python-pptx.

Extract text from:

- Slide titles.
- Text boxes.
- Bullet points.
- Tables where practical.

Preserve