from config import CORE_PREFIX_VECTORS

class PrefixGenerator:
    def __init__(self, core_vectors=CORE_PREFIX_VECTORS, target_count=10000):
        self.core_vectors = core_vectors
        self.target_count = target_count
        self.generated_prefixes = set()

    def generate_prefixes(self):
        # Start with core vectors themselves
        for prefix in self.core_vectors:
            self.generated_prefixes.add(str(prefix))

        # Generate additional prefixes by appending sequential numbers
        sub_code_length = 1
        sub_code_value = 0

        while len(self.generated_prefixes) < self.target_count:
            for core in self.core_vectors:
                # Create the sub-code string with leading zeros if necessary
                sub_code_str = str(sub_code_value).zfill(sub_code_length)
                new_prefix = str(core) + sub_code_str
                self.generated_prefixes.add(new_prefix)

                if len(self.generated_prefixes) >= self.target_count:
                    break
            
            if len(self.generated_prefixes) >= self.target_count:
                break

            sub_code_value += 1
            # If sub_code_value reaches the max for current length (e.g., 9 for length 1, 99 for length 2)
            # then increase sub_code_length and reset sub_code_value
            if sub_code_value >= (10 ** sub_code_length):
                sub_code_length += 1
                sub_code_value = 0
            
            # Safety break to prevent infinite loops in case target_count is too high or logic is flawed
            if sub_code_length > 5: # Arbitrary limit for sub_code_length to prevent extremely long prefixes
                print("Warning: Could not generate target_count unique prefixes with current logic and sub_code_length limit.")
                break

        return list(self.generated_prefixes)[:self.target_count]

if __name__ == "__main__":
    generator = PrefixGenerator()
    prefixes = generator.generate_prefixes()
    print(f"Generated {len(prefixes)} prefixes.")
    # print(prefixes)
