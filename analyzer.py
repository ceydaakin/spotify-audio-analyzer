import os
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import matplotlib.pyplot as plt
from dotenv import load_dotenv


load_dotenv()


def get_spotify_client():
    """Initialize and return Spotify client."""
    client_credentials_manager = SpotifyClientCredentials(
        client_id=os.getenv("SPOTIPY_CLIENT_ID"),
        client_secret=os.getenv("SPOTIPY_CLIENT_SECRET")
    )
    return spotipy.Spotify(client_credentials_manager=client_credentials_manager)


def search_track(sp, query):
    """Search for a track and return the first result."""
    results = sp.search(q=query, type="track", limit=1)
    if results["tracks"]["items"]:
        return results["tracks"]["items"][0]
    return None


def get_audio_features(sp, track_id):
    """Get audio features for a track."""
    features = sp.audio_features([track_id])
    if features and features[0]:
        return features[0]
    return None


def analyze_track(sp, query):
    """Search for a track and analyze its audio features."""
    track = search_track(sp, query)
    if not track:
        print(f"Track not found: {query}")
        return None

    features = get_audio_features(sp, track["id"])
    if not features:
        print(f"Could not get audio features for: {track['name']}")
        return None

    return {
        "name": track["name"],
        "artist": track["artists"][0]["name"],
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
        print("\nGenerating visualizations...")
        plot_features(tracks_data)
        plot_tempo_comparison(tracks_data)
    else:
        print("No tracks to visualize.")


if __name__ == "__main__":
    main()
