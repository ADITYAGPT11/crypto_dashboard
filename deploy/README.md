# Deploy on a free server (Oracle Cloud Always Free)

The whole product on one always-on VM: the engine (`backend/Dockerfile`, SQLite in a volume)
and the web page (`deploy/web.Dockerfile`: React build served by Caddy, which proxies
`/api/v1`, gets HTTPS and asks for a password). Why this host: `docs/context/DECISIONS.md`
(2026-12-19 · Free hosting).

```
browser ──HTTPS + password──▶ Caddy :443 ──/api/v1──▶ engine :8000 ──▶ SQLite volume
                                 └── everything else: dist/ (SPA)
```

## What the free VM gives (checked 2026-12-19)

- Ampere A1 (arm64): **2 OCPUs, 12 GB RAM** in total (cut from 4 / 24 on 2026-06-15),
  200 GB block storage, 10 TB egress a month. Free for as long as the account exists.
- Limits: a card is needed to sign up (not charged); A1 capacity is often "out of host
  capacity" in busy regions (retry, or another availability domain); Oracle may reclaim an
  Always Free VM that is idle for 7 days (CPU p95, network and memory all under 20%).
  Upgrading the account to Pay As You Go removes reclamation and still costs nothing while you
  stay inside the free shapes.
- **Region matters:** Binance refuses US IPs (HTTP 451). Pick a home region outside the US,
  e.g. India West (Mumbai), India South (Hyderabad) or Singapore. The home region can't be
  changed later.

## Steps

1. Sign up at https://www.oracle.com/cloud/free/ with a non-US home region.
2. Create an instance: Ubuntu 24.04, shape `VM.Standard.A1.Flex` 2 OCPU / 12 GB, boot volume
   100 GB, add your SSH key. In its VCN's security list, add ingress TCP 80 and 443 (and UDP 443) from `0.0.0.0/0`.
3. SSH in and run `deploy/oracle-setup.sh` (installs Docker, opens the VM firewall, clones the
   repo, creates `.env`). Log out and back in.
4. Edit `~/crypto_dashboard/.env` (template: `deploy/env.prod.example`): `SITE_ADDRESS`
   (`<ip-with-dashes>.sslip.io` gives free HTTPS with no domain), the password hash, and the
   Telegram token if you want alerts.
5. Start:
   ```bash
   cd ~/crypto_dashboard
   docker compose -f docker-compose.yml -f deploy/docker-compose.prod.yml up -d --build
   ```
   Update later with `git pull` and the same command. Logs: `docker compose logs -f`.

The first start downloads two years of candles for the research coins; give it a while.
