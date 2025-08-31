# Flask ToDo API on Docker + Kubernetes (Minikube)

A compact DevOps mini-project showcasing a Flask REST API, Docker image, and Kubernetes deployment with probes and persistent storage.

## Features
- CRUD endpoints: `/todos`, `/todos/<id>`
- Health endpoints: `/healthz` (liveness) and `/readyz` (readiness)
- SQLite persistence via PVC (Kubernetes)
- Dockerized with non-root user and Gunicorn
- Pytest suite for CRUD flow
- Makefile for one-liners

## Repo Layout
