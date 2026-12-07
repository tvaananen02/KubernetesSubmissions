# The Project (under work)

Todo application made of two services, running in the `project` namespace.

## todo-app

FastAPI server that renders the todo page at `/`. It shows an image from Lorem Picsum, cached on a persistent volume for 10 minutes, and a form for adding todos. The todos are fetched from and sent to todo-backend.

## todo-backend

FastAPI service with `GET /todos` and `POST /todos`. Todos are kept in memory. Only reachable inside the cluster.

## Deploy

The images are pulled from Docker Hub automatically. Run from the repository root:

```bash
k3d cluster start
docker exec k3d-k3s-default-agent-0 mkdir -p /tmp/kube
kubectl apply -f namespaces/project.yaml
kubectl apply -f volumes/
kubectl apply -f the_project/todo-backend/manifests/
kubectl apply -f the_project/todo-app/manifests/deployment.yaml
kubectl apply -f the_project/todo-app/manifests/service.yaml
kubectl get pods -n project
```

## Open in browser

```bash
kubectl port-forward -n project svc/the-project-svc 8000:2345
```

Then go to http://localhost:8000.

The todo-app Ingress uses path `/`, the same as Log output's, so it is not applied for now.