# Ping-pong

FastAPI app that responds `pong N` at `/pingpong`, where `N` counts the requests. The counter is stored in a Postgres database, so it survives restarts. `GET /pings` returns the current count for Log output.

Runs in the `exercises` namespace. It is reached through Log output's Ingress, so apply both.

## Configuration

- `PORT`, `POSTGRES_HOST`, `POSTGRES_PORT` are set in `manifests/deployment.yaml`.
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` come from `manifests/postgres-secret.yaml`, shared with the database.

## Database

Postgres 17 runs as a StatefulSet with one replica (`manifests/postgres.yaml`). Its data is stored on a volume created from `volumeClaimTemplates`.

## Deploy

The images are pulled from Docker Hub automatically.

```bash
k3d cluster start
kubectl apply -f manifests/
kubectl apply -f ../log_output/manifests/
kubectl get pods -n exercises
```

## Open in browser

Go to http://localhost:8081/pingpong. The count goes up on every refresh.

## Inspect the database

```bash
kubectl run -n exercises -it --rm --restart=Never --image postgres:17 psql-for-debugging -- psql postgres://postgres:example@postgres-svc:5432/pingpong
```

Then run `SELECT * FROM counter;`.