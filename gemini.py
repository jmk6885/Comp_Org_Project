import math
import random


class CacheBlock:
    def __init__(self, words_per_block):
        self.valid = False
        self.tag = None
        self.words = [None] * words_per_block


class CacheSimulator:
    def __init__(self, nominal_bytes, words_per_block, mapping_policy, ways=1):
        self.nominal_bytes = nominal_bytes
        self.words_per_block = words_per_block
        self.bytes_per_word = 4
        self.block_size_bytes = words_per_block * self.bytes_per_word
        self.mapping_policy = mapping_policy  # "DM" or "SA"
        self.ways = 1 if mapping_policy == "DM" else ways

        # Core geometry calculations
        self.num_blocks = self.nominal_bytes // self.block_size_bytes
        self.num_sets = self.num_blocks // self.ways

        # Bit partitioning (32-bit word address space)
        # Note: If your class uses byte-aligned addresses (multiples of 4),
        # set byte_offset_bits = 2 and subtract it from tag_bits.
        self.addr_bits = 32
        self.byte_offset_bits = 0
        self.block_offset_bits = int(math.log2(self.words_per_block))
        self.index_bits = int(math.log2(self.num_sets))
        self.tag_bits = (self.addr_bits - self.index_bits - self.block_offset_bits - self.byte_offset_bits
        )

        # Real size calculation: Data bits + (Tag bits + 1 Valid bit) per block
        data_bits = self.num_blocks * self.block_size_bytes * 8
        overhead_bits = self.num_blocks * (self.tag_bits + 1)
        self.real_size_bits = data_bits + overhead_bits
        self.real_size_bytes = self.real_size_bits / 8.0

        # Initialize cache structure and access history
        self.clear_cache()

    def clear_cache(self):
        self.sets = [
            [CacheBlock(self.words_per_block) for _ in range(self.ways)]
            for _ in range(self.num_sets)
        ]
        # Round-robin replacement pointer per set for Set Associative
        self.fifo_pointers = [0] * self.num_sets
        self.history = []
        self.hits = 0
        self.misses = 0

    def print_specs(self):
        print("\n" + "=" * 55)
        print("CACHE CONFIGURATION & ARCHITECTURE OUTPUTS")
        print("=" * 55)
        print(f"Mapping Policy     : {'Direct Mapped' if self.mapping_policy == 'DM' else f'{self.ways}-Way Set Associative'}")
        print(f"Nominal Size       : {self.nominal_bytes} Bytes")
        print(f"Words per Block    : {self.words_per_block} ({self.block_size_bytes} Bytes/block)")
        print(f"Number of Blocks   : {self.num_blocks}")
        print(f"Number of Sets     : {self.num_sets}")
        print(f"Address Partition  : Tag = {self.tag_bits} bits | Index = {self.index_bits} bits | Block Offset = {self.block_offset_bits} bits")
        print(f"Real Cache Size    : {self.real_size_bits} bits ({self.real_size_bytes:.2f} Bytes)")
        print("=" * 55 + "\n")

    def parse_address(self, word_addr):
        # Extract block offset
        offset_mask = (1 << self.block_offset_bits) - 1
        block_offset = word_addr & offset_mask

        # Extract set index
        index_mask = (1 << self.index_bits) - 1
        set_index = (word_addr >> self.block_offset_bits) & index_mask

        # Extract tag
        tag = word_addr >> (self.block_offset_bits + self.index_bits)
        return tag, set_index, block_offset

    def access_word(self, word_addr, record_history=True):
        tag, set_index, block_offset = self.parse_address(word_addr)
        target_set = self.sets[set_index]

        hit_way = None
        for way_idx, block in enumerate(target_set):
            if block.valid and block.tag == tag:
                hit_way = way_idx
                break

        if hit_way is not None:
            status = "HIT"
            self.hits += 1
            placed_way = hit_way
        else:
            status = "MISS"
            self.misses += 1

            # Check for an empty (invalid) block first
            empty_way = None
            for way_idx, block in enumerate(target_set):
                if not block.valid:
                    empty_way = way_idx
                    break

            if empty_way is not None:
                placed_way = empty_way
            else:
                # Evict using FIFO pointer
                placed_way = self.fifo_pointers[set_index]
                self.fifo_pointers[set_index] = (placed_way + 1) % self.ways

            # Load block into cache
            block = target_set[placed_way]
            block.valid = True
            block.tag = tag
            base_word = word_addr - block_offset
            block.words = [base_word + i for i in range(self.words_per_block)]

        location_str = f"Set {set_index}, Way {placed_way}, Word Offset {block_offset}"

        if record_history:
            self.history.append({
                "addr": word_addr,
                "tag": tag,
                "set": set_index,
                "way": placed_way,
                "offset": block_offset,
                "status": status,
                "location": location_str
            })

        return status, location_str

    def print_history_table(self):
        if not self.history:
            print("\n[Access Table is currently empty]\n")
            return

        print("\n" + "-" * 85)
        print(f"{'#':<4} | {'Word Addr':<12} | {'Tag':<8} | {'Set':<5} | {'Way':<5} | {'Offset':<6} | {'Result':<6} | {'Cache Location'}")
        print("-" * 85)
        for i, entry in enumerate(self.history, 1):
            addr_fmt = f"{entry['addr']} (0x{entry['addr']:X})"
            print(
                f"{i:<4} | {addr_fmt:<12} | {entry['tag']:<8} | {entry['set']:<5} | "
                f"{entry['way']:<5} | {entry['offset']:<6} | {entry['status']:<6} | {entry['location']}"
            )
        print("-" * 85 + "\n")

    def run_simulation(self, num_accesses, max_word_addr=256):
        self.clear_cache()
        generated_addrs = []
        for _ in range(num_accesses):
            addr = random.randint(0, max_word_addr - 1)
            generated_addrs.append(addr)
            self.access_word(addr, record_history=False)

        hit_rate = (self.hits / num_accesses) * 100
        miss_rate = (self.misses / num_accesses) * 100

        print("\n" + "=" * 55)
        print("SIMULATION RESULTS")
        print("=" * 55)
        print(f"Total Word Accesses : {num_accesses}")
        print(f"Address Range       : 0 to {max_word_addr - 1}")
        print(f"Sample Addresses    : {generated_addrs[:15]}{' ...' if num_accesses > 15 else ''}")
        print(f"Hits                : {self.hits} ({hit_rate:.2f}%)")
        print(f"Misses              : {self.misses} ({miss_rate:.2f}%)")
        print("=" * 55 + "\n")


def is_power_of_two(n):
    return n > 0 and (n & (n - 1)) == 0


def setup_cache():
    print("--- Configure Cache Parameters ---")
    while True:
        try:
            nominal_bytes = int(input("Enter nominal size of cache in Bytes (power of 2, e.g., 64, 256, 1024): "))
            if is_power_of_two(nominal_bytes) and nominal_bytes >= 4:
                break
            print("Error: Cache size must be a power of 2 and at least 4 Bytes.")
        except ValueError:
            print("Error: Please enter a valid integer.")

    while True:
        try:
            words_per_block = int(input("Enter number of words per block (1, 2, 4, 8): "))
            if words_per_block in (1, 2, 4, 8):
                if nominal_bytes >= words_per_block * 4:
                    break
                print("Error: Nominal cache size is smaller than a single block.")
            else:
                print("Error: Choose 1, 2, 4, or 8.")
        except ValueError:
            print("Error: Please enter a valid integer.")

    while True:
        policy = input("Enter mapping policy ('DM' for Direct Mapped, 'SA' for Set Associative): ").strip().upper()
        if policy in ("DM", "SA"):
            break
        print("Error: Enter 'DM' or 'SA'.")

    ways = 1
    total_blocks = nominal_bytes // (words_per_block * 4)
    if policy == "SA":
        while True:
            try:
                ways = int(input(f"Enter number of blocks per set (N-way, power of 2 up to {total_blocks}): "))
                if is_power_of_two(ways) and 1 <= ways <= total_blocks:
                    break
                print(f"Error: N must be a power of 2 between 1 and {total_blocks}.")
            except ValueError:
                print("Error: Please enter a valid integer.")

    sim = CacheSimulator(nominal_bytes, words_per_block, policy, ways)
    sim.print_specs()
    return sim


def main():
    sim = setup_cache()

    while True:
        print("Options:")
        print("  1. Access a word address (Manual Mode)")
        print("  2. Clear cache & access table")
        print("  3. Run random simulation mode")
        print("  4. Reconfigure cache parameters")
        print("  5. Exit")

        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            raw_addr = input("Enter word address (decimal like 12, or hex like 0x0C): ").strip()
            try:
                word_addr = int(raw_addr, 0)
                if word_addr < 0:
                    print("Error: Address must be non-negative.\n")
                    continue
                status, location = sim.access_word(word_addr)
                print(f"\nResult: {status} | Location: {location}")
                sim.print_history_table()
            except ValueError:
                print("Error: Invalid address format.\n")

        elif choice == "2":
            sim.clear_cache()
            print("\nCache and access history cleared.\n")

        elif choice == "3":
            try:
                count = int(input("How many random word accesses to simulate? (e.g., 100): "))
                max_addr = int(input("Max word address range? (e.g., 64 or 256): "))
                if count > 0 and max_addr > 0:
                    sim.run_simulation(count, max_addr)
                else:
                    print("Error: Values must be greater than 0.\n")
            except ValueError:
                print("Error: Please enter valid integers.\n")

        elif choice == "4":
            sim = setup_cache()

        elif choice == "5":
            print("Exiting simulator.")
            break

        else:
            print("Invalid option. Choose 1-5.\n")


if __name__ == "__main__":
    main()