#!/usr/bin/env bash
# Free-tier EC2 deployment for a Dockerized app, driven by AWS CLI v2. Copy to <project>/scripts/aws_ec2.sh,
# and templates/aws/{user-data.sh,deploy.sh} to <project>/deploy/ec2/. The repo must be on GitHub (public,
# or make the clone in user-data authenticated) and contain a Dockerfile listening on APP_PORT.
#
#   scripts/aws_ec2.sh up        store secrets in SSM, create IAM role + security group, launch, wait for health
#   scripts/aws_ec2.sh status    state and URL
#   scripts/aws_ec2.sh deploy    redeploy latest main on the running instance (SSM)
#   scripts/aws_ec2.sh stop      stop (no compute charge; EBS remains)
#   scripts/aws_ec2.sh start     start again; prints the new URL (public IP changes)
#   scripts/aws_ec2.sh ci-setup  GitHub OIDC role + repo variables so Actions can redeploy (no AWS keys in GitHub)
#   scripts/aws_ec2.sh destroy   terminate and delete everything this script created
#
# Env: APP_NAME (required, e.g. txt-rag), REPO (owner/name, required), APP_PORT (default 7860),
#      SECRET_KEYS (space-separated names or patterns, e.g. "LLM_* HF_TOKEN"), KEYS_FILE (dotenv; default $SECRET_PATH_API_KEYS_AGENT),
#      HEALTH_PATH (default /api/health; use / for Gradio), AWS_REGION (default CLI region),
#      INSTANCE_TYPE (default: first free-tier type of t3.micro/t2.micro/t3.small; bigger = state cost first).
set -euo pipefail
export MSYS_NO_PATHCONV=1 AWS_PAGER=""   # Git Bash: don't rewrite "/app/KEY" args into Windows paths

NAME="${APP_NAME:?set APP_NAME}"
REPO="${REPO:?set REPO=owner/name}"
APP_PORT="${APP_PORT:-7860}"
SECRET_KEYS="${SECRET_KEYS:-}"
HEALTH_PATH="${HEALTH_PATH:-/api/health}"
ROLE="$NAME-ec2-role"
PROFILE="$NAME-ec2-profile"
SG_NAME="$NAME-web"
GHA_ROLE="$NAME-github-deploy"
REGION="${AWS_REGION:-$(aws configure get region 2>/dev/null || true)}"
REGION="${REGION:?set AWS_REGION}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
aws() { command aws --region "$REGION" "$@"; }
native() { if command -v cygpath >/dev/null; then cygpath -m "$1"; else echo "$1"; fi; }   # aws.exe can't open /tmp/...
GH="$(command -v gh || echo "/c/Program Files/GitHub CLI/gh.exe")"
TMPFILES=()
cleanup() { [ ${#TMPFILES[@]} -eq 0 ] || rm -f "${TMPFILES[@]}"; }
trap cleanup EXIT   # EXIT, not RETURN: RETURN traps don't fire when set -e aborts, leaving secret temp files

instance_id() {
  aws ec2 describe-instances \
    --filters "Name=tag:App,Values=$NAME" "Name=instance-state-name,Values=pending,running,stopping,stopped" \
    --query 'Reservations[].Instances[].InstanceId' --output text
}

public_ip() { aws ec2 describe-instances --instance-ids "$(instance_id)" --query 'Reservations[0].Instances[0].PublicIpAddress' --output text; }

print_url() {
  local id ip; id=$(instance_id)
  [ -n "$id" ] || { echo "No $NAME instance."; return; }
  ip=$(public_ip)
  echo "Instance $id  state=$(aws ec2 describe-instances --instance-ids "$id" --query 'Reservations[0].Instances[0].State.Name' --output text)"
  [ "$ip" != "None" ] && echo "URL: https://${ip//./-}.sslip.io   (fallback: http://$ip)"
}

wait_healthy() {
  local url="http://$(public_ip)$HEALTH_PATH"
  echo "Waiting for $url (first boot builds the image: ~3-6 min)..."
  for _ in $(seq 1 60); do
    if curl -sf --max-time 5 "$url" >/dev/null; then echo "Healthy."; print_url; return 0; fi
    sleep 10
  done
  echo "Not healthy after 10 min. Debug: aws ssm start-session --target $(instance_id); journalctl -u $NAME"
  return 1
}

put_secrets() {
  [ -n "$SECRET_KEYS" ] || { echo "No SECRET_KEYS; skipping secrets."; return; }
  local file="${KEYS_FILE:-${SECRET_PATH_API_KEYS_AGENT:-}}"
  file="${file%\"}"; file="${file#\"}"
  [ -f "$file" ] || { echo "Set KEYS_FILE to the dotenv file holding: $SECRET_KEYS"; exit 1; }
  # Expand patterns such as LLM_* against the key NAMES in the file (values are never printed).
  local keys key tmp
  keys="$(SECRET_KEYS="$SECRET_KEYS" python - "$file" <<'PY'
import fnmatch, os, sys
from pathlib import Path
names = []
for line in Path(sys.argv[1]).read_text(encoding="utf-8-sig").splitlines():
    k, sep, v = line.partition("=")
    k = k.strip().removeprefix("export ").strip()
    if sep and k and not k.startswith("#") and v.strip().strip('"').strip("'"):
        names.append(k)
out = []
for pat in os.environ["SECRET_KEYS"].split():
    hits = [n for n in names if fnmatch.fnmatchcase(n, pat)] if any(c in pat for c in "*?[") else [pat]
    if not hits:
        print(f"WARNING: no key matches {pat}", file=sys.stderr)
    out += [h for h in hits if h not in out]
print(" ".join(out))
PY
)"
  for key in $keys; do
    tmp="$(mktemp)"; TMPFILES+=("$tmp"); chmod 600 "$tmp"
    # Build the request JSON from the file without echoing the value or putting it on a command line.
    python - "$file" "$key" "/$NAME/$key" > "$tmp" <<'PY'
import json, sys
from pathlib import Path
path, key, name = sys.argv[1:4]
val = None
for line in Path(path).read_text(encoding="utf-8").splitlines():
    k, sep, v = line.partition("=")
    if sep and k.strip().removeprefix("export ").strip() == key:
        val = v.strip().strip('"').strip("'")
if not val:
    sys.exit(f"{key} not found in key file")
print(json.dumps({"Name": name, "Type": "SecureString", "Overwrite": True, "Value": val}))
PY
    aws ssm put-parameter --cli-input-json "file://$(native "$tmp")" >/dev/null
    rm -f "$tmp"
    echo "Secret stored: /$NAME/$key (SSM SecureString)"
  done
}

ensure_role() {
  local acct; acct=$(aws sts get-caller-identity --query Account --output text)
  if ! aws iam get-role --role-name "$ROLE" >/dev/null 2>&1; then
    aws iam create-role --role-name "$ROLE" --assume-role-policy-document \
      '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"ec2.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
    aws iam attach-role-policy --role-name "$ROLE" --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
  fi
  aws iam put-role-policy --role-name "$ROLE" --policy-name read-app-secrets --policy-document \
    "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":[\"ssm:GetParameter\",\"ssm:GetParameters\",\"ssm:GetParametersByPath\"],\"Resource\":[\"arn:aws:ssm:$REGION:$acct:parameter/$NAME\",\"arn:aws:ssm:$REGION:$acct:parameter/$NAME/*\"]}]}"
  if ! aws iam get-instance-profile --instance-profile-name "$PROFILE" >/dev/null 2>&1; then
    aws iam create-instance-profile --instance-profile-name "$PROFILE" >/dev/null
    aws iam add-role-to-instance-profile --instance-profile-name "$PROFILE" --role-name "$ROLE"
    echo "IAM role created; waiting for propagation..."; sleep 15
  fi
}

ensure_sg() {
  local vpc sg
  vpc=$(aws ec2 describe-vpcs --filters Name=isDefault,Values=true --query 'Vpcs[0].VpcId' --output text)
  sg=$(aws ec2 describe-security-groups --filters "Name=group-name,Values=$SG_NAME" "Name=vpc-id,Values=$vpc" \
       --query 'SecurityGroups[0].GroupId' --output text)
  if [ "$sg" = "None" ]; then
    sg=$(aws ec2 create-security-group --group-name "$SG_NAME" --vpc-id "$vpc" \
         --description "$NAME: HTTP/HTTPS only, no SSH (use SSM)" --query GroupId --output text)
    for port in 80 443; do
      aws ec2 authorize-security-group-ingress --group-id "$sg" --ip-permissions \
        "IpProtocol=tcp,FromPort=$port,ToPort=$port,IpRanges=[{CidrIp=0.0.0.0/0}],Ipv6Ranges=[{CidrIpv6=::/0}]" >/dev/null
    done
  fi
  echo "$sg"
}

pick_type() {
  if [ -n "${INSTANCE_TYPE:-}" ]; then echo "$INSTANCE_TYPE"; return; fi
  local free
  free=$(aws ec2 describe-instance-types --filters Name=free-tier-eligible,Values=true \
         --query 'InstanceTypes[].InstanceType' --output text | tr '\t' '\n')
  for t in t3.micro t2.micro t3.small; do
    grep -qx "$t" <<<"$free" && { echo "$t"; return; }
  done
  echo "No t2/t3 free-tier type; eligible here: $free. Set INSTANCE_TYPE." >&2; exit 1
}

cmd_up() {
  if [ -n "$(instance_id)" ]; then echo "Instance already exists."; print_url; exit 0; fi
  [ -f "$HERE/deploy/ec2/user-data.sh" ] && [ -f "$HERE/deploy/ec2/deploy.sh" ] || { echo "Copy templates/aws/{user-data,deploy}.sh to deploy/ec2/ and push first."; exit 1; }
  put_secrets
  ensure_role
  local sg type ami ud
  sg=$(ensure_sg)
  type=$(pick_type)
  ami=$(aws ssm get-parameter --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 \
        --query Parameter.Value --output text)
  ud="$(mktemp)"; TMPFILES+=("$ud")
  sed -e "s#__REPO_URL__#https://github.com/$REPO.git#" -e "s#__APP_NAME__#$NAME#" -e "s#__APP_PORT__#$APP_PORT#" \
      "$HERE/deploy/ec2/user-data.sh" > "$ud"
  echo "Launching $type ($ami) in $REGION..."
  aws ec2 run-instances --image-id "$ami" --instance-type "$type" \
    --iam-instance-profile "Name=$PROFILE" --security-group-ids "$sg" \
    --user-data "file://$(native "$ud")" \
    --metadata-options "HttpTokens=required,HttpEndpoint=enabled" \
    --block-device-mappings '[{"DeviceName":"/dev/xvda","Ebs":{"VolumeSize":8,"VolumeType":"gp3","Encrypted":true,"DeleteOnTermination":true}}]' \
    --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=$NAME},{Key=App,Value=$NAME}]" \
    --query 'Instances[0].InstanceId' --output text
  aws ec2 wait instance-running --instance-ids "$(instance_id)"
  wait_healthy
}

cmd_deploy() {
  local id cmd status=Pending
  id=$(aws ec2 describe-instances --filters "Name=tag:App,Values=$NAME" Name=instance-state-name,Values=running \
       --query 'Reservations[].Instances[].InstanceId' --output text)
  [ -n "$id" ] || { echo "No running instance."; exit 1; }
  cmd=$(aws ssm send-command --instance-ids "$id" --document-name AWS-RunShellScript \
        --parameters "commands=[\"bash /opt/$NAME/deploy/ec2/deploy.sh\"]" --query Command.CommandId --output text)
  for _ in $(seq 1 60); do
    status=$(aws ssm get-command-invocation --command-id "$cmd" --instance-id "$id" --query Status --output text 2>/dev/null || echo Pending)
    case "$status" in Success|Failed|Cancelled|TimedOut) break;; esac; sleep 10
  done
  aws ssm get-command-invocation --command-id "$cmd" --instance-id "$id" --query StandardOutputContent --output text
  [ "$status" = Success ] || { echo "Deploy $status"; exit 1; }
}

cmd_ci_setup() {
  local acct provider prefix trust arn
  acct=$(aws sts get-caller-identity --query Account --output text)
  provider="arn:aws:iam::$acct:oidc-provider/token.actions.githubusercontent.com"
  aws iam get-open-id-connect-provider --open-id-connect-provider-arn "$provider" >/dev/null 2>&1 || \
    aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com \
      --client-id-list sts.amazonaws.com >/dev/null
  # Newer repos use the immutable subject "repo:owner@<id>/name@<id>"; ask GitHub for the real prefix.
  prefix=$("$GH" api "repos/$REPO/actions/oidc/customization/sub" -q '.sub_claim_prefix // empty' 2>/dev/null || true)
  prefix="${prefix:-repo:$REPO}"
  echo "OIDC subject: $prefix:ref:refs/heads/main"
  trust="{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"Federated\":\"$provider\"},\"Action\":\"sts:AssumeRoleWithWebIdentity\",\"Condition\":{\"StringEquals\":{\"token.actions.githubusercontent.com:aud\":\"sts.amazonaws.com\",\"token.actions.githubusercontent.com:sub\":\"$prefix:ref:refs/heads/main\"}}}]}"
  if aws iam get-role --role-name "$GHA_ROLE" >/dev/null 2>&1; then
    aws iam update-assume-role-policy --role-name "$GHA_ROLE" --policy-document "$trust"
  else
    aws iam create-role --role-name "$GHA_ROLE" --assume-role-policy-document "$trust" >/dev/null
  fi
  # Least privilege: run commands only on instances tagged App=<name>, and read the results.
  aws iam put-role-policy --role-name "$GHA_ROLE" --policy-name ssm-redeploy --policy-document "{
    \"Version\":\"2012-10-17\",\"Statement\":[
      {\"Effect\":\"Allow\",\"Action\":\"ssm:SendCommand\",\"Resource\":\"arn:aws:ec2:$REGION:$acct:instance/*\",
       \"Condition\":{\"StringEquals\":{\"ssm:resourceTag/App\":\"$NAME\"}}},
      {\"Effect\":\"Allow\",\"Action\":\"ssm:SendCommand\",\"Resource\":\"arn:aws:ssm:$REGION::document/AWS-RunShellScript\"},
      {\"Effect\":\"Allow\",\"Action\":[\"ssm:GetCommandInvocation\",\"ec2:DescribeInstances\"],\"Resource\":\"*\"}]}"
  arn=$(aws iam get-role --role-name "$GHA_ROLE" --query Role.Arn --output text)
  "$GH" variable set AWS_ROLE_ARN --repo "$REPO" --body "$arn"
  "$GH" variable set AWS_REGION --repo "$REPO" --body "$REGION"
  "$GH" variable set APP_NAME --repo "$REPO" --body "$NAME"
  echo "GitHub Actions can redeploy via $GHA_ROLE (OIDC, main only). Prove it with one real push."
}

cmd_destroy() {
  local id sg key
  id=$(instance_id)
  if [ -n "$id" ]; then aws ec2 terminate-instances --instance-ids $id >/dev/null; aws ec2 wait instance-terminated --instance-ids $id; fi
  sg=$(aws ec2 describe-security-groups --filters "Name=group-name,Values=$SG_NAME" --query 'SecurityGroups[0].GroupId' --output text)
  [ "$sg" != "None" ] && aws ec2 delete-security-group --group-id "$sg" || true
  aws iam remove-role-from-instance-profile --instance-profile-name "$PROFILE" --role-name "$ROLE" 2>/dev/null || true
  aws iam delete-instance-profile --instance-profile-name "$PROFILE" 2>/dev/null || true
  aws iam delete-role-policy --role-name "$ROLE" --policy-name read-app-secrets 2>/dev/null || true
  aws iam detach-role-policy --role-name "$ROLE" --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore 2>/dev/null || true
  aws iam delete-role --role-name "$ROLE" 2>/dev/null || true
  aws iam delete-role-policy --role-name "$GHA_ROLE" --policy-name ssm-redeploy 2>/dev/null || true
  aws iam delete-role --role-name "$GHA_ROLE" 2>/dev/null || true
  local p
  for p in $(MSYS_NO_PATHCONV=1 aws ssm get-parameters-by-path --path "/$NAME/" --query 'Parameters[].Name' --output text 2>/dev/null); do
    MSYS_NO_PATHCONV=1 aws ssm delete-parameter --name "$p" 2>/dev/null || true
  done
  echo "Destroyed. (Account-wide GitHub OIDC provider left in place; it is free and may serve other repos.)"
}

case "${1:-}" in
  up) cmd_up ;;
  status) print_url ;;
  deploy) cmd_deploy ;;
  stop) aws ec2 stop-instances --instance-ids $(instance_id) >/dev/null && echo "Stopping. EBS (8 GB) remains." ;;
  start) aws ec2 start-instances --instance-ids $(instance_id) >/dev/null && aws ec2 wait instance-running --instance-ids $(instance_id) && wait_healthy ;;
  ci-setup) cmd_ci_setup ;;
  destroy) cmd_destroy ;;
  *) sed -n '2,19p' "$0"; exit 1 ;;
esac
