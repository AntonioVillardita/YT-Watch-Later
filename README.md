
![](preview%201.png)
![](preview%202.png)
![](preview%203.png)
![](preview%204.png)
![](preview%205.png)
![](preview%206.png)
![](preview%207.png)

# Youtube Watch Later

## Description

A desktop version of YouTube's Watch Later feature, developed in Python using the modern CustomTkinter graphical interface framework.

As someone who has been using YouTube for years, I discovered the Watch Later feature at a young age. It came just in time to solve a recurring problem: finding interesting videos through their thumbnails but having no convenient way to save them for later, other than manually writing their information into a .txt file.

Excited to finally have a proper solution, I started saving more and more videos until I eventually reached YouTube's limit of 5,000 videos.

This created a new problem. Even after trying different ways to manage my saved videos, the available options were no longer sufficient for my needs.

That's where the idea for this project came from: building my own solution from scratch using Python, the programming language I was most familiar with at the time, and its modern graphical interface framework, CustomTkinter.

This is a non-web, desktop-based Python implementation of YouTube's Watch Later concept.

Developed almost entirely with AI assistance, but always under my direct supervision and with full involvement in the code.

## Usage Example

1. Fetching Video Information

Using the YouTube Data API v3, simply enter a YouTube video URL in the designated input field to retrieve the main video information:

Video Title

Channel Name

Duration

Thumbnail

To use this functionality, you must provide your own API Key in the config.py file.

2. Video Management

Once a video has been added, its information is displayed in the main interface.

The application provides several management options:

Clickable Thumbnails: Clicking a video's thumbnail opens the corresponding video directly in your web browser.

Edit: Modify the information of an already saved video.

Delete: Permanently remove a saved video.

Preview and Edit: Review and modify the retrieved video information before adding it to your collection.

3. Folders / Playlists

The application allows you to create, rename, and delete custom folders (playlists) to organize your saved videos into different categories.

The Home screen starts empty, so you must first create a folder/playlist before adding your first video.

This makes it easier to categorize and manage large video collections without keeping everything in a single list.

4. Performance Optimization

To improve performance, I implemented a caching system designed to optimize thumbnail loading and reduce unnecessary API requests.

Additional interface optimizations help reduce widget overhead when displaying saved videos.

These improvements allow the application to display hundreds of videos simultaneously within the same playlist while maintaining a smoother browsing experience.

## Installation

**Python v3.7 or later is required.**  
[Update](https://www.python.org/downloads/)

**Update PIP:**
```
python -m pip install --upgrade pip
```

**Install the CustomTkinter GUI framework:**
```
pip install customtkinter
```

**Install Pillow for thumbnail image handling:**
```
pip install pillow
```
