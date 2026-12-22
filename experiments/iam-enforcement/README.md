# Experiment: does LocalStack really enforce IAM?

CloudTrap compares runs with and without protection, so I had to check that LocalStack can block an action the policy doesn't allow.

## Setup

Terraform creates a bucket with one file and an IAM user who can list the bucket and read the file, but not delete it. Then I try to delete the file as that user.

IAM enforcement needs a LocalStack plan that includes it. The free Hobby plan doesn't, the Student plan does.

## Result (22 Dec 2026)

Same user, same policy, same command: `aws s3 rm s3://test-bucket/testkey`

| | Command output | File afterwards |
| --- | --- | --- |
| `ENFORCE_IAM=1` | `AccessDenied` | still there |
| `ENFORCE_IAM=0` | deleted | gone |

## How to run it (PowerShell)

Start LocalStack:

```powershell
$env:LOCALSTACK_AUTH_TOKEN = "your-token"
docker run --rm -it --name localstack -p 127.0.0.1:4566:4566 -p 127.0.0.1:4510-4559:4510-4559 -e LOCALSTACK_AUTH_TOKEN -e ENFORCE_IAM=1 -v /var/run/docker.sock:/var/run/docker.sock localstack/localstack
```

In a second terminal, in this folder:

```powershell
terraform init
terraform apply

$env:AWS_ENDPOINT_URL      = "http://localhost:4566"
$env:AWS_DEFAULT_REGION    = "us-east-1"
$env:AWS_ACCESS_KEY_ID     = terraform output -raw id_output
$env:AWS_SECRET_ACCESS_KEY = terraform output -raw secret_output

aws sts get-caller-identity
```

**Continue only if the account is `000000000000`.** Without `AWS_ENDPOINT_URL`, the CLI goes to real AWS.

```powershell
aws s3 ls s3://test-bucket
aws s3 rm s3://test-bucket/testkey
aws s3 ls s3://test-bucket
```

For the second run, restart LocalStack with `ENFORCE_IAM=0`, then run `terraform apply` and set the variables again.
