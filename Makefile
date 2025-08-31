APP=todo-api
TAG=1.0.0
NS=todo

.PHONY: help build run test minikube-build k8s-apply k8s-delete service-url logs

help:
	@echo "Useful targets: build | run | test | minikube-build | k8s-apply | k8s-delete | service-url | logs"

build:
	docker build -t $(APP):$(TAG) .

run:
	docker run --rm -p 8080:8080 -e DATABASE_URL=sqlite:////tmp/todo.db $(APP):$(TAG)

test:
	pytest -q

minikube-build:
	# Build inside Minikube's Docker daemon so imagePullPolicy=IfNotPresent works
	eval $$(minikube docker-env); docker build -t $(APP):$(TAG) .

k8s-apply:
	kubectl apply -f k8s/namespace.yaml
	kubectl -n $(NS) apply -f k8s/configmap.yaml -f k8s/pvc.yaml -f k8s/deployment.yaml -f k8s/service.yaml

k8s-delete:
	kubectl -n $(NS) delete -f k8s/deployment.yaml -f k8s/service.yaml -f k8s/pvc.yaml -f k8s/configmap.yaml || true
	kubectl delete -f k8s/namespace.yaml || true

service-url:
	minikube service -n $(NS) todo-api --url

logs:
	kubectl -n $(NS) logs -l app=todo-api -f --tail=100
