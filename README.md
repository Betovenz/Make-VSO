# Make VSO

A locally run, original short-form video story studio. This project is independently authored and does not copy the AIPostFB application source.

## Run

Double-click `start.bat`. Python 3 is required. The server opens the studio at `http://127.0.0.1:8765`.

## Connect services

Open **Settings** in the app and add a Google Gemini API key and/or Pixabay API key. Pixabay enables searching both images and videos from the script creation page; selected assets can be imported into the local project. Keys are kept in the local `.env` file, which is excluded from Git.

## Workflow

1. Enter the story topic, mood, storytelling style, and voiceover target length.
2. Generate and edit a Thai script with Gemini, then save it to the script library.
3. Configure the video template in the simulated preview: add a header, body, and two subtitle layers as text or local images, then drag each layer into position.
4. Search Pixabay with multiple hashtags for a requested number of images and videos, preview results on the simulated screen, and adjust scale, rotation, brightness, and motion.
5. Choose a format, font, and visual template. Settings and selected local images persist on this computer.

The browser renderer uses `MediaRecorder`. Pixabay search results are credited to Pixabay, and imported media is cached locally in the project. Pixabay's API asks that displayed search results show the media source and that results be cached for 24 hours.
