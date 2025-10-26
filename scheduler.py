##Josh Grizzle
##ITEC 3265 Section 01
##Dr. Christopher Hope

# Basic request class to store information about each I/O request
class Request:
    def __init__(self, req_id, block_num, req_type, arrival_time):
        # Give each request a unique identifier
        self.req_id = req_id
        # Store which disk block this request wants to access
        self.block_num = block_num
        # Remember if this is a read or write operation
        self.req_type = req_type
        # Track when this request was submitted
        self.arrival_time = arrival_time
    
    # Simplified printing
    def __repr__(self):
        return f"<Req {self.req_id}: {self.req_type} block {self.block_num}>"



# The main scheduler that decides which I/O request to handle next
class DiskScheduler:
    def __init__(self, disk, cache, algorithm='FCFS'):
        # Store references to the disk and cache 
        self.disk = disk
        self.cache = cache
        # Stores the scheduling algorithm the user selects
        self.algorithm = algorithm
        # Keep a list of all pending I/O requests
        self.queue = []
        # Track where the disk head is currently positioned
        self.head = 0
        # For SCAN algorithm, remember which direction we're moving
        self.direction = 1
    
    # Add a new I/O request to the queue
    def add_request(self, req):
        self.queue.append(req)
    
    # Choose which request from the queue should be handled next
    def pick_next(self):
        # If there are no requests waiting, return none
        if not self.queue:
            return None
        
        # First Come First Served - service the oldest request
        if self.algorithm == 'FCFS':
            return self.queue.pop(0)
            
        # Shortest Seek Time First - service the request closest to current head position
        elif self.algorithm == 'SSTF':
            closest = min(self.queue, key=lambda r: abs(self.disk.get_cylinder(r.block_num) - self.head))
            self.queue.remove(closest)
            return closest
        
        # SCAN algorithm - move in one direction until no more requests, then reverse
        elif self.algorithm == 'SCAN':
            # Get requests in current direction
            if self.direction == 1:  # Moving toward higher cylinders
                next_blocks = [r for r in self.queue if self.disk.get_cylinder(r.block_num) >= self.head]
                if next_blocks:
                    # Pick the closest one in the forward direction
                    closest = min(next_blocks, key=lambda r: self.disk.get_cylinder(r.block_num))
                    self.queue.remove(closest)
                    return closest
                else:
                    # No more requests ahead, reverse direction
                    self.direction = -1
                    return self.pick_next()
            else:  # Moving toward lower cylinders
                next_blocks = [r for r in self.queue if self.disk.get_cylinder(r.block_num) <= self.head]
                if next_blocks:
                    # Pick the closest one in the backward direction
                    closest = max(next_blocks, key=lambda r: self.disk.get_cylinder(r.block_num))
                    self.queue.remove(closest)
                    return closest
                else:
                    # No more requests behind, reverse direction
                    self.direction = 1
                    return self.pick_next()
        
        # Circular SCAN - always moves in one direction, jumps back to start
        elif self.algorithm == 'C-SCAN':
            # Only look at requests ahead in the forward direction
            next_blocks = [r for r in self.queue if self.disk.get_cylinder(r.block_num) >= self.head]
            
            if next_blocks:
                # Pick the closest one in the forward direction
                closest = min(next_blocks, key=lambda r: self.disk.get_cylinder(r.block_num))
                self.queue.remove(closest)
                return closest
            else:
                # No more requests ahead, jump back to cylinder 0
                self.head = 0
                return self.pick_next()
        
        # If no algorithm matches, return None
        return None
    
    # Process the next request that was chosen by the scheduler
    def service_next(self):
        # Pick which request to handle next using our scheduling algorithm
        req = self.pick_next()
        if not req:
            return None
        data = None
        # Handle read requests by getting data from cache or disk
        if req.req_type == 'read':
            data = self.cache.read(req.file_metadata.blocks[req.block_idx], self.disk)
            access_time = self.disk.seek_time(self.disk.get_cylinder(req.file_metadata.blocks[req.block_idx]), self.disk.head_cylinder) + self.disk.rotation_time_per_block
        # Handle write requests by storing data through the cache
        else:
            data = req.data  # Store the data being written
            self.cache.write(req.file_metadata.blocks[req.block_idx], req.data, self.disk)
            access_time = self.disk.seek_time(self.disk.get_cylinder(req.file_metadata.blocks[req.block_idx]), self.disk.head_cylinder) + self.disk.rotation_time_per_block

        # Update our head position to where we just moved
        self.head = self.disk.get_cylinder(req.file_metadata.blocks[req.block_idx])
        # Return information about what we just did
        return {
            "request": req, 
            "data": data, 
            "access_time_ms": access_time,
            "req_id": req.req_id,
            "type": req.req_type,
            "block": req.file_metadata.blocks[req.block_idx]
        }
