# Items API

A small serverless API for the Air University watch party. `POST /items` saves a JSON object. `GET /items` lists every item. `GET /items?id=` returns one item.

## Prerequisites

Install these before you start:

- [Python 3.12](https://www.python.org/downloads/)
- [AWS SAM CLI](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html)
- AWS credentials configured on your machine (`aws sts get-caller-identity` should print your account)

Your credentials need permission to create Lambda, API Gateway, DynamoDB, and IAM roles.

## Deploy

Clone the repo, then build and deploy from that folder.

```bash
git clone https://github.com/hamzashabbir11/AWS-Re-Invent-Watchparty-Demo-Air-Univerisity-Islamabad-.git
cd AWS-Re-Invent-Watchparty-Demo-Air-Univerisity-Islamabad-
sam build
```

The first deploy is guided. SAM asks for a stack name and a region. `items-api` and `us-east-1` are fine. Say yes when it asks to create an IAM role and to save the settings.

```bash
sam deploy --guided
```

After that, the choices are saved. Later deploys are one command:

```bash
sam deploy
```

When it finishes, copy the `ApiUrl` output. That is the address for `/items`.

## Try it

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

Use the stack name you chose if it is not `items-api`. `POST` returns `201` and adds `id` and `created_at`. A missing id returns `404`.
