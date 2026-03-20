from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, ForeignKey, Date
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# Base class for our table models
Base = declarative_base()

class Player(Base):
    __tablename__ = 'players'
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    position = Column(String)
    throws = Column(String) # 'R' or 'L'
    bats = Column(String)   # 'R', 'L', or 'S'
    
    # Relationships
    pitches_thrown = relationship("Pitch", foreign_keys="[Pitch.pitcher_id]", back_populates="pitcher")
    pitches_faced = relationship("Pitch", foreign_keys="[Pitch.batter_id]", back_populates="batter")

class Game(Base):
    __tablename__ = 'games'
    
    id = Column(Integer, primary_key=True)
    date = Column(Date, nullable=False)
    home_team = Column(String, nullable=False)
    away_team = Column(String, nullable=False)
    stadium = Column(String)
    weather_condition = Column(String) # e.g., 'Dome', 'Sunny', 'Rain'
    
    # Relationships
    pitches = relationship("Pitch", back_populates="game")

class Pitch(Base):
    __tablename__ = 'pitches'
    
    id = Column(Integer, primary_key=True)
    game_id = Column(Integer, ForeignKey('games.id'), nullable=False)
    pitcher_id = Column(Integer, ForeignKey('players.id'), nullable=False)
    batter_id = Column(Integer, ForeignKey('players.id'), nullable=False)
    
    # Game Context
    inning = Column(Integer, nullable=False)
    balls = Column(Integer, nullable=False)
    strikes = Column(Integer, nullable=False)
    outs = Column(Integer, nullable=False)
    
    # Pitch Metrics
    pitch_type = Column(String) # e.g., 'FF' (Four-seam), 'SL' (Slider)
    velocity = Column(Float)
    spin_rate = Column(Float)
    
    # Outcome
    is_strike = Column(Boolean)
    is_in_play = Column(Boolean)
    event_result = Column(String) # e.g., 'Strikeout', 'Home Run', 'Groundout'

    # Relationships
    game = relationship("Game", back_populates="pitches")
    pitcher = relationship("Player", foreign_keys=[pitcher_id], back_populates="pitches_thrown")
    batter = relationship("Player", foreign_keys=[batter_id], back_populates="pitches_faced")

# --- Setup Engine and Session ---
# For rapid prototyping, we can use a local SQLite file.
# We will upgrade this to PostgreSQL when we move to Docker.
DATABASE_URL = "sqlite:///pitch_analytics.db"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)

def init_db():
    """Creates all tables in the database."""
    Base.metadata.create_all(engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    init_db()