import math
import pandas as pd
from datetime import datetime
from pybaseball import statcast, playerid_reverse_lookup
from database import SessionLocal, Player, Game, Pitch

def fetch_real_mlb_data():
    session = SessionLocal()

    # 1. Clear existing mock data
    print("Clearing old mock data...")
    session.query(Pitch).delete()
    session.query(Game).delete()
    session.query(Player).delete()
    session.commit()

    # 2. Extract: Fetch 1 day of real Statcast data (e.g., May 1, 2025)
    # Note: We use a single day for rapid local testing. You can expand this later.
    print("Downloading live Statcast data from pybaseball... (This may take a minute)")
    df = statcast(start_dt="2025-05-01", end_dt="2025-05-01")
    
    if df.empty:
        print("No data found for this date range.")
        return

    # 3. Transform & Load: Process Players
    print("Extracting and resolving player IDs...")
    # Statcast gives us batter and pitcher MLBAM IDs. We need their real names.
    unique_player_ids = list(set(df['pitcher'].dropna().tolist() + df['batter'].dropna().tolist()))
    
    # Use pybaseball's reverse lookup to get player names
    player_names_df = playerid_reverse_lookup(unique_player_ids, key_type='mlbam')
    
    # Create a lookup dictionary: {mlbam_id: "First Last"}
    player_dict = {}
    for _, row in player_names_df.iterrows():
        name = f"{row['name_first']} {row['name_last']}".title()
        player_dict[row['key_mlbam']] = name

    # Insert Players into the database
    db_players = {}
    for mlbam_id, name in player_dict.items():
        player = Player(id=int(mlbam_id), name=name, position="Unknown")
        session.add(player)
        db_players[mlbam_id] = player
    session.commit()

    # 4. Transform & Load: Process Games
    print("Processing games and pitches...")
    unique_games = df['game_pk'].dropna().unique()
    
    for game_pk in unique_games:
        game_df = df[df['game_pk'] == game_pk]
        first_pitch = game_df.iloc[0]
        
        # Create the Game record
        game_date = pd.to_datetime(first_pitch['game_date']).date()
        game = Game(
            id=int(game_pk),
            date=game_date,
            home_team=first_pitch['home_team'],
            away_team=first_pitch['away_team'],
            stadium="MLB Stadium", 
            weather_condition="Unknown"
        )
        session.merge(game) # Merge avoids duplicate primary key errors

    session.commit()

    # 5. Transform & Load: Process Pitches
    pitches_to_insert = []
    for _, row in df.iterrows():
        # Skip rows missing crucial data like velocity or player IDs
        if pd.isna(row['release_speed']) or pd.isna(row['pitcher']) or pd.isna(row['batter']):
            continue
            
        # Determine if it was a strike based on the Statcast 'type' column ('S' = strike)
        is_strike = True if row['type'] == 'S' else False
        is_in_play = True if row['type'] == 'X' else False
        
        pitch = Pitch(
            game_id=int(row['game_pk']),
            pitcher_id=int(row['pitcher']),
            batter_id=int(row['batter']),
            inning=int(row['inning']),
            balls=int(row['balls']),
            strikes=int(row['strikes']),
            outs=int(row['outs_when_up']),
            pitch_type=str(row['pitch_type']),
            velocity=float(row['release_speed']) if pd.notna(row['release_speed']) else 0.0,
            spin_rate=float(row['release_spin_rate']) if pd.notna(row['release_spin_rate']) else 0.0,
            is_strike=is_strike,
            is_in_play=is_in_play,
            event_result=str(row['events']) if pd.notna(row['events']) else "None"
        )
        pitches_to_insert.append(pitch)

    # Bulk insert for speed
    session.bulk_save_objects(pitches_to_insert)
    session.commit()
    
    print(f"\nETL Complete!")
    print(f"Loaded {len(db_players)} Players")
    print(f"Loaded {len(unique_games)} Games")
    print(f"Loaded {len(pitches_to_insert)} Pitches into the database.")

if __name__ == "__main__":
    fetch_real_mlb_data()