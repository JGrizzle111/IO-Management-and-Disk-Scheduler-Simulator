##Josh Grizzle
##ITEC 3265 Section 01
##Dr. Christopher Hope

##Disk Class
class Disk:
    # Constructor for the Disk Class
    def __init__(self, num_cylinders: int, sectors_per_track: int, blocks_per_cylinder: int):
        # Store the basic physical properties of our simulated disk
        self.num_cylinders = num_cylinders
        self.sectors_per_track = sectors_per_track
        self.blocks_per_cylinder = blocks_per_cylinder
        # Calculate total storage capacity
        self.total_blocks = num_cylinders * blocks_per_cylinder
        # Create storage space for all the data blocks
        self.blocks = [None] * self.total_blocks
        # Keep track of where the disk head is currently positioned
        self.head_cylinder = 0

        # Setting the seek time per cylinder and the rotation time per block
        self.seek_time_per_cyl = 0.1
        self.rotation_time_per_block = 0.05
    
    # Get cylinder function to return the block number of the requested cylinder
    def get_cylinder(self, block_num: int) -> int:
        return block_num // self.blocks_per_cylinder
    
    # Function to calculate the time it takes to seek for the requested cylinder
    def seek_time(self, from_cyl: int, to_cyl: int) -> float:
        return abs(from_cyl - to_cyl) * self.seek_time_per_cyl
    
    # Function to read the data on the block
    def read_block(self, block_num: int):
        # determine which cylinder contains the block we want
        target_cyl = self.get_cylinder(block_num)
        # Calculate how long it takes to move the head to that cylinder
        seek_t = self.seek_time(self.head_cylinder, target_cyl)
        # Move the head to the new position
        self.head_cylinder = target_cyl
        # Get the actual data from the block
        data = self.blocks[block_num]
        # Total time
        access_time = seek_t + self.rotation_time_per_block
        return data, access_time
    
    # Function to write data to the block
    def write_block(self, block_num: int, data):
        # Determine which cylinder to write to
        target_cyl = self.get_cylinder(block_num)
        # Calculate how long it takes to move the head
        seek_t = self.seek_time(self.head_cylinder, target_cyl)
        # Move the head to the correct position
        self.head_cylinder = target_cyl
        # Actually store the data in the block
        self.blocks[block_num] = data
        # Total time
        access_time = seek_t + self.rotation_time_per_block
        return access_time