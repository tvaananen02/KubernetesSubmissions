# The Project (under work)

Todo application made of two services, a database and an hourly reminder job, running in the `project` namespace.

## todo-app

FastAPI server that renders the todo page at `/`. It shows an image from Lorem Picsum, cached on a persistent volume for 10 minutes, and a form for adding todos. The todos are fetched from and sent to todo-backend.

Configuration comes from the ConfigMap in `todo-app/manifests/configmap.yaml`.

## todo-backend

FastAPI service with `GET /todos` and `POST /todos`. Todos are saved in a Postgres database. Only reachable inside the cluster.

Configuration comes from the ConfigMap in `todo-backend/manifests/configmap.yaml` (port and database address) and the Secret in `todo-backend/manifests/postgres-secret.yaml` (database credentials).

## Database

Postgres 17 runs as a StatefulSet with one replica (`todo-backend/manifests/postgres.yaml`). Its data is stored on a volume created from `volumeClaimTemplates`, so the todos survive restarts.

## todo-reminder

CronJob (`todo-reminder/manifests/cronjob.yaml`) that runs `reminder.py` every hour, at minute 0 UTC. It asks Wikipedia's `Special:Random` for a random article, reads the article's URL from the redirect's `Location` header, and creates a todo `Read <URL>` through todo-backend.

## Deploy

The images are pulled from Docker Hub automatically. Run from the repository root:

```bash
k3d cluster start
docker exec k3d-k3s-default-agent-0 mkdir -p /tmp/kube
kubectl apply -f namespaces/project.yaml
kubectl apply -f volumes/
kubectl apply -f the_project/todo-backend/manifests/
kubectl apply -f the_project/todo-app/manifests/configmap.yaml
kubectl apply -f the_project/todo-app/manifests/deployment.yaml
kubectl apply -f the_project/todo-app/manifests/service.yaml
kubectl apply -f the_project/todo-reminder/manifests/
kubectl get pods -n project
```

## Open in browser

```bash
kubectl port-forward -n project svc/the-project-svc 8000:2345
```

Then go to http://localhost:8000.

The todo-app Ingress uses path `/`, the same as Log output's, so it is not applied for now.

## Inspect the database

```bash
kubectl run -n project -it --rm --restart=Never --image postgres:17 psql-for-debugging -- psql postgres://postgres:example@todo-postgres-svc:5432/todos
```

Then run `SELECT * FROM todos;`.

## Run the reminder now

To create a reminder without waiting for the next hour:

```bash
kubectl create job --from=cronjob/todo-reminder todo-reminder-test -n project
kubectl logs -n project job/todo-reminder-test
kubectl delete job todo-reminder-test -n project
```