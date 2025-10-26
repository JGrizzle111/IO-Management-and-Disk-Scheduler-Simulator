##Josh Grizzle
##ITEC 3265 Section 01
##Dr. Christopher Hope

# Import the disk module
from disk import Disk

# Buffer Cache class using a Least Recently Used strategy
class BufferCache:
    def __init__(self, size=10):
        # Set the maximum number of blocks we can keep in memory
        self.size = size
        # Dictionary to store the actual cached data
        self.cache = {}
        # List to track which blocks were accessed when (for LRU)
        self.access_order = []
        # Keep statistics on cache performance
        self.hits = 0
        self.misses = 0
    
    # Read data from a block, using cache if possible
    def read(self, block_num, disk: Disk):
        if block_num in self.cache:
            # Cache hit - data is already in memory
            self.hits += 1
            # Move this block to the end of access order (most recently used)
            self.access_order.remove(block_num)
            self.access_order.append(block_num)
            return self.cache[block_num]

        # Cache miss - need to read from disk
        self.misses += 1
        data, _ = disk.read_block(block_num)
        # Add the data to cache
        self._add_to_cache(block_num, data)
        return data
    
    # Write data to a block and update cache
    def write(self, block_num, data, disk: Disk):
        # Add data to cache 
        self._add_to_cache(block_num, data)
        # write it to the actual disk
        disk.write_block(block_num, data)
    
    # method to add data to the cache
    def _add_to_cache(self, block_num, data):
        if block_num in self.cache:
            # Update existing cache entry with new data
            self.cache[block_num] = data
            # Move to end of access order (most recently used)
            self.access_order.remove(block_num)
            self.access_order.append(block_num)
            return
        # Cache is full
        if len(self.cache) >= self.size:
            evict = self.access_order.pop(0)
            del self.cache[evict]
        # Add the new data to cache
        self.cache[block_num] = data
        self.access_order.append(block_num)