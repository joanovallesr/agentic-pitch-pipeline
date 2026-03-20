import os
import time
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore

# Load environment variables
load_dotenv()

def setup_and_seed_pinecone():
    # 1. Initialize Pinecone and OpenAI Credentials
    pinecone_api_key = os.getenv("PINECONE_API_KEY")
    if not pinecone_api_key:
        print("ERROR: Please set your PINECONE_API_KEY in your .env file.")
        return

    pc = Pinecone(api_key=pinecone_api_key)
    index_name = "pitch-scouting-reports"

    # 2. Create the Index (if it doesn't exist)
    # We use dimension=1536 because that is the standard output size for OpenAI's embedding model
    if index_name not in pc.list_indexes().names():
        print(f"Creating Pinecone index '{index_name}'... (This takes about 30 seconds)")
        pc.create_index(
            name=index_name,
            dimension=1536,
            metric="cosine",
            spec=ServerlessSpec(
                cloud="aws",
                region="us-east-1"
            )
        )
        # Wait a moment for the index to be fully initialized on Pinecone's servers
        while not pc.describe_index(index_name).status['ready']:
            time.sleep(1)

    print(f"Index '{index_name}' is ready!")

    # 3. Create Mock Unstructured Scouting Reports
    # These represent the qualitative context our RAG agent will read.
    scouting_reports = [
        Document(
            page_content="Jacob deGrom's four-seam fastball is his primary weapon early in the count. He consistently targets the upper third of the strike zone, averaging around 99 mph. When pitching indoors or in dome environments, his velocity tends to tick up slightly.",
            metadata={"pitcher": "Jacob deGrom", "type": "velocity_analysis"}
        ),
        Document(
            page_content="Shohei Ohtani is notoriously dangerous against high fastballs, often pulling them for power. However, he has shown a slight vulnerability to tight sliders down and away from right-handed pitchers, especially when behind in the count (0-1 or 0-2).",
            metadata={"batter": "Shohei Ohtani", "type": "weakness_analysis"}
        ),
        Document(
            page_content="When facing elite power hitters like Ohtani, deGrom often alters his traditional sequence. Instead of relying solely on the fastball, he mixes in his 91 mph slider early to disrupt timing, setting up the high heat as a put-away pitch.",
            metadata={"matchup": "deGrom vs Ohtani", "type": "gameplan_strategy"}
        )
    ]

    # 4. Embed and Upload to Pinecone
    print("Embedding scouting reports and uploading to Pinecone...")
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    
    # This automatically converts the text to vectors and pushes them to your Pinecone index
    vector_store = PineconeVectorStore.from_documents(
        documents=scouting_reports,
        embedding=embeddings,
        index_name=index_name
    )
    
    print("Successfully seeded unstructured data into Pinecone!")

if __name__ == "__main__":
    setup_and_seed_pinecone()