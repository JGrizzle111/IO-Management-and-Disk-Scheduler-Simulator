##Josh Grizzle
##ITEC 3265 Section 01
##Dr. Christopher Hope

#This program is a simplified I/O Management and Disk Scheduling simulation.
#Due to the number of different class objects needed for this project, the project is split
#Into individual class modules for clarity.

# Necessary imports
from disk import *
from scheduler import *
from filesys import *

# Prompting the user for disk details
num_cylinders = int(input("Enter the number of cylinders in your disk: "))
sectors_per_track = int(input("Enter the number of sectors per track: "))
blocks_per_cylinder = int(input("Enter the number of blocks per cylinder: "))
block_size = int(input("Enter the file system block size: "))

# Create the actual disk and file system objects
disk = Disk(num_cylinders, sectors_per_track, blocks_per_cylinder)
fs = FileSystem(disk, block_size)

# User selects the disk scheduling algorithm
algorithm = input("Enter disk scheduling algorithm (FCFS/SSTF/SCAN/C-SCAN): ").strip().upper()
scheduler = DiskScheduler(disk, fs.cache, algorithm=algorithm)

# Keep track of performance statistics
total_access_time = 0
num_accesses = 0

# This function adds up access times
def update_stats(access_time):
    global total_access_time, num_accesses
    total_access_time += access_time
    num_accesses += 1

# Store file handles and request info
files = {}
request_info = {}  # Maps request_id to (file_name, block_idx)

# Counter for request IDs
request_counter = 0

# Main program loop that keeps running until user chooses to exit
while True:
    # Show the user all available options
    print("\n=== File System Menu ===")
    print("1. Create file")
    print("2. Delete file")
    print("3. Add I/O request")
    print("4. Process queued I/O requests")
    print("5. Show statistics")
    print("6. List current directory")
    print("7. Exit")

    choice = input("Enter choice (1-7): ").strip()

    # Option 1: Create a new file in the file system
    if choice == "1":
        path = input("Enter file path: ")
        size = int(input("Enter file size in bytes: "))
        try:
            # Create the file and save the file metadata for later use
            fh = fs.create_file(path, size)
            files[path] = fh
            print(f"Created {path}")
        except Exception as e:
            print(f"Error: {e}")
    
    # Option 2: Remove a file from the file system
    elif choice == "2":
        path = input("Enter file path to delete: ")
        fs.delete_file(path)
        # Also remove it from the local file handle storage
        if path in files:
            del files[path]
    
    # Option 3: Queue up a read or write request for processing later
    elif choice == "3":
        path = input("Enter file path: ")
        if path not in files:
            print("File not found. Check your file path.")
            continue
        op = input("Enter operation (read/write): ").strip()
        block_idx = int(input("Enter block index: "))
        if block_idx < 0 or block_idx >= len(files[path].blocks):
            print(f"Invalid block index. File '{path}' has {len(files[path].blocks)} block(s).")
            continue
        data = None
        if op == "write":
            data = input("Enter data to write: ")

        # Open the file to get its metadata for the request
        fh = fs.open(path)
        
        # Increment counter and use it as request ID
        request_counter += 1
        req_id = request_counter
        
        # Store request info for later display
        request_info[req_id] = (path, block_idx)
        
        scheduler.add_request(DiskRequest(req_id, op, fh.file_metadata, block_idx, data))
        fs.close(fh)
        
        # Add debug info to show which cylinder this request targets
        target_block = files[path].blocks[block_idx]
        target_cylinder = disk.get_cylinder(target_block)
        print(f"{op.capitalize()} request queued for {path}[{block_idx}] (Request ID: {req_id}) -> Cylinder {target_cylinder}")

    # Option 4: Actually process all the queued requests using the scheduler
    elif choice == "4":
        if not scheduler.queue:
            print("No queued I/O requests.")
            continue

        print("Processing queued I/O requests...")
        while scheduler.queue:
            # Let the scheduler pick and service the next request
            log = scheduler.service_next()
            
            # Check if valid log entry
            if log is None:
                break
                
            update_stats(log["access_time_ms"])

            # Extract file information from stored request info
            file_name, block_idx = request_info[log["req_id"]]

            # Print request results
            if log["type"] == "read":
                if log["data"] is None or log["data"] == "":
                    print(f"R{log['req_id']}: Read {file_name}[{block_idx}] --- Empty")
                else:
                    print(f"R{log['req_id']}: Read {file_name}[{block_idx}] --- {log['data']}")
            else:
                print(f"R{log['req_id']}: Wrote {file_name}[{block_idx}] --- {log['data']}")

    # Option 5: Display statistics 
    elif choice == "5":
        # Calculate average access time from all requests processed
        avg_access_time = total_access_time / num_accesses if num_accesses else 0
        # Calculate how often there are cache hits vs misses
        hit_rate = fs.cache.hits / (fs.cache.hits + fs.cache.misses) if (fs.cache.hits + fs.cache.misses) else 0
        # Determine how much of the disk space is being used
        used_blocks = sum(1 for b in disk.blocks if b is not None)
        disk_util = used_blocks / len(disk.blocks)
        print("\n=== Statistics ===")
        print(f"Average disk access time: {avg_access_time:.2f} ms")
        print(f"Buffer cache hit rate: {hit_rate:.2%}")
        print(f"Disk utilization: {disk_util:.2%}")

    # Option 6: Show what files and folders exist in a directory
    elif choice == "6":
        path = input("Enter directory path (use / for root): ").strip()
        try:
            contents = fs.list_dir(path)
            print(f"Contents of '{path}': {contents}")
        except Exception as e:
            print(f"Error: {e}")
    
    # Option 7: Stop the program and exit
    elif choice == "7":
        print("Exiting simulator.")
        break

    # Handle invalid menu choices
    else:
        print("Invalid choice. Try Again.")