# Claude Agent SDK + Bedrock AgentCore Sample

This is a sample project demonstrating how to build an AI agent using Claude Agent SDK and deploy it to Amazon Bedrock AgentCore with AWS CDK L2 constructs.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  AgentCore Runtime (Docker Container)                           │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Python App (claude-agent-sdk + bedrock-agentcore)      │   │
│  │       ↓                                                  │   │
│  │  Claude Code CLI (@anthropic-ai/claude-code)             │   │
│  │       ↓                                                  │   │
│  │  CLAUDE_CODE_USE_BEDROCK=1                               │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                    Amazon Bedrock (Claude)
                              ↓
                    MCP Server (Custom Tools)
                              ↓
                    External Data Sources
```

## Project Structure

```
.
├── my-agent/                    # Python agent application
│   ├── Dockerfile
│   ├── requirements.txt
│   └── src/
│       ├── agent.py             # AgentCore entrypoint
│       ├── core/                # Core utilities
│       ├── tools/               # MCP tools
│       └── prompts/             # System prompts
├── infrastructure/              # AWS CDK infrastructure
│   ├── lib/stacks/
│   │   └── agent-stack.ts       # AgentCore L2 stack
│   └── bin/cdk.ts               # CDK entrypoint
└── .github/workflows/
    └── cdk-deploy.yml           # CI/CD pipeline
```

## Prerequisites

### Bedrock Model Access

Enable the following models in AWS Console > Amazon Bedrock > Model access:

- Anthropic Claude 4.5 Sonnet
- Anthropic Claude 4.5 Haiku

### CDK Bootstrap

```bash
cdk bootstrap aws://ACCOUNT_ID/ap-northeast-1
```

### GitHub Secrets (for CI/CD)

| Secret Name | Description |
|-------------|-------------|
| `AWS_CDK_ROLE_ARN` | IAM role ARN for CDK deployment |

## Local Development

### Build and run Docker image

```bash
cd my-agent

# Build image
docker build -t my-agent .

# Run with AWS credentials
docker run -p 8080:8080 \
  -e AWS_ACCESS_KEY_ID \
  -e AWS_SECRET_ACCESS_KEY \
  -e AWS_SESSION_TOKEN \
  -e AWS_REGION=ap-northeast-1 \
  my-agent
```

### Test request

```bash
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"query": "Hello!"}'
```

## Deployment

### Manual deployment

```bash
cd infrastructure
pnpm install
pnpm build
npx cdk deploy AgentProdStack
```

### CI/CD

Push to `main` branch to trigger automatic deployment via GitHub Actions.

## Invoke the Agent

### AWS CLI

```bash
# Get Runtime ARN
RUNTIME_ARN=$(aws cloudformation describe-stacks \
  --stack-name AgentProdStack \
  --query 'Stacks[0].Outputs[?OutputKey==`AgentRuntimeArn`].OutputValue' \
  --output text)

# Invoke agent
aws bedrock-agentcore invoke-agent-runtime \
  --agent-runtime-arn $RUNTIME_ARN \
  --qualifier DEFAULT \
  --payload $(echo '{"query": "Hello!"}' | base64) \
  response.json

cat response.json
```

### Starter Toolkit CLI

```bash
pip install bedrock-agentcore-starter-toolkit

agentcore invoke --agent prod_my_agent '{"query": "Hello!"}'
```

## References

- [Claude Agent SDK Python](https://github.com/anthropics/claude-agent-sdk-python)
- [AWS CDK BedrockAgentCore L2](https://constructs.dev/packages/@aws-cdk/aws-bedrock-agentcore-alpha)
- [AgentCore Starter Toolkit](https://aws.github.io/bedrock-agentcore-starter-toolkit/)
- [Bedrock Cross-Region Inference](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles-support.html)

## License

MIT
