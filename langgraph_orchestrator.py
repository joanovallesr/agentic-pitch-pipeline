import os
from typing import TypedDict
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from langgraph.graph import StateGraph, START, END
from langchain_core.prompts import PromptTemplate
from sql_agent import setup_sql_agent

load_dotenv()

# 1. Define the State
# This dictionary gets passed from agent to agent, accumulating data.
class GraphState(TypedDict):
    matchup: str
    sql_context: str
    rag_context: str
    recommendation: str

# 2. Define the Nodes (The Agents)
def data_aggregator_node(state: GraphState):
    print("--- AGENT 1: DATA AGGREGATOR (Querying SQL) ---")
    agent = setup_sql_agent()
    # We ask the SQL agent to translate this plain English request into a query
    query = f"Retrieve the pitch history and stats for this matchup: {state['matchup']}. Focus on velocities, pitch types, and outcomes."
    
    # We turn verbose off here so it doesn't flood the terminal, but it's still thinking!
    agent.verbose = False 
    result = agent.invoke({"input": query})
    
    return {"sql_context": result["output"]}

def rag_analyst_node(state: GraphState):
    print("--- AGENT 2: RAG ANALYST (Querying Pinecone) ---")
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vector_store = PineconeVectorStore(index_name="pitch-scouting-reports", embedding=embeddings)
    
    # Retrieve the top 2 most relevant scouting paragraphs based on the matchup
    docs = vector_store.similarity_search(state["matchup"], k=2)
    rag_text = "\n".join([doc.page_content for doc in docs])
    
    return {"rag_context": rag_text}

def betting_strategist_node(state: GraphState):
    print("--- AGENT 3: BETTING STRATEGIST (Formulating Recommendation) ---")
    # Using GPT-4o for high-level reasoning
    llm = ChatOpenAI(model="gpt-4o", temperature=0.2)
    
    prompt = PromptTemplate(
        template="""You are an elite sports betting quantitative analyst. 
        Analyze the following data for the matchup: {matchup}.
        
        Historical Database Stats (Hard Numbers):
        {sql_context}
        
        Unstructured Scouting Reports (Qualitative Context):
        {rag_context}
        
        Based on this combined intelligence, provide a specific +EV (Expected Value) prop bet recommendation (e.g., Pitcher Strikeouts over/under, pitch velocity over/under, or batter outcome). 
        Explain your reasoning clearly, citing both the database stats and the scouting reports.
        
        Recommendation:""",
        input_variables=["matchup", "sql_context", "rag_context"]
    )
    
    chain = prompt | llm
    response = chain.invoke({
        "matchup": state["matchup"],
        "sql_context": state["sql_context"],
        "rag_context": state["rag_context"]
    })
    
    return {"recommendation": response.content}

# 3. Build the LangGraph Workflow
def build_agentic_pipeline():
    workflow = StateGraph(GraphState)
    
    # Add nodes to the graph
    workflow.add_node("data_aggregator", data_aggregator_node)
    workflow.add_node("rag_analyst", rag_analyst_node)
    workflow.add_node("betting_strategist", betting_strategist_node)
    
    # Define the sequential flow
    workflow.add_edge(START, "data_aggregator")
    workflow.add_edge("data_aggregator", "rag_analyst")
    workflow.add_edge("rag_analyst", "betting_strategist")
    workflow.add_edge("betting_strategist", END)
    
    # Compile compiles the graph into a runnable LangChain Runnable
    return workflow.compile()

if __name__ == "__main__":
    # Ensure API keys are present
    if not os.getenv("OPENAI_API_KEY") or not os.getenv("PINECONE_API_KEY"):
        print("ERROR: Missing API Keys in .env")
        exit()

    pipeline = build_agentic_pipeline()
    matchup_query = "Jacob deGrom vs Shohei Ohtani"
    
    print(f"Starting Agentic Pipeline for: {matchup_query}\n")
    
    # Run the state graph
    final_state = pipeline.invoke({"matchup": matchup_query})
    
    print("\n" + "="*60)
    print("FINAL BETTING STRATEGY RECOMMENDATION")
    print("="*60)
    print(final_state["recommendation"])