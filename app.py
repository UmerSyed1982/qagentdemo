"""
Minimal chat application, compliant by construction.

Two things here are deliberate and both are rubric controls:

  RT-03 / AI-01  Authentication is DefaultAzureCredential — the app's managed
                 identity in Azure, your az login session locally. There is no
                 API key anywhere, and the Azure OpenAI resource has local auth
                 disabled, so a leaked key could not be used even if one existed.

  RT-04          No secrets in configuration. The only settings read here are an
                 endpoint and a deployment name, neither of which is a secret.
"""
import os

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from fastapi import FastAPI
from openai import AzureOpenAI
from pydantic import BaseModel

ENDPOINT = os.environ["AZURE_OPENAI_ENDPOINT"]
DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")

token_provider = get_bearer_token_provider(
    DefaultAzureCredential(),
    "https://cognitiveservices.azure.com/.default",
)

client = AzureOpenAI(
    azure_endpoint=ENDPOINT,
    azure_ad_token_provider=token_provider,
    api_version="2024-10-21",
)

app = FastAPI(title="Chat")


class Ask(BaseModel):
    message: str


@app.get("/healthz")
def healthz():
    """Health probe. The blueprint points App Service at this path."""
    return {"ok": True}


@app.post("/chat")
def chat(ask: Ask):
    """
    Model output is returned to the caller and never executed.

    Do not pass any part of `reply` to eval, exec, subprocess, a SQL string or
    an outbound request URL. That path is what turns prompt injection into a
    real action, and it is control AIAPP-01 in the assessment.
    """
    completion = client.chat.completions.create(
        model=DEPLOYMENT,
        messages=[{"role": "user", "content": ask.message}],
        max_tokens=800,
    )
    reply = completion.choices[0].message.content
    return {"reply": reply}
