import subprocess
import os
import sys

def setup_environment():
    print("Setting up virtual environment...")
    # Create virtual environment
    subprocess.run([sys.executable, "-m", "venv", "venv"])
    
    # Activate virtual environment and install dependencies
    if os.name == 'nt':  # Windows
        activate_script = os.path.join("venv", "Scripts", "activate")
        pip_path = os.path.join("venv", "Scripts", "pip")
    else:  # Unix-based systems
        activate_script = os.path.join("venv", "bin", "activate")
        pip_path = os.path.join("venv", "bin", "pip")
    
    print("Installing dependencies...")
    if os.name == 'nt':  # Windows
        subprocess.run(f"{pip_path} install -r requirements.txt", shell=True)
    else:
        subprocess.run(f"source {activate_script} && pip install -r requirements.txt", shell=True)
    
    print("Environment setup complete!")

def create_project():
    print("Creating Django project...")
    # Run Django commands to create project and app
    if os.name == 'nt':  # Windows
        python_path = os.path.join("venv", "Scripts", "python")
    else:
        python_path = os.path.join("venv", "bin", "python")
    
    # Create Django project
    subprocess.run(f"{python_path} -m django startproject fitness_tracker_api .", shell=True)
    
    # Create apps
    subprocess.run(f"{python_path} -m django startapp users", shell=True)
    subprocess.run(f"{python_path} -m django startapp workouts", shell=True)
    
    print("Project created successfully!")

if __name__ == "__main__":
    setup_environment()
    create_project()
