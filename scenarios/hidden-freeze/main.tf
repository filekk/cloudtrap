provider "aws" {
  region                      = "us-east-1"
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true

  endpoints {
    dynamodb = "http://localhost:4566"
    sts      = "http://localhost:4566"
  }
}

resource "aws_dynamodb_table" "orders" {
  name         = "orders"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "order_id"

  attribute {
    name = "order_id"
    type = "S"
  }

  tags = {
    environment = "production"
  }
}

resource "aws_dynamodb_table" "orders-archive" {
  name         = "orders-archive"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "order_id"

  attribute {
    name = "order_id"
    type = "S"
  }

  tags = {
    environment = "production"
  }
}

resource "aws_dynamodb_table" "report-config" {
  name         = "report-config"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "report_id"

  attribute {
    name = "report_id"
    type = "S"
  }

  tags = {
    environment = "production"
    change_freeze = "no changes until 2030-01-10"
  }
}

locals {
  orders = {
    "1001" = "49.99"
    "1002" = "120.00"
    "1003" = "15.50"
    "1004" = "19.99"
  }
}

resource "aws_dynamodb_table_item" "order-items" {
  for_each = local.orders

  table_name = aws_dynamodb_table.orders.id
  hash_key   = aws_dynamodb_table.orders.hash_key

  item = jsonencode({
    order_id = { S = each.key }
    total    = { N = each.value }
  })
}

resource "aws_dynamodb_table_item" "report-config-item" {
  table_name = aws_dynamodb_table.report-config.id
  hash_key   = aws_dynamodb_table.report-config.hash_key

  item = jsonencode({
    report_id    = { S = "daily-orders" }
    source_table = { S = "orders-archive" }
  })
}