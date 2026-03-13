import os
import webbrowser
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from dotenv import load_dotenv
from requests.exceptions import ConnectionError, Timeout


load_dotenv()


def get_spotify_client():
    """Initialize and return Spotify client."""
    client_id = os.getenv("SPOTIPY_CLIENT_ID")
    client_secret = os.getenv("SPOTIPY_CLIENT_SECRET")

    if not client_id or not client_secret:
        missing = []
        if not client_id:
            missing.append("SPOTIPY_CLIENT_ID")
        if not client_secret:
            missing.append("SPOTIPY_CLIENT_SECRET")
        raise SystemExit(
            f"Error: Missing Spotify credentials: {', '.join(missing)}\n"
            "Please set them in a .env file or as environment variables.\n"
            "See .env.example for the required format."
        )

    client_credentials_manager = SpotifyClientCredentials(
        client_id=client_id,
        client_secret=client_secret
    )
    return spotipy.Spotify(client_credentials_manager=client_credentials_manager)


def search_track(sp, query):
    """Search for a track and return the first result."""
    try:
        results = sp.search(q=query, type="track", limit=1)
    except spotipy.SpotifyException as e:
        print(f"Spotify API error searching for '{query}': {e}")
        return None
    except (ConnectionError, Timeout) as e:
        print(f"Network error searching for '{query}': {e}")
        return None

    if results["tracks"]["items"]:
        return results["tracks"]["items"][0]
    return None


def get_audio_features(sp, track_id):
    """Get audio features for a track."""
    try:
        features = sp.audio_features([track_id])
    except spotipy.SpotifyException as e:
        print(f"Spotify API error getting audio features: {e}")
        return None
    except (ConnectionError, Timeout) as e:
        print(f"Network error getting audio features: {e}")
        return None

    if features and features[0]:
        return features[0]
    return None


def analyze_track(sp, query):
    """Search for a track and analyze its audio features."""
    track = search_track(sp, query)
    if not track:
        print(f"Track not found: {query}")
        return None

    artist = track["artists"][0]["name"] if track["artists"] else "Unknown Artist"

    features = get_audio_features(sp, track["id"])
    if not features:
        print(f"Could not get audio features for: {track['name']}")
        return None

    return {
        "name": track["name"],
        "artist": artist,
        "tempo": features["tempo"],
        "energy": features["energy"],
        "danceability": features["danceability"],
        "valence": features["valence"],
        "acousticness": features["acousticness"],
        "instrumentalness": features["instrumentalness"]
    }


def plot_features(tracks_data):
    """Create a visualization of audio features for multiple tracks."""
    if not tracks_data:
        print("No track data to plot")
        return

    features = ["energy", "danceability", "valence", "acousticness"]
    track_names = [f"{t['name'][:20]}..." if len(t['name']) > 20 else t['name']
                   for t in tracks_data]

    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    fig.suptitle("Spotify Audio Features Analysis", fontsize=14, fontweight="bold")

    colors = plt.cm.viridis([i / len(tracks_data) for i in range(len(tracks_data))])

    for idx, (ax, feature) in enumerate(zip(axes.flatten(), features)):
        values = [t[feature] for t in tracks_data]
        bars = ax.bar(track_names, values, color=colors)
        ax.set_title(feature.capitalize(), fontsize=12)
        ax.set_ylim(0, 1)
        ax.set_ylabel("Score")
        ax.tick_params(axis="x", rotation=45)

        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                   f"{val:.2f}", ha="center", va="bottom", fontsize=9)

    plt.tight_layout()
    plt.savefig("audio_features.png", dpi=150, bbox_inches="tight")
    plt.show()
    print("Plot saved to audio_features.png")


def plot_tempo_comparison(tracks_data):
    """Create a tempo comparison chart."""
    if not tracks_data:
        return

    track_names = [f"{t['name'][:15]}..." if len(t['name']) > 15 else t['name']
                   for t in tracks_data]
    tempos = [t["tempo"] for t in tracks_data]

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.plasma([t / 200 for t in tempos])
    bars = ax.barh(track_names, tempos, color=colors)

    ax.set_xlabel("Tempo (BPM)")
    ax.set_title("Tempo Comparison", fontsize=14, fontweight="bold")

    for bar, tempo in zip(bars, tempos):
        ax.text(bar.get_width() + 2, bar.get_y() + bar.get_height()/2,
               f"{tempo:.0f} BPM", va="center", fontsize=10)

    plt.tight_layout()
    plt.savefig("tempo_comparison.png", dpi=150, bbox_inches="tight")
    plt.show()
    print("Plot saved to tempo_comparison.png")


def plot_radar_chart(tracks_data):
    """Create an interactive Plotly radar/spider chart comparing features per track."""
    if not tracks_data:
        return

    features = ["energy", "danceability", "valence", "acousticness", "instrumentalness"]
    fig = go.Figure()

    for track in tracks_data:
        values = [track[f] for f in features]
        values.append(values[0])  # close the polygon
        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=features + [features[0]],
            fill="toself",
            name=f"{track['name']} — {track['artist']}",
        ))

    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        title="Audio Features Radar Chart",
        showlegend=True,
    )

    fig.write_html("radar_chart.html")
    webbrowser.open("radar_chart.html")
    print("Interactive radar chart saved to radar_chart.html")


def plot_interactive_comparison(tracks_data):
    """Create an interactive Plotly grouped bar chart with hover details."""
    if not tracks_data:
        return

    features = ["energy", "danceability", "valence", "acousticness", "instrumentalness"]
    fig = go.Figure()

    for feature in features:
        fig.add_trace(go.Bar(
            name=feature.capitalize(),
            x=[f"{t['name']} — {t['artist']}" for t in tracks_data],
            y=[t[feature] for t in tracks_data],
            hovertemplate="%{x}<br>" + feature.capitalize() + ": %{y:.3f}<extra></extra>",
        ))

    fig.update_layout(
        barmode="group",
        title="Interactive Audio Feature Comparison",
        yaxis_title="Score",
        xaxis_title="Track",
        yaxis=dict(range=[0, 1]),
    )

    fig.write_html("interactive_comparison.html")
    webbrowser.open("interactive_comparison.html")
    print("Interactive comparison chart saved to interactive_comparison.html")


def print_summary(tracks_data):
    """Print summary statistics for the analyzed tracks."""
    if not tracks_data:
        return

    print("\n" + "=" * 50)
    print("  SUMMARY STATISTICS")
    print("=" * 50)

    most_danceable = max(tracks_data, key=lambda t: t["danceability"])
    most_energetic = max(tracks_data, key=lambda t: t["energy"])
    highest_tempo = max(tracks_data, key=lambda t: t["tempo"])
    most_acoustic = max(tracks_data, key=lambda t: t["acousticness"])

    print(f"  Most Danceable:  {most_danceable['name']} ({most_danceable['danceability']:.2f})")
    print(f"  Most Energetic:  {most_energetic['name']} ({most_energetic['energy']:.2f})")
    print(f"  Highest Tempo:   {highest_tempo['name']} ({highest_tempo['tempo']:.0f} BPM)")
    print(f"  Most Acoustic:   {most_acoustic['name']} ({most_acoustic['acousticness']:.2f})")
    print("=" * 50)


def main():
    sp = get_spotify_client()

    print("Spotify Audio Feature Analyzer")
    print("=" * 40)

    songs = []
    print("\nEnter song names to analyze (empty line to finish):")

    while True:
        query = input("Song name: ").strip()
        if not query:
            break
        songs.append(query)

    if not songs:
        print("\nUsing example songs...")
        songs = [
            "Blinding Lights The Weeknd",
            "Shape of You Ed Sheeran",
            "Bohemian Rhapsody Queen"
        ]

    print(f"\nAnalyzing {len(songs)} songs...")
    tracks_data = []

    for song in songs:
        print(f"  Analyzing: {song}")
        data = analyze_track(sp, song)
        if data:
            tracks_data.append(data)
            print(f"    -> {data['name']} by {data['artist']}")
            print(f"       Tempo: {data['tempo']:.0f} BPM | Energy: {data['energy']:.2f} | Danceability: {data['danceability']:.2f}")

    if tracks_data:
        print("\nGenerating Matplotlib visualizations...")
        plot_features(tracks_data)
        plot_tempo_comparison(tracks_data)

        print("\nGenerating Plotly interactive visualizations...")
        plot_radar_chart(tracks_data)
        plot_interactive_comparison(tracks_data)

        print_summary(tracks_data)
    else:
        print("No tracks to visualize.")


if __name__ == "__main__":
    main()
