from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
import os, requests
from dotenv import load_dotenv

load_dotenv()          # reads your .env file automatically
app = FastAPI()        # creates the web server

# This defines what Salesforce must send us
class AskRequest(BaseModel):
    prompt: str        # the question the user typed
    record_id: str     # the Salesforce record ID
    crm_context: dict = {}  # the CRM fields (name, company etc.)

# This is the endpoint Salesforce calls
@app.post("/ask")
async def ask(req: AskRequest, x_api_key: str = Header(None)):

    # Step 1: Check the API key is correct
    if x_api_key != os.getenv("SF_API_KEY"):
        raise HTTPException(status_code=401, detail="Unauthorized")

    # Step 2: Build a summary of the CRM context
    context_str = ", ".join(
        f"{k}: {v}" for k, v in req.crm_context.items()
    )

    # Step 3: Call OpenAI with the prompt + CRM context
    headers = {
        "Authorization": f"Bearer {os.getenv('OPENAI_API_KEY')}"
    }
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {
                "role": "system",
                "content": f"You are a helpful CRM assistant. "
                           f"Here is the record context: {context_str}"
            },
            {
                "role": "user",
                "content": req.prompt
            }
        ]
    }
    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        json=payload,
        headers=headers
    )

    # Step 4: Extract the LLM's text response
    llm_text = response.json()["choices"][0]["message"]["content"]

    # Step 5: Send it back to Salesforce
    return {"text": llm_text, "record_id": req.record_id}

# A simple health check — visit /health to confirm the API is running
@app.get("/health")
async def health():
    return {"status": "ok"}