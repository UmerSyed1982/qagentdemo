# Engineering standards for this repository

Written by Q-Agent from the controls this application was certified against.
Copilot and Claude read this file, so these rules apply to generated code too.

## Identity and secrets

- Authenticate with `DefaultAzureCredential`. Never an API key, never a
  connection string. The Azure OpenAI resource has local authentication
  disabled, so a key would not work even if one were added.
- No secrets in application settings, `.env` files, or source. Anything secret
  belongs in Key Vault and reaches the app as a Key Vault reference.
- Storage is reached with Entra ID. Shared key access is disabled.

## Model output is untrusted input

This is the rule most easily broken by generated code, and it is the one that
turns a prompt injection into a real incident.

- Never pass model output — or any value the model chose, including tool call
  arguments — to `eval`, `exec`, `subprocess`, `os.system`, a SQL string, an
  outbound request URL, or a filesystem write.
- If the model selects an action, dispatch on a fixed allow-list of named
  actions. Never look up a function by a name the model produced.
- Validate every tool argument against a schema before it reaches the tool.

## Networking and transport

- HTTPS only. Minimum TLS 1.2. FTPS disabled.
- Anonymous blob access is off and stays off.
- For confidential or regulated data, public network access stays disabled.

## Observability

- Every resource sends diagnostics to the workspace this app was built with.
  A change with no log is a change nobody can investigate.

## Pipelines

- Deploy through the pipeline with a federated credential. No publish profiles,
  no long-lived secrets in Actions.
