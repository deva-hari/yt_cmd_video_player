
# YT Command Video Player

A simple command-line tool to search and play YouTube videos.

## Getting Started

### Prerequisites

This tool requires the following to be installed on your system:

- Python 3
- mpv
- yt-dlp

### Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   ```
2. **Navigate to the project directory:**
   ```bash
   cd yt_cmd_video_player
   ```
3. **Run the script:**
   ```bash
   python yt_cmd_player.py
   ```

## Features

- **Interactive Mode:** Simply run the script and enter a video URL, playlist URL, or search query into the prompt.
- **Playlist Support:** Automatically detects and plays YouTube playlists with interactive controls (next, previous, stop).
- **Search:** If your input is not a URL, the script will treat it as a search query and display the top 10 results.
- **History:** Keeps a log of your played videos. Use the `history` command to view them.
- **Offline Mode:** Download videos for offline playback using the `download` command.
- **Caching:** Caches search results and playlist metadata to speed up subsequent requests.
- **Configuration:** Customize settings like audio-only mode and video resolution in the `config.json` file.
- **Cookie Support:** Can use a `cookies.txt` file to access private or age-restricted content.

## Usage

Run the script with:
```bash
python yt_cmd_player.py
```

This will start the interactive prompt. From there, you can do the following:

- **Play a video:** Paste a YouTube video URL.
- **Play a playlist:** Paste a YouTube playlist URL.
- **Search for a video:** Type a search query.
- **View history:** Type `history`.
- **Download a video:** Type `download <video-url>`.
- **Exit:** Type `exit`.
