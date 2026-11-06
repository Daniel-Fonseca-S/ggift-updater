# Description

This repository contains a script that installs a TLauncher modpack called "GGIFT" for Minecraft. The script checks for version changes, then installs it if it's not already present or updates it.

The built executable for Windows can be downloaded directly from this link: [GGIFT Updater Executable](https://github.com/Daniel-Fonseca-S/ggift-updater/releases/download/release/ggift_updater.exe)

# Dependencies

- Python 3.x
- requests library (can be installed via pip)
- TLauncher is installed on your system
- PyInstaller (if you want to create an executable)

# How to Use

1. **Clone the Repository**: Start by cloning this repository to your local machine using the following command:
   ```bash
   git clone https://github.com/Daniel-Fonseca-S/ggift-updater.git
   ```
2. **Navigate to the Directory**: Change your current directory to the cloned repository:
   ```bash
    cd ggift-updater
   ```
3. **Run the Script**: The script can either be run directly using Python, or you can make it executable and run it as an executable file.

   - To run with Python:
     ```bash
     python ggift_updater.py
     ```
   - To make it executable and run (Windows):

     ```bash
        pyinstaller --onefile ggift_updater.py
     ```

     After running PyInstaller, navigate to the `dist` folder and execute the generated file:

     ```bash
     cd dist
     ggift_updater.exe
     ```

4. **Follow Prompts**: The script will guide you through the installation or update process. It checks the existing GGIFT modpack installation and updates it accordingly.

# Notes

- Ensure that TLauncher is properly installed and configured on your system before running the script.
- The script is designed to work on Windows systems where TLauncher is commonly used.
- The script can work on other operating systems, but TLauncher must be installed, and the paths may need to be adjusted accordingly.
- The script does not overwrite any existing worlds or user data, neither in a previous installation nor in other modpacks.
- The script contains error handling to manage common issues such as network errors or file access problems, and it can restore the previous state in case of failures; no need to back up your data manually.
- No need to uninstall previous versions of the modpack; the script will handle updates seamlessly.
