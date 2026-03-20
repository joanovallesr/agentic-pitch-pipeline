import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
import mlflow
import mlflow.pytorch
from sqlalchemy import create_engine

# 1. Define the PyTorch Neural Network
class PitchOutcomePredictor(nn.Module):
    def __init__(self, input_size, hidden_size, num_classes):
        super(PitchOutcomePredictor, self).__init__()
        self.fc1 = nn.Linear(input_size, hidden_size)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(hidden_size, num_classes)
        
    def forward(self, x):
        out = self.fc1(x)
        out = self.relu(out)
        out = self.fc2(out)
        return out

def load_data_from_db():
    """Pulls pitch data from our SQLite database and preps it for PyTorch."""
    engine = create_engine("sqlite:///pitch_analytics.db")
    query = """
        SELECT inning, balls, strikes, outs, velocity, spin_rate, is_strike 
        FROM pitches 
        WHERE velocity IS NOT NULL AND spin_rate IS NOT NULL
    """
    df = pd.read_sql(query, engine)
    
    if df.empty:
        raise ValueError("No pitch data found in the database. Please run seed_data.py first.")
        
    # Features (X): Inning, Balls, Strikes, Outs, Velocity, Spin Rate
    X = df[['inning', 'balls', 'strikes', 'outs', 'velocity', 'spin_rate']].values
    
    # Target (y): For this simple model, we'll predict if it's a strike (1) or not (0)
    y = df['is_strike'].astype(int).values
    
    return torch.FloatTensor(X), torch.LongTensor(y)

def train_and_log_model():
    print("Loading data from database...")
    X_train, y_train = load_data_from_db()
    
    # Model Hyperparameters
    input_size = 6  # 6 features
    hidden_size = 16
    num_classes = 2 # Strike or Not Strike
    learning_rate = 0.01
    num_epochs = 50

    # Initialize Model, Loss Function, and Optimizer
    model = PitchOutcomePredictor(input_size, hidden_size, num_classes)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    # Set up MLflow tracking
    mlflow.set_experiment("Pitch_Outcome_Prediction")
    
    print("Starting MLflow training run...")
    with mlflow.start_run():
        # Log our hyperparameters
        mlflow.log_param("hidden_size", hidden_size)
        mlflow.log_param("learning_rate", learning_rate)
        mlflow.log_param("num_epochs", num_epochs)

        # Training Loop
        for epoch in range(num_epochs):
            # Forward pass
            outputs = model(X_train)
            loss = criterion(outputs, y_train)
            
            # Backward pass and optimize
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            # Log the loss metric every 10 epochs
            if (epoch+1) % 10 == 0:
                print(f'Epoch [{epoch+1}/{num_epochs}], Loss: {loss.item():.4f}')
                mlflow.log_metric("loss", loss.item(), step=epoch)

        # Save the trained model to MLflow
        mlflow.pytorch.log_model(model, "model")
        print("\nModel trained and saved to MLflow successfully!")
        
        # Output an example prediction using the first pitch in our dataset
        model.eval()
        with torch.no_grad():
            sample_pitch = X_train[0].unsqueeze(0)
            prediction = model(sample_pitch)
            probabilities = torch.softmax(prediction, dim=1)
            strike_prob = probabilities[0][1].item() * 100
            print(f"Sample Prediction - Probability of a Strike for Pitch 1: {strike_prob:.2f}%")

if __name__ == "__main__":
    train_and_log_model()