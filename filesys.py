##Josh Grizzle
##ITEC 3265 Section 01
##Dr. Christopher Hope

#Necessary Imports
from disk import *
from iomanage import *
from scheduler import Request

# Subclass of the Request class that requests the physical block where the file is stored
class DiskRequest(Request):
    def __init__(self, req_id, op, file_metadata, block_idx, data=None, arrival_time=0):
        # Create the basic request with information about which physical block to access
        super().__init__(req_id, block_num=file_metadata.blocks[block_idx], req_type=op, arrival_time=arrival_time)
        # Also store file information and which block within the file
        self.file_metadata = file_metadata
        self.block_idx = block_idx
        self.data = data
    
    # Simplified printing
    def __repr__(self):
        return f"<DiskRequest {self.req_type} {self.file_metadata.name}[{self.block_idx}]>"

# Information about a file including its name, size, and which disk blocks it uses
class FileMetadata:
    def __init__(self, name: str, size_bytes: int, blocks: list[int]):
        self.name = name
        self.size_bytes = size_bytes
        self.blocks = blocks

# A handle used to work with an open file
class FileHandle:
    def __init__(self, file_metadata):
        self.file_metadata = file_metadata

# Directory class that can contain files and other directories
class Directory:
    def __init__(self, name: str):
        self.name = name
        # Dictionary to store files in this directory
        self.files = {}
        # Dictionary to store subdirectories
        self.subdirs = {}

# The main file system that manages files and directories on the disk
class FileSystem:
    def __init__(self, disk, block_size=500):
        # Store references to the disk and set block size
        self.disk = disk
        self.block_size = block_size
        # Create the root directory for the file system
        self.root = Directory("/")
        # Set up a cache to speed up disk access
        self.cache = BufferCache(size=5)

    # Find a sequence of empty blocks that are next to each other
    def find_contiguous_blocks(self, num_blocks):
        # Keep track of how many free blocks in a row
        free_count = 0
        start_index = 0

        # Look through all blocks on the disk
        for i, block in enumerate(self.disk.blocks):
            if block is None:
                # This block is empty
                if free_count == 0:
                    # Start of a new sequence of free blocks
                    start_index = i
                free_count += 1
                if free_count >= num_blocks:
                    # Found enough contiguous blocks
                    return list(range(start_index, start_index + num_blocks))
            
            else:
                # Reset count due to used block
                free_count = 0
        
        # returns if not enough contiguous blocks
        return None
    
    # Create a new file in the file system
    def create_file(self, path: str, size_bytes: int) -> FileMetadata:
        # Determine number of disk blocks needed for a file
        num_blocks = (size_bytes + self.block_size - 1) // self.block_size
        # Find enough contiguous blocks on the disk
        blocks = self.find_contiguous_blocks(num_blocks)
        if not blocks:
            raise Exception("Not enough contiguous space on disk")
    
        # Reserve all the blocks by marking them as used
        for b in blocks:
            self.disk.blocks[b] = ""
        
        # Parse the file path to get directory and filename
        parts = path.strip("/").split("/")
        filename = parts[-1]
        dir_path = parts[:-1]

        # Navigate to the directory where the user wants to create the file
        curr_dir = self.root
        for d in dir_path:
            if d not in curr_dir.subdirs:
                # Create directory if it doesn't exist
                curr_dir.subdirs[d] = Directory(d)
            curr_dir = curr_dir.subdirs[d]
        
        # Create the file metadata and add it to the directory
        metadata = FileMetadata(filename, size_bytes, blocks)
        curr_dir.files[filename] = metadata
        return metadata

    # Remove a file from the file system and free its disk blocks
    def delete_file(self, path: str):
        # Parse the path to find the file
        parts = path.strip("/").split("/")
        filename = parts[-1]
        dir_path = parts[:-1]

        # Navigate to the directory containing the file
        curr_dir = self.root
        for d in dir_path:
            if d in curr_dir.subdirs:
                curr_dir = curr_dir.subdirs[d]
            else:
                print(f"Directory '{d}' not found.")
                return
        
        # Check if the file exists
        if filename not in curr_dir.files:
            print("File not found.")
            return

        # Get file information and free all its blocks
        metadata = curr_dir.files[filename]

        for block_index in metadata.blocks:
            # Mark each block as free again
            self.disk.blocks[block_index] = None
        
        # Remove the file from the directory
        del curr_dir.files[filename]
        print(f"Deleted {filename} and freed {len(metadata.blocks)} blocks.")

    # Read data from a specific block of a file
    def read_file_block(self, file_metadata, block_idx):
        # Figure out which physical disk block contains this file block
        block_num = file_metadata.blocks[block_idx]
        # Use the cache to read the data
        return self.cache.read(block_num, self.disk)

    # Write data to a specific block of a file
    def write_file_block(self, file_metadata, block_idx, data):
        # Figure out which physical disk block to write to
        block_num = file_metadata.blocks[block_idx]
        # Use the cache to write the data
        self.cache.write(block_num, data, self.disk)

    # Show what files and directories are in a given directory
    def list_dir(self, path: str) -> list[str]:
        # Parse the directory path
        parts = path.strip("/").split("/") if path.strip("/") else []
        curr_dir = self.root

        # Navigate to the requested directory
        for d in parts:
            if d in curr_dir.subdirs:
                curr_dir = curr_dir.subdirs[d]
            else:
                raise Exception(f"Directory '{d}' not found")
        
        # Return both files and subdirectories in this directory
        return list(curr_dir.files.keys()) + list(curr_dir.subdirs.keys())
    
    # Open a file and return a FileHandle to work with it
    def open(self, path: str) -> FileHandle:
        # Parse the file path
        parts = path.strip("/").split("/")
        filename = parts[-1]
        dir_path = parts[:-1]

        # Navigate to the directory containing the file
        curr_dir = self.root
        for d in dir_path:
            if d not in curr_dir.subdirs:
                raise FileNotFoundError(f"Directory {d} not found")
            curr_dir = curr_dir.subdirs[d]
        # Check if the file exists
        if filename not in curr_dir.files:
            raise FileNotFoundError(f"File {filename} not found")
        # Create and return a file handle
        fh = FileHandle(curr_dir.files[filename])
        print(f"Opened {path}")
        return fh
    
    # Close a file handle
    def close(self, fh: FileHandle):
        print(f"Closed {fh.file_metadata.name}")


