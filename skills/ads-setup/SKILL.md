---
name: ads-setup
description: Google Ads API setup and authentication. Install dependencies, generate refresh tokens, configure google-ads.yaml, and verify account access.
---

# Google Ads Setup

## When To Use

- First-time setup
- `RefreshError` or `invalid_grant`
- Switching Google Ads accounts
- Verifying that API credentials can access a customer account

## Steps

### 1. Install Dependencies

```bash
python3 -m pip install -r .agents/skills/google-ads/requirements.txt
```

### 2. Create `google-ads.yaml`

Create a private `google-ads.yaml` outside the public repository, or place it in the skill directory where `.gitignore` excludes it:

```yaml
developer_token: "YOUR_DEVELOPER_TOKEN"
client_id: "YOUR_OAUTH_CLIENT_ID"
client_secret: "YOUR_OAUTH_CLIENT_SECRET"
refresh_token: "YOUR_REFRESH_TOKEN"
login_customer_id: "OPTIONAL_MANAGER_ACCOUNT_ID"
use_proto_plus: True
```

Point the skill to it:

```bash
export GOOGLE_ADS_CONFIG="/absolute/path/to/google-ads.yaml"
export GOOGLE_ADS_CUSTOMER_ID="YOUR_CUSTOMER_ID"
```

### 3. Generate A Refresh Token

Use a Google OAuth client secret JSON from your own Google Cloud project:

```bash
python3 .agents/skills/google-ads/scripts/authenticate.py \
  --client_secrets_path "/absolute/path/to/client_secret.json"
```

Copy the printed refresh token into your private `google-ads.yaml`.

### 4. Verify Access

```bash
python3 .agents/skills/google-ads/scripts/list_accounts.py
```

Successful output looks like:

```text
Accessible customer resource names:
  customers/YOUR_CUSTOMER_ID
```

### 5. OAuth App Status

If your refresh token expires frequently, check the Google Cloud OAuth consent screen and publish the app if appropriate for your use case.

## Security

Never commit `google-ads.yaml`, OAuth client secret JSON files, refresh tokens, exported account data, or confidential product profiles.
