# Knilist

<p align="center">
  <img src="icon/knilist.png" width="100" alt="Knilist Icon">
</p>

> [!WARNING]
> The app is still in active development, so expect missing features and bugs.

## About

Knilist *(pronounced as **kay-nee-list**)* is an Unofficial AniList client for Linux, Windows and macOS written in QML Kirigami + Python.

## Features
- View Anime List and Manga List using interactive cards
- Search for Anime, Manga, Characters, Staff and Anilist Users
- See Anilist notifications for activity
- View Anime Page, Manga Page, Character Page, Staff Page, Studio Page
- View other Anilist Users and their lists
- View your followers and following Anilist Users
- Get Anime Opening and Ending songs and open them via [MPV](https://mpv.io/) or VLC (thanks to [animethemes.moe](https://animethemes.moe/))

## Screenshots
<p align="center">
  <img src="screenshots/home_page.png" width="800" alt="Home Page">
</p>

<p align="center">
  <img src="screenshots/anime_list_page.png" width="800" alt="Anime List Page">
</p>

<p align="center">
  <img src="screenshots/manga_list_page.png" width="800" alt="Manga List Page">
</p>

<p align="center">
  <img src="screenshots/anime_page.png" width="800" alt="Anime Page">
</p>

<p align="center">
  <img src="screenshots/character_page.png" width="800" alt="Character Page">
</p>

<p align="center">
  <img src="screenshots/following_page.png" width="800" alt="Following Page">
</p>

<p align="center">
  <img src="screenshots/search_page.png" width="800" alt="Search Page">
</p>

<p align="center">
  <img src="screenshots/staff_page.png" width="800" alt="Staff Page">
</p>

<p align="center">
  <img src="screenshots/studio_page.png" width="800" alt="Studio Page">
</p>

<p align="center">
  <img src="screenshots/profile_page.png" width="800" alt="Profile Page">
</p>

<p align="center">
  <img src="screenshots/notifications_page.png" width="800" alt="Notifications Page">
</p>

<p align="center">
  <img src="screenshots/opening_ending_song_in_mpv.png" width="800" alt="Opening Ending Song in MPV Media Player">
</p>

## Installation

### Option A: Windows

#### **Portable:**

1. Download the **portable** `.exe` from the [Releases page](https://github.com/abdul-rafay-mirza/Knilist/releases/latest).

2. Run the portable `.exe` as is. No installation or Python is required.

> [!IMPORTANT]
> The Windows executable is unsigned, so Windows SmartScreen may show a warning — choose **More info → Run anyway** if you trust the build. The first launch may take a few seconds while the single-file bundle unpacks itself. To open opening/ending songs, install [MPV](https://mpv.io/) or VLC and make sure it is on your `PATH`.

#### **Installer (Recommended):**

1. Download the **setup** `.exe` from the [Releases page](https://github.com/abdul-rafay-mirza/Knilist/releases/latest).

2. Run the setup `.exe`.

3. Go through the installer wizard.


### Option B: macOS (Apple Silicon)

1. Download `Knilist-macOS-arm64.dmg` (or the `.zip`) from the [Releases page](https://github.com/abdul-rafay-mirza/Knilist/releases/latest).

2. Open the DMG and drag `Knilist.app` into your Applications folder, then launch it. No installation of Python or Qt is required.

> [!IMPORTANT]
>The macOS app currently requires **macOS 15+ on Apple Silicon (arm64)**. It is unsigned/not notarized, so on first launch you may need to right-click the app and choose **Open**, or allow it under **System Settings → Privacy & Security**. To open opening/ending songs, install [MPV](https://mpv.io/) or VLC and make sure it is on your `PATH`.

### Option C: Arch Linux (No AUR required)

1. Clone the repository to your local machine in a directory like `~/Projects`.

```
cd ~/Projects
```
```
git clone https://github.com/abdul-rafay-mirza/Knilist.git
```
```
cd ~/Projects/Knilist
```

2. Run the install script (recommended)
```
bash install.sh
```
or alternatively run
```
makepkg -si
```

It should now show up in your application launcher as **Knilist**.

### Option D: Flatpak (any Linux distro)

1. Make sure Flathub is added (needed for runtime dependencies):
```
flatpak remote-add --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo
```

2. Add the Knilist repository and install:
```
flatpak remote-add --if-not-exists knilist https://abdul-rafay-mirza.github.io/knilist-flatpak/knilist.flatpakrepo
```
```
flatpak install knilist com.github.abdulrafaymirza.knilist
```

3. Run the app through your application launcher or run
```
flatpak run com.github.abdulrafaymirza.knilist
```

## Uninstall

### Windows

#### **Portable:**

Delete the portable `.exe` you downloaded.

#### **Installer:**

1. Close Knilist.
2. Open **Settings → Apps → Installed apps** (**Apps & features** on Windows 10).
3. Find **Knilist** and choose **Uninstall**.

#### Remove saved data (optional)

Deleting or uninstalling the app leaves your data behind. To remove it too:

- **Login token:** open **Credential Manager → Windows Credentials** and remove the entries that mention `knilist`.
- **Cached data:** delete the `%APPDATA%\knilist` folder.
- **Settings:** delete the `HKEY_CURRENT_USER\Software\knilist` key in Registry Editor.

The portable and installed versions share this data, so keep it if you're still using either one.

> [!TIP]
> You can also uninstall with a third-party tool such as [Revo Uninstaller](https://www.revouninstaller.com/), which can scan for leftover files and registry entries. Your login token in Credential Manager may still need to be removed manually.

### macOS
Delete `Knilist.app` from Applications. Your saved AniList login token is stored in your macOS Keychain under the service name `knilist` if you want to remove it manually.

### Arch Linux (pacman)
To completely uninstall the application, either run the uninstall script (recommended):
```
bash uninstall.sh
```
or alternatively, run:
```
sudo pacman -R knilist-git
```

### Flatpak
```
flatpak uninstall com.github.abdulrafaymirza.knilist
```

## Updating

### Windows

#### **Portable:**

Download the newest **portable** `.exe` from the [Releases page](https://github.com/abdul-rafay-mirza/Knilist/releases/latest), then delete the old one. If you made a shortcut to the old file, update it, since the filename includes the version.

#### **Installer:**

1. Close Knilist.
2. Download the newest **setup** `.exe` from the [Releases page](https://github.com/abdul-rafay-mirza/Knilist/releases/latest).
3. Run it. It installs over your current version, so you don't need to uninstall first.

Your login and settings are kept.

### macOS
Download the newest `Knilist-macOS-arm64.dmg` from the [Releases page](https://github.com/abdul-rafay-mirza/Knilist/releases/latest) and replace the old app in Applications.

### Arch
Just run (easiest, recommended):
```
bash install.sh
```
or go to where `PKGBUILD` is located and run
```
makepkg -si
```

### Flatpak
```
flatpak update com.github.abdulrafaymirza.knilist
```

## Contribution
Contributors are welcome. Contributors on Linux can install with pipx, after installing the dependencies through their distro's package manager:
```
pipx install --force --system-site-packages ~/Projects/Knilist
```
The process is just:
- Make changes
- run `pipx install --force --system-site-packages ~/Projects/Knilist
`
- Test changes

> [!TIP]
Run these 3 commands if `secret-tool search service knilist` shows anything:
> ```
> secret-tool clear service knilist username token
> ```
> ```
> secret-tool clear service knilist username user_id
> ```
> ```
> secret-tool clear service knilist username username
>```
> This clears all credentials for Knilist from secret service. This will most likely solve any problems related to credential mismatch, errors etc. 

uninstall using:
```
pipx uninstall knilist
```

Windows and macOS builds are produced with PyInstaller using the spec files in `windows/` and `macos/`. The Windows installer is then packaged with [Inno Setup](https://jrsoftware.org/isinfo.php) using `windows/knilist.iss`. GitHub Actions builds them automatically via `.github/workflows/build-windows.yml` (portable), `.github/workflows/build-windows-installer.yml` (installer) and `.github/workflows/build-macos.yml`.

## Libraries and Assets Used
- **PySide6, Kirigami, Kirigami Addons**
- **python-requests** to do API requests
- **python-keyring** (with SecretStorage on Linux / Windows Credential Manager on Windows) to store AniList Token
- **AniList GraphQL API**
- **animethemes.moe API**
- **PyInstaller** to package the Windows executable
- **MPV / VLC** are ***not*** bundled dependencies, just external players the app shells out to when the user clicks a theme song

## Planned Features
- Add [anipy-cli](https://github.com/sdaqo/anipy-cli) implementation so that the app can be used to watch anime

## Credits
This projects look and feel was inspired by the [AL-Chan](https://github.com/zend10/AL-chan) Mobile app