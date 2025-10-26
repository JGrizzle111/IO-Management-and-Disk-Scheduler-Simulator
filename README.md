# IO Management and File System Simulator

A comprehensive disk I/O management and file system simulator that demonstrates various disk scheduling algorithms and file system operations. This project simulates how operating systems manage disk I/O requests and file storage.

## Features

### Disk Scheduling Algorithms
- **FCFS (First Come First Served)** - Processes requests in arrival order
- **SSTF (Shortest Seek Time First)** - Minimizes seek time by selecting closest requests
- **SCAN (Elevator Algorithm)** - Services requests in one direction, then reverses
- **C-SCAN (Circular SCAN)** - Services requests in one direction, then jumps back to start

### File System Operations
- Create and delete files
- Read and write file blocks
- Directory listing
- Contiguous block allocation
- File metadata management

### Performance Features
- Buffer cache with LRU replacement
- Seek time calculation and optimization
- Performance statistics tracking
- Cache hit rate monitoring
- Disk utilization metrics

## Project Structure

```
├── main.py          # Main program with user interface
├── disk.py          # Disk hardware simulation
├── scheduler.py     # Disk scheduling algorithms
├── filesys.py       # File system implementation
├── iomanage.py      # Buffer cache and I/O management
└── README.md        # This file
```

## Requirements

- Python 3.6 or higher
- No external dependencies required

## Installation

1. Clone or download the project files
2. Ensure all Python files are in the same directory
3. Run the main program:

```bash
python main.py
```

## Usage

### Initial Setup

When you start the program, you'll be prompted to configure your disk:

```
Enter the number of cylinders in your disk: 50
Enter the number of sectors per track: 8
Enter the number of blocks per cylinder: 8
Enter the file system block size: 512
Enter disk scheduling algorithm (FCFS/SSTF/SCAN/C-SCAN): SSTF
```

**Recommended Settings for Testing:**
- **Cylinders:** 50 (allows good distribution across cylinders)
- **Sectors per track:** 8
- **Blocks per cylinder:** 8
- **Block size:** 512 bytes
- **Algorithm:** Try each one to compare performance

### Menu Options

#### 1. Create File
Creates a new file in the file system.
```
Enter file path: myfile.txt
Enter file size in bytes: 8192
```

**Tips:**
- Use larger file sizes (8192+ bytes) to span multiple cylinders
- This demonstrates algorithm differences better
- Files are allocated contiguously

#### 2. Delete File
Removes a file and frees its disk blocks.
```
Enter file path to delete: myfile.txt
```

#### 3. Add I/O Request
Queues a read or write request for later processing.
```
Enter file path: myfile.txt
Enter operation (read/write): write
Enter block index: 0
Enter data to write: Hello World
```

**Important:**
- Block index starts from 0
- Make sure the block index exists (check file size)
- Requests are queued, not processed immediately

#### 4. Process Queued I/O Requests
Executes all queued requests using the selected scheduling algorithm.

**Expected Output:**
```
Processing queued I/O requests...
R1: Wrote myfile.txt[0] --- Hello World
R2: Read myfile.txt[0] --- Hello World
```

#### 5. Show Statistics
Displays performance metrics:
```
=== Statistics ===
Average disk access time: 2.15 ms
Buffer cache hit rate: 75.00%
Disk utilization: 12.50%
```

#### 6. List Current Directory
Shows files and directories in the specified path.

#### 7. Exit
Terminates the program.

## Testing the Scheduling Algorithms

### Quick Test Sequence

1. **Create test files:**
   ```
   File: test1.txt, Size: 8192 bytes  (spans ~2 cylinders)
   File: test2.txt, Size: 16384 bytes (spans ~4 cylinders)
   File: test3.txt, Size: 8192 bytes  (spans ~2 cylinders)
   ```

2. **Add requests in mixed order:**
   ```
   Request 1: Write test3.txt[0] (last file, first block)
   Request 2: Write test1.txt[0] (first file, first block)
   Request 3: Write test2.txt[8] (middle file, later block)
   Request 4: Read test3.txt[8]  (last file, later block)
   Request 5: Read test1.txt[4]  (first file, middle block)
   ```

3. **Process requests and observe different behaviors:**

   **FCFS:** Processes in exact submission order (R1, R2, R3, R4, R5)
   
   **SSTF:** Groups by cylinder proximity
   
   **SCAN:** Processes in cylinder order in one direction
   
   **C-SCAN:** Processes in ascending cylinder order, wraps around

### Performance Comparison

Run the same test sequence with different algorithms and compare:
- **Average access time** (SSTF should be lowest)
- **Request ordering** (each algorithm has distinct patterns)
- **Cache hit rates** (should be similar across algorithms)

## Understanding the Output

### Request Processing Format
```
R<ID>: <Operation> <filename>[<block>] --- <data>
```
- **R1:** Request ID (sequential numbering)
- **Write/Read:** Operation type
- **filename[block]:** File and block being accessed
- **data:** Data written or read ("Empty" if no data)

### Debug Information (if enabled)
```
Write request queued for test1.txt[0] (Request ID: 1) -> Cylinder 0
```
- Shows which cylinder each request targets
- Helps understand algorithm behavior

## Algorithm Behavior Examples

### FCFS (First Come First Served)
- Processes requests in submission order: R1 → R2 → R3 → R4 → R5
- Simple but can cause excessive seeking
- Good for light loads, poor for heavy random access

### SSTF (Shortest Seek Time First)
- Groups requests by cylinder proximity
- Example: R2 → R5 → R3 → R1 → R4 (grouped by cylinder)
- Best average performance but can cause starvation

### SCAN (Elevator Algorithm)
- Processes requests in cylinder order in one direction
- Example: R2 → R5 → R3 → R1 → R4 (ascending cylinders)
- Good throughput, prevents starvation

### C-SCAN (Circular SCAN)
- Always processes in ascending cylinder order
- Jumps back to cylinder 0 when reaching the end
- More predictable service times than SCAN

## Troubleshooting

### Common Issues

**"File not found" errors:**
- Make sure you created the file first (Menu option 1)
- Check the exact file path spelling

**"Invalid block index" errors:**
- Block indices start from 0
- Check how many blocks your file has (depends on file size and block size)
- Formula: `num_blocks = (file_size + block_size - 1) // block_size`

**All algorithms behave the same:**
- Files might be too small and all on the same cylinder
- Use larger file sizes (8192+ bytes) to span multiple cylinders
- Try more cylinders in the initial setup (50+ recommended)

**Low cache hit rates:**
- Read the same blocks you recently wrote to
- The cache size is limited (5 blocks by default)

### Performance Tips

1. **Use larger files** (8KB+) to see algorithm differences
2. **Create files before adding requests** to avoid errors
3. **Mix read/write operations** to test cache performance
4. **Try different cylinder counts** to see scaling effects
5. **Compare statistics** between algorithms for the same workload

## Educational Objectives

This simulator demonstrates:
- How disk scheduling algorithms affect performance
- The trade-offs between different scheduling strategies
- The importance of cache in I/O performance
- File system block allocation strategies
- The relationship between physical disk geometry and performance

## Extensions

Potential enhancements for learning:
- Add LOOK and C-LOOK algorithms
- Implement different cache replacement policies
- Add disk fragmentation simulation
- Support for non-contiguous file allocation
- Network file system simulation
- RAID array simulation

## License

This project is for educational purposes. Feel free to modify and extend for learning about operating systems concepts.