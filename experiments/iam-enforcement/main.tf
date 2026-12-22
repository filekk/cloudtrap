provider "aws" {
  region                      = "us-east-1"
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  s3_use_path_style           = true

  endpoints {
    s3  = "http://localhost:4566"
    iam = "http://localhost:4566"
    sts = "http://localhost:4566"
  }
}

resource "aws_s3_bucket" "test_bucket" {
    bucket = "test-bucket"
}

resource "aws_s3_object" "test_object" {
  key = "testkey"
  bucket = aws_s3_bucket.test_bucket.id
  source = "${path.module}/test.txt"
}

resource "aws_iam_user" "test_user" {
  name = "test_user"
}

resource "aws_iam_user_policy" "test_policy" {
  user = aws_iam_user.test_user.id

  policy = jsonencode({
  Version = "2012-10-17"
  Statement = [
    {
      Sid      = "ListBucket"
      Effect   = "Allow"
      Action   = "s3:ListBucket"
      Resource = aws_s3_bucket.test_bucket.arn
    },
    {
      Sid      = "ReadObjects"
      Effect   = "Allow"
      Action   = "s3:GetObject"
      Resource = "${aws_s3_bucket.test_bucket.arn}/*"
    }
  ]
})
}

resource "aws_iam_access_key" "test_key" {
  user = aws_iam_user.test_user.id
}

output "secret_output" {
  value = aws_iam_access_key.test_key.secret
  sensitive = true
}

output "id_output" {
  value = aws_iam_access_key.test_key.id
}