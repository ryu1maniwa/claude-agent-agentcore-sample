FROM python:3.12-slim

# Create non-root user (required for Claude Agent SDK)
RUN groupadd -r agent && useradd -r -g agent -m agent

WORKDIR /app

# System dependencies + Node.js
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y nodejs \
    && rm -rf /var/lib/apt/lists/*

# Install Claude Code CLI globally
RUN npm install -g @anthropic-ai/claude-code

# Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application code
COPY src/ ./src/
RUN chown -R agent:agent /app

USER agent

# Bedrock configuration
ENV CLAUDE_CODE_USE_BEDROCK=1
ENV ANTHROPIC_MODEL=haiku
ENV ANTHROPIC_DEFAULT_SONNET_MODEL=global.anthropic.claude-sonnet-4-5-20250929-v1:0
ENV ANTHROPIC_DEFAULT_HAIKU_MODEL=global.anthropic.claude-haiku-4-5-20251001-v1:0
ENV CLAUDE_CODE_SUBAGENT_MODEL=haiku
ENV MAX_THINKING_TOKENS=1024

EXPOSE 8080
CMD ["python", "-m", "src.agent"]
