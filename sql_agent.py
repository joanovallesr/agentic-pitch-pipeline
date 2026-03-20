import os
from dotenv import load_dotenv
from langchain_community.utilities import SQLDatabase
from langchain_openai import ChatOpenAI
from langchain_community.agent_toolkits import create_sql_agent

# Load environment variables (Make sure you have a .env file with OPENAI_API_KEY)
load_dotenv()

def setup_sql_agent():
    # 1. Connect LangChain to our local SQLite database
    db = SQLDatabase.from_uri("sqlite:///pitch_analytics.db")
    
    # 2. Initialize the LLM
    # We use temperature=0 because we want factual SQL generation, not creativity
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    
    # 3. Create the specialized SQL Agent
    # This agent automatically gets tools to inspect the schema and run queries
    agent_executor = create_sql_agent(
        llm=llm, 
        db=db, 
        agent_type="openai-tools", 
        verbose=True # Set to True so you can watch the agent "think" and write SQL
    )
    
    return agent_executor

if __name__ == "__main__":
    # Ensure you have your API key set in your environment or a .env file
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: Please set your OPENAI_API_KEY in a .env file.")
        exit()

    agent = setup_sql_agent()
    
    print("--- Testing the Data Aggregator Agent ---\n")
    
    # Test 1: Basic Schema Understanding
    query_1 = "Who is the pitcher in the database and what hand do they throw with?"
    print(f"Question: {query_1}")
    agent.invoke({"input": query_1})
    print("\n" + "="*50 + "\n")
    
    # Test 2: Complex Join and Calculation
    query_2 = "What was the velocity of the fastest pitch thrown to Shohei Ohtani, and what type of pitch was it?"
    print(f"Question: {query_2}")
    agent.invoke({"input": query_2})