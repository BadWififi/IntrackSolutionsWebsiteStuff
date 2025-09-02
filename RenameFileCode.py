import os
import sys

def replace_percent20_in_filenames(folder_path):
    """
    Replace '%20' with '_' in all filenames within the specified folder.
    
    Args:
        folder_path (str): Path to the folder containing files to rename
    """
    
    # Check if the folder exists
    if not os.path.exists(folder_path):
        print(f"Error: Folder '{folder_path}' does not exist.")
        return
    
    if not os.path.isdir(folder_path):
        print(f"Error: '{folder_path}' is not a directory.")
        return
    
    renamed_count = 0
    
    try:
        # Get all files in the directory
        for filename in os.listdir(folder_path):
            # Check if the filename contains '%20'
            if '%20' in filename:
                # Create new filename by replacing '%20' with '_'
                new_filename = filename.replace('%20', '_')
                
                # Get full paths
                old_path = os.path.join(folder_path, filename)
                new_path = os.path.join(folder_path, new_filename)
                
                # Check if new filename already exists
                if os.path.exists(new_path):
                    print(f"Warning: Cannot rename '{filename}' to '{new_filename}' - target file already exists.")
                    continue
                
                # Rename the file
                os.rename(old_path, new_path)
                print(f"Renamed: '{filename}' → '{new_filename}'")
                renamed_count += 1
        
        print(f"\nCompleted! {renamed_count} file(s) renamed.")
        
    except PermissionError:
        print("Error: Permission denied. Make sure you have write access to the folder.")
    except Exception as e:
        print(f"Error: {str(e)}")

def main():
    """Main function to handle command line arguments or interactive input."""
    
    # Check if folder path was provided as command line argument
    if len(sys.argv) > 1:
        folder_path = sys.argv[1]
    else:
        # Ask user for folder path
        folder_path = input("Enter the folder path: ").strip()
        
        # Remove quotes if present (in case user copied path with quotes)
        if folder_path.startswith('"') and folder_path.endswith('"'):
            folder_path = folder_path[1:-1]
        elif folder_path.startswith("'") and folder_path.endswith("'"):
            folder_path = folder_path[1:-1]
    
    # Convert to absolute path
    folder_path = os.path.abspath(folder_path)
    
    print(f"Processing folder: {folder_path}")
    print("Looking for files with '%20' in their names...\n")
    
    replace_percent20_in_filenames(folder_path)

if __name__ == "__main__":
    main()