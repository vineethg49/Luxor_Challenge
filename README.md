#Simulated Peering Challenge – Run Instructions

## Step 1: Environment Setup

I installed the following:
```bash
pip install fastapi uvicorn httpx kopf
```

I made sure **Docker Desktop** is running and **Kubernetes** is enabled.

---

## ⚙️ Step 2: Running HTTP Server Locally

I went into the server folder:
```bash
cd server
```

I started three servers on different ports in three separate terminals:
```bash
set PORT=8000
python -m uvicorn app:app --port %PORT%

set PORT=8001
python -m uvicorn app:app --port %PORT%

set PORT=8002
python -m uvicorn app:app --port %PORT%
```

---

## Step 3: Building and Running Docker Image

I built my Docker image:
```bash
docker build -t simulated-peering-server .
```

I tested it locally:
```bash
docker run -p 8000:8000 simulated-peering-server
```

---

## Step 4: Deploying to Kubernetes

I went into the operator folder:
```bash
cd operator
```

I applied my CRD:
```bash
kubectl apply -f crd.yaml
```

I started my operator:
```bash
kopf run main.py --namespace default
```

Then I applied my custom resource:
```bash
kubectl apply -f peernetwork.yaml
```

---

## Step 5: Checking Pods and Logs

I checked all resources:
```bash
kubectl get all
```

I viewed the logs to confirm communication:
```bash
kubectl logs -f <pod_name>
```

---

## Step 6: Scaling Pods

To scale, I edited my CRD:
```bash
kubectl edit peernetwork my-network
```

I changed:
```yaml
replicas: 5
```

---

## Step 7: Cleaning Up

When finished, I removed everything:
```bash
kubectl delete peernetwork my-network
kubectl delete crd peernetworks.example.com
```

---

 That’s it — this is exactly what I run step-by-step to make the entire simulated peering setup work on my local Windows system.
