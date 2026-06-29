import time
import uuid
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

app = FastAPI()

# ---------------------------------------------------------
# MIDDLEWARE
# Note: In FastAPI, the LAST middleware added becomes the 
# OUTERMOST layer. We add the Custom Headers middleware 
# last so it wraps the CORS middleware and successfully 
# applies headers to preflight OPTIONS requests.
# ---------------------------------------------------------

class CustomHeaderMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        request_id = str(uuid.uuid4())
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = f"{process_time:.6f}"
        
        return response

# Inner Middleware: Handles CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://dash-pp0nws.example.com"],
    allow_credentials=True,
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["*"],
)

# Outer Middleware: Injects Headers (Added last)
app.add_middleware(CustomHeaderMiddleware)

# ---------------------------------------------------------
# ROUTE
# ---------------------------------------------------------

@app.get("/stats")
async def get_stats(values: str = Query(...)):
    try:
        # Parse the comma-separated string into a list of integers
        nums = [int(v.strip()) for v in values.split(",") if v.strip()]
    except ValueError:
        raise HTTPException(status_code=400, detail="Values must be comma-separated integers.")
    
    if not nums:
        raise HTTPException(status_code=400, detail="No valid numbers provided.")

    count_val = len(nums)
    sum_val = sum(nums)
    
    return {
        "email": "YOUR_EMAIL_HERE@example.com",  # <-- UPDATE THIS EXACTLY AS REQUESTED
        "count": count_val,
        "sum": sum_val,
        "min": min(nums),
        "max": max(nums),
        "mean": sum_val / count_val
    }
