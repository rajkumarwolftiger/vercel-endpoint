# api/index.py
import pandas as pd
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List

# --- Embedded Data from q-vercel-latency.json ---
# The data is embedded directly to avoid relying on Vercel's file system access.
TELEMETRY_DATA = [
  {"region": "apac", "service": "checkout", "latency_ms": 184.74, "uptime_pct": 97.237, "timestamp": 20250301},
  {"region": "apac", "service": "analytics", "latency_ms": 105.59, "uptime_pct": 98.478, "timestamp": 20250302},
  {"region": "apac", "service": "support", "latency_ms": 224.13, "uptime_pct": 97.777, "timestamp": 20250303},
  {"region": "apac", "service": "catalog", "latency_ms": 144.59, "uptime_pct": 98.716, "timestamp": 20250304},
  {"region": "apac", "service": "analytics", "latency_ms": 175.05, "uptime_pct": 98.475, "timestamp": 20250305},
  {"region": "apac", "service": "analytics", "latency_ms": 217.97, "uptime_pct": 97.192, "timestamp": 20250306},
  {"region": "apac", "service": "payments", "latency_ms": 146.93, "uptime_pct": 97.565, "timestamp": 20250307},
  {"region": "apac", "service": "catalog", "latency_ms": 189.7, "uptime_pct": 98.226, "timestamp": 20250308},
  {"region": "apac", "service": "support", "latency_ms": 187.14, "uptime_pct": 99.266, "timestamp": 20250309},
  {"region": "apac", "service": "checkout", "latency_ms": 231.67, "uptime_pct": 99.102, "timestamp": 20250310},
  {"region": "apac", "service": "checkout", "latency_ms": 107.44, "uptime_pct": 98.524, "timestamp": 20250311},
  {"region": "apac", "service": "catalog", "latency_ms": 198.09, "uptime_pct": 98.185, "timestamp": 20250312},
  {"region": "emea", "service": "payments", "latency_ms": 107.8, "uptime_pct": 98.173, "timestamp": 20250301},
  {"region": "emea", "service": "recommendations", "latency_ms": 223.96, "uptime_pct": 97.623, "timestamp": 20250302},
  {"region": "emea", "service": "checkout", "latency_ms": 136.55, "uptime_pct": 99.249, "timestamp": 20250303},
  {"region": "emea", "service": "analytics", "latency_ms": 116.38, "uptime_pct": 98.413, "timestamp": 20250304},
  {"region": "emea", "service": "recommendations", "latency_ms": 153.59, "uptime_pct": 98.491, "timestamp": 20250305},
  {"region": "emea", "service": "checkout", "latency_ms": 160.04, "uptime_pct": 98.907, "timestamp": 20250306},
  {"region": "emea", "service": "payments", "latency_ms": 177.7, "uptime_pct": 98.03, "timestamp": 20250307},
  {"region": "emea", "service": "recommendations", "latency_ms": 138.01, "uptime_pct": 98.695, "timestamp": 20250308},
  {"region": "emea", "service": "recommendations", "latency_ms": 147.4, "uptime_pct": 98.487, "timestamp": 20250309},
  {"region": "emea", "service": "checkout", "latency_ms": 218.41, "uptime_pct": 98.775, "timestamp": 20250310},
  {"region": "emea", "service": "payments", "latency_ms": 193.85, "uptime_pct": 97.916, "timestamp": 20250311},
  {"region": "emea", "service": "checkout", "latency_ms": 122.8, "uptime_pct": 98.659, "timestamp": 20250312},
  {"region": "amer", "service": "catalog", "latency_ms": 223.9, "uptime_pct": 98.066, "timestamp": 20250301},
  {"region": "amer", "service": "catalog", "latency_ms": 134.28, "uptime_pct": 98.635, "timestamp": 20250302},
  {"region": "amer", "service": "support", "latency_ms": 134.54, "uptime_pct": 97.861, "timestamp": 20250303},
  {"region": "amer", "service": "recommendations", "latency_ms": 216.36, "uptime_pct": 98.921, "timestamp": 20250304},
  {"region": "amer", "service": "catalog", "latency_ms": 229.97, "uptime_pct": 98.041, "timestamp": 20250305},
  {"region": "amer", "service": "checkout", "latency_ms": 158.95, "uptime_pct": 98.465, "timestamp": 20250306},
  {"region": "amer", "service": "catalog", "latency_ms": 185.75, "uptime_pct": 97.837, "timestamp": 20250307},
  {"region": "amer", "service": "recommendations", "latency_ms": 122.52, "uptime_pct": 97.973, "timestamp": 20250308},
  {"region": "amer", "service": "support", "latency_ms": 157.45, "uptime_pct": 97.398, "timestamp": 20250309},
  {"region": "amer", "service": "analytics", "latency_ms": 221.51, "uptime_pct": 98.138, "timestamp": 20250310},
  {"region": "amer", "service": "catalog", "latency_ms": 148.8, "uptime_pct": 97.838, "timestamp": 20250311},
  {"region": "amer", "service": "payments", "latency_ms": 135.76, "uptime_pct": 99.429, "timestamp": 20250312}
]

# Create DataFrame once at startup
DF = pd.DataFrame(TELEMETRY_DATA)

app = FastAPI()

# Enable CORS for POST from any origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_methods=["POST"], # Only allowing POST as required
    allow_headers=["*"],
)

# Pydantic model for request body validation
class MetricsRequest(BaseModel):
    regions: List[str] = Field(..., description="List of regions to filter metrics by (e.g., ['emea', 'apac']).")
    threshold_ms: float = Field(..., description="Latency threshold in milliseconds (e.g., 180).")


@app.post("/metrics")
async def get_metrics(request: MetricsRequest):
    """
    Accepts regions and a threshold to calculate per-region metrics.
    """
    regions = [r.lower() for r in request.regions]
    threshold = request.threshold_ms

    # 1. Filter the DataFrame by the requested regions
    filtered_df = DF[DF['region'].str.lower().isin(regions)]
    
    if filtered_df.empty:
        return {"error": "No data found for the specified regions."}

    # 2. Group and aggregate metrics
    grouped_metrics = filtered_df.groupby('region').agg(
        avg_latency=('latency_ms', 'mean'),
        p95_latency=('latency_ms', lambda x: x.quantile(0.95)),
        avg_uptime=('uptime_pct', 'mean'),
        # Calculate breaches: count where latency is above the threshold
        breaches=('latency_ms', lambda x: (x > threshold).sum())
    ).reset_index()

    # 3. Format the results as a list of dictionaries
    results = grouped_metrics.apply(
        lambda row: {
            "region": row['region'].upper(),
            "avg_latency": round(row['avg_latency'], 2),
            "p95_latency": round(row['p95_latency'], 2),
            "avg_uptime": round(row['avg_uptime'], 3),
            "breaches": int(row['breaches'])
        }, axis=1
    ).tolist()

    return results

@app.get("/")
def read_root():
    return {"message": "POST to /metrics with your region and threshold."}
