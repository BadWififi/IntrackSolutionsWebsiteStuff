import os
import shutil
from pathlib import Path

def organize_files(source_folder, glb_folder="glb_files", other_folder="other_files"):
    """
    Organizes files in a source folder into two separate folders:
    - One for .glb files
    - One for all other files
    
    Args:
        source_folder (str): Path to the folder containing files to organize
        glb_folder (str): Name of the folder for .glb files (default: "glb_files")
        other_folder (str): Name of the folder for other files (default: "other_files")
    """
    
    # Convert to Path objects for easier handling
    source_path = Path(source_folder)
    
    # Check if source folder exists
    if not source_path.exists():
        print(f"Error: Source folder '{source_folder}' does not exist.")
        return
    
    if not source_path.is_dir():
        print(f"Error: '{source_folder}' is not a directory.")
        return
    
    # Create destination folders in the same parent directory as source
    glb_path = source_path.parent / glb_folder
    other_path = source_path.parent / other_folder
    
    # Create directories if they don't exist
    glb_path.mkdir(exist_ok=True)
    other_path.mkdir(exist_ok=True)
    
    print(f"Created folders:")
    print(f"  GLB files: {glb_path}")
    print(f"  Other files: {other_path}")
    print()
    
    # Counters for reporting
    glb_count = 0
    other_count = 0
    skipped_count = 0
    
    # Process all files in the source folder
    for item in source_path.iterdir():
        # Skip directories
        if item.is_dir():
            print(f"Skipping directory: {item.name}")
            skipped_count += 1
            continue
        
        # Check file extension
        if item.suffix.lower() == '.glb':
            destination = glb_path / item.name
            glb_count += 1
        else:
            destination = other_path / item.name
            other_count += 1
        
        # Handle file name conflicts
        if destination.exists():
            base_name = destination.stem
            extension = destination.suffix
            counter = 1
            
            while destination.exists():
                new_name = f"{base_name}_{counter}{extension}"
                destination = destination.parent / new_name
                counter += 1
            
            print(f"Renamed due to conflict: {item.name} -> {destination.name}")
        
        # Move the file
        try:
            shutil.move(str(item), str(destination))
            print(f"Moved: {item.name} -> {destination.parent.name}/")
        except Exception as e:
            print(f"Error moving {item.name}: {e}")
    
    # Print summary
    print(f"\n--- Summary ---")
    print(f"GLB files moved: {glb_count}")
    print(f"Other files moved: {other_count}")
    print(f"Items skipped (directories): {skipped_count}")
    print(f"Total files processed: {glb_count + other_count}")

def main():
    """
    Main function to run the file organizer.
    Prompts user for folder path or uses a default example.
    """
    
    print("File Organizer - GLB Files Separator")
    print("=" * 40)
    
    # Get source folder from user
    source_folder = input("Enter the path to the folder you want to organize: ").strip()
    
    # Remove quotes if user included them
    source_folder = source_folder.strip('"\'')
    
    if not source_folder:
        print("No folder path provided. Exiting.")
        return
    
    # Optional: customize destination folder names
    custom_names = input("\nUse custom folder names? (y/n, default: n): ").strip().lower()
    
    if custom_names == 'y':
        glb_folder = input("Name for GLB files folder (default: glb_files): ").strip()
        other_folder = input("Name for other files folder (default: other_files): ").strip()
        
        glb_folder = glb_folder if glb_folder else "glb_files"
        other_folder = other_folder if other_folder else "other_files"
    else:
        glb_folder = "glb_files"
        other_folder = "other_files"
    
    # Run the organizer
    organize_files(source_folder, glb_folder, other_folder)

if __name__ == "__main__":
    main()