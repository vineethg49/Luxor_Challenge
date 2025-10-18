# I used Kopf to make my own Kubernetes operator
# I made it react whenever I create or update a PeerNetwork object

import kopf
import yaml
import os

# I wrote a YAML deployment template
TEMPLATE_DEPLOYMENT = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {name}-deployment
spec:
  replicas: {replicas}
  selector:
    matchLabels:
      app: {name}
  template:
    metadata:
      labels:
        app: {name}
    spec:
      containers:
      - name: http-server
        image: simulated-peering-server:latest
        imagePullPolicy: IfNotPresent
        env:
        - name: PING_INTERVAL
          value: "{ping_interval}"
        - name: CONFIG_PATH
          value: "/config/config.json"
        volumeMounts:
        - name: config
          mountPath: /config
      volumes:
      - name: config
        configMap:
          name: {name}-config
"""

# I wrote a handler that runs when my CRD is created
@kopf.on.create('example.com', 'v1', 'peernetworks')
def create_fn(spec, name, namespace, **kwargs):
    replicas = spec.get('replicas', 1)
    ping_interval = spec.get('pingInterval', 30)

    # I made a ConfigMap to hold peer info
    peers = [f"{name}-{i}.{name}-svc:8000" for i in range(replicas)]
    config = {"peers": peers}
    config_yaml = yaml.dump(config)

    # I created ConfigMap YAML and applied it
    os.system(f"kubectl delete configmap {name}-config -n {namespace} --ignore-not-found")
    os.system(f"kubectl create configmap {name}-config --from-literal=config.json='{config_yaml}' -n {namespace}")

    # I created a headless service for pod DNS resolution
    service_yaml = f"""
apiVersion: v1
kind: Service
metadata:
  name: {name}-svc
spec:
  clusterIP: None
  selector:
    app: {name}
  ports:
  - port: 8000
    targetPort: 8000
"""
    os.system(f"echo \"{service_yaml}\" | kubectl apply -n {namespace} -f -")

    # I created the deployment from my template
    deployment_yaml = TEMPLATE_DEPLOYMENT.format(name=name, replicas=replicas, ping_interval=ping_interval)
    os.system(f"echo \"{deployment_yaml}\" | kubectl apply -n {namespace} -f -")

    return {"message": f"I created deployment and service for {name}"}


# I made a handler that runs when my CRD is updated (for scaling)
@kopf.on.update('example.com', 'v1', 'peernetworks')
def update_fn(spec, name, namespace, **kwargs):
    replicas = spec.get('replicas', 1)
    ping_interval = spec.get('pingInterval', 30)
    print(f"I detected an update for {name}: replicas={replicas}, pingInterval={ping_interval}")

    # I reused the same creation logic
    create_fn(spec, name, namespace, **kwargs)
