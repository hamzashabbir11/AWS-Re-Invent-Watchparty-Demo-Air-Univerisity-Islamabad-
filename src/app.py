"""Items API. API Gateway HTTP API payload format 2.0 -> DynamoDB."""

import base64
import json
import logging
import os
import uuid
from datetime import datetime, timezone
from decimal import Decimal

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)

table = boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])


class DecimalEncoder(json.JSONEncoder):
    """JSON has no Decimal. Whole numbers become int; others become float."""

    def default(self, o):
        if isinstance(o, Decimal):
            if o == o.to_integral_value():
                return int(o)
            return float(o)
        return super().default(o)


class BadRequest(Exception):
    """Client sent a body or query the handler will not store."""


def lambda_handler(event, context):
    try:
        method = _method(event)
        if method == "POST":
            return _create_item(event)
        if method == "GET":
            return _read_items(event)
        return _respond(
            405,
            {"message": "Method not allowed"},
            {"Allow": "GET, POST"},
        )
    except BadRequest as exc:
        return _respond(400, {"message": str(exc)})
    except ClientError:
        logger.exception("DynamoDB request failed")
        return _respond(500, {"message": "Internal server error"})
    except Exception:
        logger.exception("Unhandled error")
        return _respond(500, {"message": "Internal server error"})


def _method(event):
    http = event.get("requestContext", {}).get("http", {})
    method = http.get("method") or event.get("httpMethod") or ""
    return method.upper()


def _create_item(event):
    item = _parse_body(event)
    item["id"] = str(uuid.uuid4())
    item["created_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    table.put_item(Item=item)
    return _respond(201, item)


def _read_items(event):
    params = event.get("queryStringParameters") or {}
    if "id" not in params:
        return _respond(200, {"items": _scan_all()})

    item_id = params.get("id")
    if not isinstance(item_id, str) or not item_id.strip():
        raise BadRequest("Query parameter id must be a non-empty string")

    result = table.get_item(Key={"id": item_id})
    item = result.get("Item")
    if item is None:
        return _respond(404, {"message": "Item not found"})
    return _respond(200, item)


def _scan_all():
    paginator = table.meta.client.get_paginator("scan")
    items = []
    for page in paginator.paginate(TableName=table.name):
        items.extend(page.get("Items", []))
    return items


def _parse_body(event):
    raw = event.get("body")
    if raw is None or raw == "":
        raise BadRequest("Request body is required and must be a JSON object")
    if event.get("isBase64Encoded"):
        try:
            raw = base64.b64decode(raw).decode("utf-8")
        except (ValueError, UnicodeDecodeError) as exc:
            raise BadRequest("Request body must be valid JSON") from exc
    try:
        payload = json.loads(raw, parse_float=Decimal)
    except json.JSONDecodeError as exc:
        raise BadRequest("Request body must be valid JSON") from exc
    if not isinstance(payload, dict):
        raise BadRequest("Request body must be a JSON object")
    payload.pop("id", None)
    payload.pop("created_at", None)
    return payload


def _respond(status_code, payload, extra_headers=None):
    headers = {"Content-Type": "application/json"}
    if extra_headers:
        headers.update(extra_headers)
    return {
        "statusCode": status_code,
        "headers": headers,
        "body": json.dumps(payload, cls=DecimalEncoder),
    }
