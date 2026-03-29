import psutil
import requests
import time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Endpoints for our hermes-agent nodes
MAC_STUDIO_URL = "http://localhost:8000/api/v1/workload"
DGX_CLUSTER_URL = "http://localhost:8001/api/v1/workload"

# Migration Thresholds
CPU_THRESHOLD = 85.0
MEMORY_THRESHOLD = 90.0

def get_local_metrics():
    """Retrieve CPU and Memory usage from the local Mac Studio."""
    cpu = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory().percent
    return cpu, memory

def migrate_workload(payload: dict):
    """Seamlessly migrate agent workload to the colocated DGX cluster."""
    logging.info("Threshold reached! Migrating workload to colocated DGX cluster.")
    try:
        response = requests.post(DGX_CLUSTER_URL, json=payload, timeout=5)
        response.raise_for_status()
        logging.info("Successfully migrated workload.")
        return response.json()
    except requests.exceptions.RequestException as e:
        logging.error(f"Failed to migrate workload to DGX: {e}")
        return None

def route_request(payload: dict):
    """Dynamic routing logic monitoring compute metrics."""
    cpu, memory = get_local_metrics()
    logging.info(f"Local Metrics -> CPU: {cpu}%, Memory: {memory}%")
    
    if cpu > CPU_THRESHOLD or memory > MEMORY_THRESHOLD:
        return migrate_workload(payload)
    else:
        logging.info("Routing workload to local Mac Studio.")
        try:
            response = requests.post(MAC_STUDIO_URL, json=payload, timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logging.error(f"Failed to route local workload: {e}")
            logging.info("Fallback: Attempting to route to DGX cluster.")
            return migrate_workload(payload)

if __name__ == "__main__":
    logging.info("Starting Praxis Agent Load Balancer...")
    # Simulation loop
    try:
        while True:
            sample_task = {
                "task_id": f"agent_job_{int(time.time())}",
                "agent_definition": "hermes-research",
                "priority": "high",
                "context": {"autonomous": True}
            }
            route_request(sample_task)
            time.sleep(10)
    except KeyboardInterrupt:
        logging.info("Load balancer stopped by user.")
