## Run with Docker Compose

Start one balancer, three workers, and one load generator:

```powershell
docker compose up --build
```

Service URLs:

- Balancer API: http://127.0.0.1:8000/docs
- Generator API: http://127.0.0.1:8200/docs

Workers are internal compose services and register themselves in the balancer:

- `worker-1`: weight `1`, cost rate `1.0`
- `worker-2`: weight `2`, cost rate `1.2`
- `worker-3`: weight `1`, cost rate `0.8`

Generate one request through the generator:

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8200/traffic/once `
  -ContentType application/json `
  -Body '{"profile":"mixed"}'
```

Start background traffic:

```powershell
Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8200/traffic/start `
  -ContentType application/json `
  -Body '{"profile":"mixed","rate_per_second":5,"total_requests":100}'
```

Check stats:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/stats
Invoke-RestMethod http://127.0.0.1:8200/stats
```

Stop services:

```powershell
docker compose down
```
