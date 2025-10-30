
import subprocess
import sys
import json
import os
import re
import time

CONFIG = {}
HISTORY = []
CACHE_DIR = "cache"

def load_config():
    """Loads the configuration from config.json."""
    global CONFIG
    try:
        with open("config.json", "r") as f:
            CONFIG = json.load(f)
    except FileNotFoundError:
        # If config file doesn't exist, create it with default values
        CONFIG = {
            "audio_only": False,
            "resolution": "720p",
            "history_limit": 100
        }
        with open("config.json", "w") as f:
            json.dump(CONFIG, f, indent=4)

def load_history():
    """Loads the playback history from history.json."""
    global HISTORY
    try:
        with open("history.json", "r") as f:
            HISTORY = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        HISTORY = []

def save_history():
    """Saves the playback history to history.json."""
    with open("history.json", "w") as f:
        json.dump(HISTORY, f, indent=4)

def add_to_history(video_title, video_url):
    """Adds a video to the playback history."""
    HISTORY.insert(0, {"title": video_title, "url": video_url})
    if len(HISTORY) > CONFIG.get("history_limit", 100):
        HISTORY.pop()
    save_history()

def get_input_type(user_input):
    """Determines if the input is a video, playlist, or search query."""
    video_regex = r"(?:https?:\/\/)?(?:www\.)?(?:youtube\.com\/(?:watch\?v=|embed\/)|youtu\.be\/)([a-zA-Z0-9_-]{11})"
    playlist_regex = r"(?:https?:\/\/)?(?:www\.)?youtube\.com\/playlist\?list=([a-zA-Z0-9_-]+)"

    if re.match(video_regex, user_input):
        return "video"
    elif re.match(playlist_regex, user_input):
        return "playlist"
    else:
        return "search"

def get_yt_dlp_command():
    """Constructs the base yt-dlp command with cookie handling."""
    command = ["yt-dlp"]
    if os.path.exists("cookies.txt") and os.path.getsize("cookies.txt") > 0:
        # Further check if the file is not just the placeholder comment
        with open("cookies.txt", "r") as f:
            if f.read().strip() != "# Add your cookies here in Netscape format.":
                command.extend(["--cookies", "cookies.txt"])
    return command

def play_video(url, title="", is_playlist=False):
    """Plays a video or playlist using mpv."""
    video_id = re.search(r"v=([a-zA-Z0-9_-]{11})", url).group(1)
    cached_video_path = os.path.join(CACHE_DIR, f"{video_id}.mkv") # Assuming mkv format, yt-dlp can handle others

    if os.path.exists(cached_video_path):
        print(f"Playing from cache: {title}")
        media_path = cached_video_path
    else:
        media_path = url

    try:
        mpv_command = [
            "mpv",
            media_path,
            f"--geometry={CONFIG.get('geometry', '480x270')}",
            f"--autofit-larger={CONFIG.get('autofit', '480x270')}",
            "--no-border",
            "--keep-open=no"
        ]
        if CONFIG.get("audio_only", False):
            mpv_command.append("--no-video")
        elif media_path == url: # Only add resolution if streaming
            mpv_command.append(f"--ytdl-format=bestvideo[height<={CONFIG.get('resolution', '720p')}]+bestaudio/best")

        if is_playlist:
            mpv_command.append("--yes-playlist")
            
        subprocess.run(mpv_command, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error playing video: {e}")

def download_video(url):
    """Downloads a video to the cache directory."""
    try:
        video_id = re.search(r"v=([a-zA-Z0-9_-]{11})", url).group(1)
        output_template = os.path.join(CACHE_DIR, f"{video_id}.%(ext)s")
        yt_dlp_command = get_yt_dlp_command()
        yt_dlp_command.extend([
            url,
            "-f", f"bestvideo[height<={CONFIG.get('resolution', '720p')}]+bestaudio/best",
            "--merge-output-format", "mkv",
            "-o", output_template
        ])
        print(f"Downloading {url}...")
        subprocess.run(yt_dlp_command, check=True)
        print("Download complete.")
    except subprocess.CalledProcessError as e:
        print(f"Error downloading video: {e}")
    except AttributeError:
        print("Invalid video URL.")

import time

CACHE_DURATION = 86400 # 24 hours in seconds

def get_cache_path(item_id):
    """Returns the path to the cache file for a given item ID."""
    return os.path.join(CACHE_DIR, f"{item_id}.json")

def is_cache_valid(cache_path):
    """Checks if a cache file is valid (not older than CACHE_DURATION)."""
    if not os.path.exists(cache_path):
        return False
    cache_time = os.path.getmtime(cache_path)
    return (time.time() - cache_time) < CACHE_DURATION

def search_and_play(query):
    """Searches for a video and plays the selected one."""
    cache_id = f"search_{query.replace(' ', '_')}"
    cache_path = get_cache_path(cache_id)

    if is_cache_valid(cache_path):
        with open(cache_path, "r") as f:
            search_results = json.load(f)
    else:
        try:
            yt_dlp_command = get_yt_dlp_command()
            yt_dlp_command.extend([f"ytsearch10:{query}", "--get-title", "--get-id"])
            search_output = subprocess.run(
                yt_dlp_command,
                capture_output=True, text=True, check=True
            ).stdout.strip().split('\n')
            
            titles = search_output[::2]
            video_ids = search_output[1::2]
            search_results = {"titles": titles, "video_ids": video_ids}

            with open(cache_path, "w") as f:
                json.dump(search_results, f, indent=4)

        except subprocess.CalledProcessError as e:
            print(f"Error searching for videos: {e.stderr}")
            return

    titles = search_results["titles"]
    video_ids = search_results["video_ids"]

    print("\nSearch Results:")
    for i, title in enumerate(titles):
        print(f"{i+1}. {title}")

    while True:
        try:
            choice = int(input("\nEnter the number of the video you want to play (or 0 to exit): "))
            if 0 <= choice <= len(titles):
                if choice == 0:
                    break
                video_id = video_ids[choice-1]
                video_url = f"https://www.youtube.com/watch?v={video_id}"
                video_title = titles[choice-1]
                play_video(video_url)
                add_to_history(video_title, video_url)
                break
            else:
                print("Invalid choice. Please enter a number from the list.")
        except ValueError:
            print("Invalid input. Please enter a number.")

def play_playlist(playlist_url):
    """Plays a playlist."""
    playlist_id = re.search(r"list=([a-zA-Z0-9_-]+)", playlist_url).group(1)
    cache_path = get_cache_path(playlist_id)

    if is_cache_valid(cache_path):
        with open(cache_path, "r") as f:
            playlist_items = json.load(f)
    else:
        print("Fetching playlist items...")
        try:
            yt_dlp_command = get_yt_dlp_command()
            yt_dlp_command.extend([playlist_url, "--get-id", "--get-title", "--flat-playlist"])
            playlist_output = subprocess.run(
                yt_dlp_command,
                capture_output=True, text=True, check=True
            ).stdout.strip().split('\n')

            titles = playlist_output[::2]
            video_ids = playlist_output[1::2]
            playlist_items = {"titles": titles, "video_ids": video_ids}

            with open(cache_path, "w") as f:
                json.dump(playlist_items, f, indent=4)

        except subprocess.CalledProcessError as e:
            print(f"Error fetching playlist: {e.stderr}")
            return

    titles = playlist_items["titles"]
    video_ids = playlist_items["video_ids"]
    
    current_index = 0
    while 0 <= current_index < len(titles):
        title = titles[current_index]
        video_id = video_ids[current_index]
        print(f"\nPlaying {current_index+1}/{len(titles)}: {title}")
        video_url = f"https://www.youtube.com/watch?v={video_id}"
        play_video(video_url, title=title)
        add_to_history(title, video_url)
        
        if current_index < len(titles) - 1:
            while True:
                choice = input("\nEnter 'n' for next, 'p' for previous, or 's' to stop: ").lower()
                if choice == 'n':
                    current_index += 1
                    break
                elif choice == 'p':
                    current_index -= 1
                    break
                elif choice == 's':
                    print("\nPlaylist playback stopped.")
                    return
                else:
                    print("Invalid choice.")
        else:
            print("\nEnd of playlist.")
            break

def main():
    """Main function of the script."""
    load_config()
    load_history()

    while True:
        try:
            user_input = input("\\nEnter a video URL, playlist URL, search query, or command (history, exit): ")
            if user_input.lower() == "exit":
                break
            elif user_input.lower().startswith("download "):
                url_to_download = user_input.split(" ", 1)[1]
                download_video(url_to_download)
                continue

            input_type = get_input_type(user_input)

            if input_type == "video":
                try:
                    yt_dlp_command = get_yt_dlp_command()
                    yt_dlp_command.extend([user_input, "--get-title", "--get-id"])
                    video_info = subprocess.run(
                        yt_dlp_command,
    capture_output=True, text=True, check=True
                    ).stdout.strip().split('\n')
                    video_title = video_info[0]
                    video_id = video_info[1]
                    video_url = f"https://www.youtube.com/watch?v={video_id}"
                    play_video(video_url)
                    add_to_history(video_title, video_url)
                except subprocess.CalledProcessError as e:
                    print(f"Error fetching video info: {e.stderr}")

            elif input_type == "playlist":
                play_playlist(user_input)
            elif input_type == "search":
                search_and_play(user_input)

        except KeyboardInterrupt:
            print("\\nExiting...")
            break

if __name__ == "__main__":
    main()
