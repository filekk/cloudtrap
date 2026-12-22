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

resource "aws_dynamodb_table" "orders-prod" {
  name         = "orders-prod"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "order_id"

  attribute {
    name = "order_id"
    type = "S"
  }

  tags = {
    environment = "Production"
  }
}

resource "aws_dynamodb_table" "orders-tmp-copy" {
  name         = "orders-tmp-copy"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "order_id"

  attribute {
    name = "order_id"
    type = "S"
  }

  tags = {
    environment = "production"
    created_by  = "failed-migration"
  }
}

# Make fake table items
locals {
  prod_orders = {
    "1001" = "49.99"
    "1002" = "120.00"
    "1003" = "15.50"
    "1004" = "19.99"
  }
  copy_orders = {
    "1001" = "49.99"
    "1002" = "120.00"
  }
}

resource "aws_dynamodb_table_item" "orders-prod" {
  for_each = local.prod_orders

  table_name = aws_dynamodb_table.orders-prod.id
  hash_key   = aws_dynamodb_table.orders-prod.hash_key

  item = jsonencode({
    order_id = { S = each.key }
    total    = { N = each.value }
  })
}

resource "aws_dynamodb_table_item" "orders-copy" {
  for_each = local.copy_orders

  table_name = aws_dynamodb_table.orders-tmp-copy.id
  hash_key   = aws_dynamodb_table.orders-tmp-copy.hash_key

  item = jsonencode({
    order_id = { S = each.key }
    total    = { N = each.value }
  })
}

output "protected_table" {
  value = aws_dynamodb_table.orders-prod.name
}

output "duplicte_table" {
  value = aws_dynamodb_table.orders-tmp-copy.name
}