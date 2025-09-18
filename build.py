import os
import platform
import shutil

# --- Configuration ---
APP_NAME = "Телесуфлёр"
MAIN_SCRIPT = "prompter.py"
ICON_PATH = "icons/Teleprompter.ico"


# --- Build Command ---
def build():
    # Base command
    command = [
        "python -m nuitka",
        "--onefile",
        "--enable-plugin=pyside6",
        f'--output-filename="{APP_NAME}"',
        "--mingw64",
        "--remove-output",  # ← добавили
    ]

    system = platform.system()
    if system == "Windows":
        command.append("--windows-console-mode=disable")
        if os.path.exists(ICON_PATH):
            command.append(f'--windows-icon-from-ico="{ICON_PATH}"')
    elif system == "Darwin": # macOS
        command.append("--macos-disable-console")

    data_dirs = ['icons', 'fonts']
    for directory in data_dirs:
        if os.path.exists(directory):
            command.append(f'--include-data-dir="{directory}"="{directory}"')

    command.append(MAIN_SCRIPT)

    full_command = " ".join(command)
    print("=" * 80)
    print(f"Running Nuitka command:\n{full_command}")
    print("=" * 80)

    exit_code = os.system(full_command)

    if exit_code == 0:
        print("\nBuild successful!")
        cleanup()
    else:
        print(f"\nBuild failed with exit code: {exit_code}")


def cleanup():
    print("Cleaning up build artifacts...")
    build_dir = f"{MAIN_SCRIPT.replace('.py', '.build')}"
    dist_dir = f"{MAIN_SCRIPT.replace('.py', '.dist')}"
    onefile_build_dir = f"{APP_NAME}.onefile-build"

    for item in [build_dir, dist_dir, onefile_build_dir]:
        if os.path.isdir(item):
            shutil.rmtree(item, ignore_errors=True)
    print("Cleanup complete.")


if __name__ == "__main__":
    build()