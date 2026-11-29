# Items API

One API Gateway HTTP API route, `/items`, handled by a single Python 3.12 Lambda. `POST` stores a JSON object in DynamoDB. `GET` returns one item (`?id=`) or every item. The table uses partition key `id` and on-demand billing. The Lambda reads the table name from `TABLE_NAME`. Its role is only `DynamoDBCrudPolicy` on that table.

HTTP API (not REST API) because this API does not use WAF, usage plans, API keys, request validation, or caching. HTTP API costs less per request and adds less latency. The function is an on-demand Lambda: short Python handler, no steady traffic and no instance-type requirement. A Node.js Web Function does not fit this runtime.

The endpoint has no authorizer. Use it for this workshop, then add a JWT or IAM authorizer before storing real data. Deleting the stack keeps the table (`DeletionPolicy: Retain`).

## Prerequisites

- [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html)
- AWS credentials with permission to create Lambda, API Gateway, DynamoDB, and IAM
- Python 3.12 is provided by the Lambda runtime. `boto3` is already in that runtime, so there is no `requirements.txt`.

## Build

```bash
sam build
```

## Deploy

```bash
sam deploy --guided
```

Suggested stack name: `items-api`. Accept the prompts that create the IAM role. When the stack finishes, the `ApiUrl` output is the `/items` URL.

```bash
aws cloudformation describe-stacks \
  --stack-name items-api \
  --query "Stacks[0].Outputs[?OutputKey=='ApiUrl'].OutputValue" \
  --output text
```

## Call the API

```bash
API=$(aws cloudformation describe-stacks \
  --stack-name items-api \
  --query "Stacks[0].Outputs[?OutputKey=='ApiUrl'].OutputValue" \
  --output text)

curl -sS -X POST "$API" \
  -H 'content-type: application/json' \
  -d '{"name":"workshop-notebook","qty":2,"price":19.99}'

curl -sS "$API"

curl -sS "$API?id=PASTE_ID_HERE"
```

`POST` returns `201` with `id` and `created_at` added. A missing `id` returns `404`. Invalid JSON returns `400`. The route accepts every method so the function can return `405` for anything other than `GET` and `POST`:

```bash
curl -sS -D - -o /dev/null -X DELETE "$API"
```

## Invoke locally

`events/post-item.json` is an HTTP API payload 2.0 event. DynamoDB must be reachable (a deployed table, or a local endpoint you point the function at). `sam local invoke` uses the `TABLE_NAME` from the built template.

```bash
sam build
sam local invoke ItemsFunction --event events/post-item.json
```
