import os
import webbrowser


def open_chrome():
    os.system("start chrome")


def open_vscode():
    os.system("code")


def open_file_explorer():
    os.system("explorer")


def close_chrome():
    os.system("taskkill /f /im chrome.exe")


def close_vscode():
    os.system("taskkill /f /im code.exe")


def google_search(query):
    url = f"https://www.google.com/search?q={query}"
    webbrowser.open(url)


def youtube_search(query):
    url = f"https://www.youtube.com/results?search_query={query}"
    webbrowser.open(url)
