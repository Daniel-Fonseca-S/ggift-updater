# Description

This repository contains a script that automates the installation process of a Tlauncher modpack called "GGIFT" for Minecraft. The script is designed to check for changes, update the modpack if necessary, or even install it if it's not already present.

The built executable for Windows can be downloaded directly from this link: [GGIFT Updater Executable](https://drive.google.com/file/d/1-6nzBupZYNoxCeYPfBu6jYkgbekgvKE7/view?usp=drive_link)

# Dependencies

- Python 3.x
- requests library (can be installed via pip)
- Tlauncher is installed on your system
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

4. **Follow Prompts**: The script will guide you through the installation or update process. It will check for existing installations of the GGIFT modpack and update it if necessary.

# Notes

- Ensure that Tlauncher is properly installed and configured on your system before running the script.
- The script is designed to work on Windows systems where Tlauncher is commonly used.
- The script can work on other operating systems, but Tlauncher must be installed, and the paths may need to be adjusted accordingly.
- The script does not overwrite any existing worlds or user data, neither in a previous installation nor in other modpacks.
- The script contains error handling to manage common issues such as network errors or file access problems, and it can restore the previous state in case of failures. There is no need to back up your data manually.
- No need for uninstalling previous versions of the modpack, the script will handle updates seamlessly.
