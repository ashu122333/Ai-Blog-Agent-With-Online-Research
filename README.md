# AI Blog Generator Agent

An AI-powered blog generation API built with **LangGraph** and **FastAPI**. It can research a topic, create a blog outline, write sections, and return the final blog in Markdown.

## Features

- AI blog generation using LangGraph
- Web research with Tavily
- LLM access through OpenRouter
- Password-based login
- JWT authentication for protected endpoints
- FastAPI documentation with Swagger UI
- Ready to deploy on Render

## Tech Stack

- Python
- FastAPI
- LangGraph
- OpenRouter
- Tavily Search
- JWT

## Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd <project-folder>
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\\\\Scripts\\\\activate
```

macOS / Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
API_ACCESS_PASSWORD=your-private-password
JWT_SECRET_KEY=your-long-random-secret
OPENROUTER_API_KEY=your-openrouter-api-key
TAVILY_API_KEY=your-tavily-api-key

OPENROUTER_MODEL=qwen/qwen3.5-9b
```

Keep your `.env` file private. Do not upload it to GitHub.

### 5. Run the API

```bash
uvicorn main:app --reload
```

Open the API documentation:

`http://127.0.0.1:8000/docs`

## API Usage

### 1. Login and get a JWT token

**Endpoint:** `POST /auth/login`

Request:

```json
{
  "password": "your-private-password"
}
```

The API returns an access token. The token is valid for **1 hour**.

### 2. Generate a blog

**Endpoint:** `POST /blog/generate`

Add this header:

```text
Authorization: Bearer YOUR_JWT_TOKEN
```

Request:

```json
{
  "topic": "How artificial intelligence is changing software development"
}
```

The response contains the generated blog in Markdown:

```json
{
  "blog_markdown": "# Your Generated Blog..."
}
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Basic service status |
| GET | `/health` | Health check |
| POST | `/auth/login` | Get a JWT token using the private password |
| POST | `/blog/generate` | Generate a blog using a valid JWT token |

## Deploy on Render

1. Push the project to a GitHub repository.
2. Create a new **Web Service** on [Render](https://render.com/).
3. Connect your repository.
4. Set the build command:

   ```bash
   pip install -r requirements.txt
   ```

5. Set the start command:

   ```bash
   uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

6. Add the environment variables from the setup section in Render's **Environment** settings.
7. Deploy the service.

After deployment, open:

`https://your-service-name.onrender.com/docs`

## Security Notes

- The login password and JWT secret must be stored as environment variables.
- Never commit API keys, passwords, JWT secrets, or your `.env` file.
- Anyone who knows the shared password can obtain a token.
- Keep your JWT token private. Anyone with the token can access the protected blog endpoint until it expires.

---

Built with Python, FastAPI, and LangGraph.