# Project Overview

This project is a feature-rich, command-line YouTube player written in Python. It allows users to search for and play YouTube videos and playlists directly from the terminal. The script is designed to be interactive and provides a seamless experience for consuming YouTube content without a graphical user interface.

## Main Technologies

- **Python 3:** The core language for the script.
- **yt-dlp:** A powerful command-line tool to download videos and extract information from YouTube and other video sites.
- **mpv:** A free and open-source media player used to play the videos.

## Features

- **Unified Input:** The script uses a single interactive prompt to accept user input. It automatically detects whether the input is a video URL, a playlist URL, or a search query.
- **Playlist Support:** Fetches all videos from a playlist and allows for interactive playback with controls for next, previous, and stop.
- **Search Functionality:** Users can type a search query to get a list of the top 10 results from YouTube.
- **Playback History:** Keeps a log of all played videos in `history.json`, which can be viewed with the `history` command.
- **Caching:** Caches search results and playlist metadata to speed up subsequent requests. The cache is stored in the `cache/` directory and is valid for 24 hours.
- **Offline Mode:** Videos can be downloaded to the `cache/` directory using the `download` command for offline playback.
- **Configuration:** The script can be configured using the `config.json` file. Options include audio-only mode, video resolution, and history limit.
- **Cookie Support:** The script can use a `cookies.txt` file to access private or age-restricted videos.

# Building and Running

## Dependencies

- Python 3
- `yt-dlp`
- `mpv`

The script will attempt to automatically check for these dependencies and guide the user through the installation process if they are missing.

## Running the Script

To run the script, execute the following command in your terminal:

```bash
python yt_cmd_player.py
```

This will start the interactive prompt. From there, you can enter a video URL, playlist URL, search query, or one of the following commands:

- `history`: View your playback history.
- `download <video-url>`: Download a video for offline playback.
- `exit`: Exit the script.

# Development Conventions

## Project Structure

- `yt_cmd_player.py`: The main and only script file, containing all the logic for the application.
- `config.json`: The configuration file. Users can modify this file to change the script's behavior.
- `history.json`: Stores the playback history as a JSON array of objects, with each object containing the title and URL of a video.
- `cookies.txt`: A standard Netscape cookie file. Users can place their cookies here to be used by `yt-dlp`.
- `cache/`: This directory is used to store cached data. Search results and playlist metadata are stored as JSON files, and downloaded videos are stored as `.mkv` files.
- `README.md`: The main documentation for the project.
- `GEMINI.md`: This file, providing a detailed overview for AI-powered development.

## Coding Style

The script is written in a procedural style with a clear separation of concerns into functions. Each function has a specific purpose, such as loading the configuration, handling user input, or playing a video. The code is well-commented, and variable names are descriptive.
