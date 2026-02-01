#!/usr/bin/env node
import * as cdk from "aws-cdk-lib";
import { AgentStack } from "../lib/stacks/agent-stack";

const app = new cdk.App();

new AgentStack(app, "AgentProdStack", {
  env: {
    account: process.env.CDK_DEFAULT_ACCOUNT!,
    region: "ap-northeast-1",
  },
});
