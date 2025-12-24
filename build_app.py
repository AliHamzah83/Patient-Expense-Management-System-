# Build script for Patient Expense Tracker
import PyInstaller.__main__
import sys
import os

def build_executable():
    # Get the absolute path to the icon file
    icon_path = os.path.abspath("icon.ico") if os.path.exists("icon.ico") else None
    
    # PyInstaller arguments
    args = [
        'desktop_app.py',  # Your Python script
        '--name=PatientExpenseTracker',  # Name of the executable
        '--onefile',  # Create a single executable file
        '--windowed',  # Don't show console window
        '--noconsole',  # Don't create a console window
        '--clean',  # Clean cache before building
        '--add-data=src;src',  # Include the src directory
    ]
    
    # Add icon if it exists
    if icon_path:
        args.append(f'--icon={icon_path}')
    
    # Run PyInstaller
    PyInstaller.__main__.run(args)
    
    print("Build completed successfully!")

if __name__ == "__main__":
    build_executable()