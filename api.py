import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langgraph_orchestrator import build_agentic_pipeline

# 1. Initialize the FastAPI app
app = FastAPI(
    title="Agentic Pitch Pipeline API",
    description="A multi-agent AI system for real-time sports betting analytics.",
    version="1.0.0"
)

# 2. Define the expected incoming request format using Pydantic
class MatchupRequest(BaseModel):
    matchup: str

# 3. Define the response format
class RecommendationResponse(BaseModel):
    matchup: str
    recommendation: str

# 4. Initialize the LangGraph pipeline once when the server starts
try:
    pipeline = build_agentic_pipeline()
    print("LangGraph Pipeline initialized successfully.")
except Exception as e:
    print(f"Error initializing pipeline: {e}")
    pipeline = None

# 5. Create the API Endpoint
@app.post("/analyze", response_model=RecommendationResponse)
async def analyze_matchup(request: MatchupRequest):
    if not pipeline:
         raise HTTPException(status_code=500, detail="AI Pipeline is not initialized. Check API keys.")
    
    if not request.matchup:
        raise HTTPException(status_code=400, detail="Please provide a valid matchup (e.g., 'Jacob deGrom vs Shohei Ohtani').")

    try:
        # Trigger the LangGraph multi-agent workflow
        print(f"Received API request to analyze: {request.matchup}")
        final_state = pipeline.invoke({"matchup": request.matchup})
        
        # Return the structured JSON response
        return RecommendationResponse(
            matchup=request.matchup,
            recommendation=final_state["recommendation"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred during agent execution: {str(e)}")

# Add a simple health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "pipeline_loaded": pipeline is not None}