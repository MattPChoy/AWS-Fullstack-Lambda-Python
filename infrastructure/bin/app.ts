#!/usr/bin/env node
import 'source-map-support/register';
import * as cdk from 'aws-cdk-lib';
import { AwsFullstackStack } from '../lib/aws-fullstack-stack';

const app = new cdk.App();

new AwsFullstackStack(app, 'AwsFullstackStack', {
  env: {
    account: process.env.CDK_DEFAULT_ACCOUNT,
    region: process.env.CDK_DEFAULT_REGION || 'us-east-1',
  },
  description: 'AWS Full Stack Application - Vue + Python + CDK',
});

app.synth();
