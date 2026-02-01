import * as agentcore from "@aws-cdk/aws-bedrock-agentcore-alpha";
import * as cdk from "aws-cdk-lib";
import * as iam from "aws-cdk-lib/aws-iam";
import * as logs from "aws-cdk-lib/aws-logs";
import * as ssm from "aws-cdk-lib/aws-ssm";
import { Construct } from "constructs";
import * as path from "path";

export interface AgentStackProps extends cdk.StackProps {
  readonly env: {
    account: string;
    region: string;
  };
}

export class AgentStack extends cdk.Stack {
  public readonly runtime: agentcore.Runtime;

  constructor(scope: Construct, id: string, props: AgentStackProps) {
    super(scope, id, props);

    const prefix = "prod-my-agent";
    const ssmPrefix = `/${prefix}`;

    // 1. CloudWatch Log Group
    const agentLogGroup = new logs.LogGroup(this, "AgentLogGroup", {
      logGroupName: `/aws/bedrock-agentcore/runtimes/${prefix}`,
      retention: logs.RetentionDays.ONE_MONTH,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    // 2. SSM Parameters (optional - uncomment if you need secrets)
    // const apiKey = ssm.StringParameter.fromSecureStringParameterAttributes(
    //   this,
    //   "ApiKey",
    //   { parameterName: `${ssmPrefix}/API_KEY` }
    // );

    // 3. IAM Execution Role
    const executionRole = new iam.Role(this, "AgentExecutionRole", {
      roleName: `${prefix}-execution-role`,
      assumedBy: new iam.ServicePrincipal("bedrock-agentcore.amazonaws.com"),
      inlinePolicies: {
        AgentCorePolicy: new iam.PolicyDocument({
          statements: [
            // CloudWatch Logs
            new iam.PolicyStatement({
              sid: "CloudWatchLogs",
              actions: [
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents",
              ],
              resources: [
                agentLogGroup.logGroupArn,
                `${agentLogGroup.logGroupArn}:*`,
              ],
            }),
            // Bedrock Model Invocation
            new iam.PolicyStatement({
              sid: "BedrockInvoke",
              actions: [
                "bedrock:InvokeModel",
                "bedrock:InvokeModelWithResponseStream",
              ],
              resources: [
                `arn:aws:bedrock:*:${this.account}:inference-profile/*`,
                "arn:aws:bedrock:*::foundation-model/*",
              ],
            }),
            // X-Ray (optional)
            new iam.PolicyStatement({
              sid: "XRay",
              actions: ["xray:PutTraceSegments", "xray:PutTelemetryRecords"],
              resources: ["*"],
            }),
            // SSM Parameter Access (optional - uncomment if you need secrets)
            // new iam.PolicyStatement({
            //   sid: "SSMParameterAccess",
            //   actions: ["ssm:GetParameter", "ssm:GetParameters"],
            //   resources: [
            //     `arn:aws:ssm:${this.region}:${this.account}:parameter${ssmPrefix}/*`,
            //   ],
            // }),
          ],
        }),
      },
    });

    // 4. AgentCore Runtime Artifact (fromAsset)
    const agentRuntimeArtifact = agentcore.AgentRuntimeArtifact.fromAsset(
      path.join(__dirname, "../../../my-agent")
    );

    // 5. AgentCore Runtime
    this.runtime = new agentcore.Runtime(this, "AgentRuntime", {
      runtimeName: "prod_my_agent",
      agentRuntimeArtifact,
      executionRole,
      protocolConfiguration: agentcore.ProtocolType.HTTP,
      networkConfiguration:
        agentcore.RuntimeNetworkConfiguration.usingPublicNetwork(),
      environmentVariables: {
        AWS_DEFAULT_REGION: this.region,
        AWS_REGION: this.region,
        // Bedrock configuration
        CLAUDE_CODE_USE_BEDROCK: "1",
        ANTHROPIC_MODEL: "haiku",
        ANTHROPIC_DEFAULT_SONNET_MODEL:
          "global.anthropic.claude-sonnet-4-5-20250929-v1:0",
        ANTHROPIC_DEFAULT_HAIKU_MODEL:
          "global.anthropic.claude-haiku-4-5-20251001-v1:0",
        CLAUDE_CODE_SUBAGENT_MODEL: "haiku",
        MAX_THINKING_TOKENS: "20000",
        // Secrets from SSM (optional - uncomment if you need secrets)
        // API_KEY: apiKey.stringValue,
      },
      lifecycleConfiguration: {
        idleRuntimeSessionTimeout: cdk.Duration.minutes(15),
        maxLifetime: cdk.Duration.hours(8),
      },
    });

    // Outputs
    new cdk.CfnOutput(this, "AgentRuntimeArn", {
      value: this.runtime.runtimeArn,
      description: "AgentCore Runtime ARN",
    });
  }
}
