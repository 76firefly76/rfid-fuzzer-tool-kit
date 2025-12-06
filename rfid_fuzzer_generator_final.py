import random
import os
import sys
import colorama
from abc import ABC, abstractmethod
# Import colorama for cross-platform ANSI color support
try:
    from colorama import init, Fore, Style
    init(autoreset=True) # Initialize colorama and auto-reset colors
except ImportError:
    # Fallback if colorama is not installed
    class ColoramaFallback:
        def __getattr__(self, name):
            return ''
    Fore = ColoramaFallback()
    Style = ColoramaFallback()
    def init(autoreset=True):
        pass

# --- Console Styling and Title ---

class Colors:
    # Standard ANSI codes (will be initialized by colorama on Windows)
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    
    # Background Colors
    BG_BLACK = '\033[40m'
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN = '\033[46m'
    BG_WHITE = '\033[47m'

# --- Stylized Header with ASCII Art for "Hacker" Aesthetic ---
def print_header():
    title = "SwordsMans RFID Tool Kit"
    version = "v1.0.0.02"
    
    # ASCII Art Banner (60 characters wide for alignment)
    banner = f"""
{Colors.OKGREEN}{Colors.BOLD}   
                                                                                                                                                                                                                                         
 █████  ██████ █████  ████▒         ██████ █    █ ██████ ██████ ██████ █████ 
 █   ▓█ █        █    █  ▒█░        █      █    █     ▓▓     ▓▓ █      █   ▓█
 █    █ █        █    █   ▒█        █      █    █    ▒█     ▒█  █      █    █
 █   ▒█ █        █    █    █        █      █    █    █▒     █▒  █      █   ▒█
 █████  ██████   █    █    █        ██████ █    █   ▓▓     ▓▓   ██████ █████ 
 █  ░█▒ █        █    █    █        █      █    █  ▒█     ▒█    █      █  ░█▒
 █   ░█ █        █    █   ▒█        █      █    █  █▒     █▒    █      █   ░█
 █    █ █        █    █  ▒█░        █      █▒  ▒█ █▓     █▓     █      █    █
 █    ▒ █      █████  ████▒         █       ████  ██████ ██████ ██████ █    ▒
                                                                             
                                                                             
                                                                                                                                 
{Colors.ENDC}
"""
    
    # Print the banner
    print(banner)
    
    # Print the title and version in a stylized box
    print(f"{Colors.OKBLUE}{'=' * 60}{Colors.ENDC}")
    print(f"{Colors.OKBLUE}# {Colors.BOLD}{Colors.OKCYAN}{title:<56}{Colors.ENDC}{Colors.OKBLUE}#")
    print(f"{Colors.OKBLUE}# {Colors.OKGREEN}Protocol Fuzzer & Dictionary Generator{Colors.ENDC}{' ' * 19}{Colors.OKBLUE}#")
    print(f"{Colors.OKBLUE}# {Colors.WARNING}Version: {version:<48}{Colors.ENDC}{Colors.OKBLUE}#")
    print(f"{Colors.OKBLUE}{'=' * 60}{Colors.ENDC}\n")

# --- Utility Functions ---

def bytes_to_hex(byte_list):
    """Converts a list of integer bytes to a hex string."""
    return "".join(f"{b:02X}" for b in byte_list)

# --- Protocol Base Class and Implementations (Kept from previous step) ---

class RFIDProtocol(ABC):
    """Abstract base class for RFID protocols."""
    
    def __init__(self, name, length_hex, description):
        self.name = name
        self.length_hex = length_hex
        self.length_bytes = length_hex // 2
        self.description = description
        self.max_int = (1 << (self.length_bytes * 8)) - 1

    @abstractmethod
    def format_key(self, raw_hex):
        """
        Formats the raw hexadecimal data into the final key string.
        For simple protocols, it just returns the raw hex.
        """
        return raw_hex.zfill(self.length_hex).upper()

    def generate_random(self):
        """Generates a completely random key."""
        random_int = random.randint(0, self.max_int)
        raw_hex = f"{random_int:0{self.length_hex}X}"
        return self.format_key(raw_hex)

    def generate_sequential(self, start_hex, count):
        """Generates a list of sequential keys."""
        keys = []
        
        # The sequential part is the full key length
        try:
            start_int = int(start_hex.zfill(self.length_hex), 16)
        except ValueError:
            print(f"{Colors.FAIL}Error: Invalid hexadecimal start value '{start_hex}'.{Colors.ENDC}")
            return []
        
        for i in range(count):
            current_int = start_int + i
            if current_int > self.max_int:
                break
            
            raw_hex = f"{current_int:0{self.length_hex}X}"
            keys.append(self.format_key(raw_hex))
            
        return keys

    def generate_pattern(self, pattern_hex, count):
        """Generates keys by replacing 'X' in the pattern with sequential values."""
        keys = []
        pattern = pattern_hex.upper()
        
        if len(pattern) != self.length_hex:
            print(f"{Colors.FAIL}Error: Pattern '{pattern_hex}' must be {self.length_hex} hex characters long for {self.name}.{Colors.ENDC}")
            return []

        x_count = pattern.count("X")
        
        if x_count == 0:
            print(f"{Colors.WARNING}Warning: Pattern '{pattern_hex}' contains no 'X' characters. Generating {count} copies.{Colors.ENDC}")
            for _ in range(count):
                keys.append(self.format_key(pattern))
            return keys

        # Calculate the number of variations to generate
        max_variations = 16**x_count
        if count > max_variations:
            print(f"{Colors.WARNING}Warning: Requested count ({count}) is greater than maximum possible variations ({max_variations}). Generating all {max_variations} variations.{Colors.ENDC}")
            count = max_variations
            
        # Limit to 100,000 keys to prevent excessive runtime/file size
        if count > 100000:
            print(f"{Colors.WARNING}Warning: Limiting generation count to 100,000 keys to prevent excessive runtime/file size.{Colors.ENDC}")
            count = 100000
            
        # Generate keys
        for i in range(count):
            # Determine the value to substitute for 'X'
            sub_value = f"{i:0{x_count}X}"
            
            # Replace 'X's in the pattern
            current_key = ""
            sub_index = 0
            for char in pattern:
                if char == "X":
                    # Use the next character from the substitution value
                    current_key += sub_value[sub_index]
                    sub_index += 1
                else:
                    current_key += char
            
            keys.append(self.format_key(current_key))
            
        return keys

# --- Concrete Protocol Implementations ---

class SimpleHexProtocol(RFIDProtocol):
    """A protocol where the key is simply a fixed-length hexadecimal number."""
    def format_key(self, raw_hex):
        return raw_hex.zfill(self.length_hex).upper()

# Protocols from the user's original list
class EM4100Protocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("EM4100", 10, "EM4100 (10 hex chars, 5 bytes)")

class HIDProxProtocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("HID_PROX", 12, "HID Prox (12 hex chars, 6 bytes)")

class PACStanleyProtocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("PAC_STANLEY", 8, "PAC/Stanley (8 hex chars, 4 bytes)")

class H10301Protocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("H10301", 6, "H10301 (6 hex chars, 3 bytes)")

class IoProxXSFProtocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("IOPROX_XSF", 8, "IoProx XSF (8 hex chars, 4 bytes)")

class ParadoxProtocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("PARADOX", 12, "Paradox (12 hex chars, 6 bytes)")

class Indala26BitProtocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("INDALA_26BIT", 6, "Indala 26-bit (6 hex chars, 3 bytes)")

class VikingProtocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("VIKING", 8, "Viking (8 hex chars, 4 bytes)")

class PyramidProtocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("PYRAMID", 8, "Pyramid (8 hex chars, 4 bytes)")

class KeriProtocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("KERI", 8, "Keri (8 hex chars, 4 bytes)")

class JablotronProtocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("JABLOTRON", 12, "Jablotron (12 hex chars, 6 bytes)")

class ElectraProtocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("ELECTRA", 16, "Electra (16 hex chars, 8 bytes)")

class IDTECKProtocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("IDTECK", 16, "IDTECK (16 hex chars, 8 bytes)")

class GallagherProtocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("GALLAGHER", 16, "Gallagher (16 hex chars, 8 bytes)")

class NexwatchProtocol(SimpleHexProtocol):
    def __init__(self):
        super().__init__("NEXWATCH", 16, "Nexwatch (16 hex chars, 8 bytes)")

# New Protocols Added (e.g., FDX-B)
class FDXBProtocol(SimpleHexProtocol):
    """FDX-B (Animal Tag) protocol. 15 bytes (30 hex chars)."""
    def __init__(self):
        super().__init__("FDX_B", 30, "FDX-B (Animal Tag, 30 hex chars, 15 bytes)")

# --- Protocol Registry ---

PROTOCOLS = {
    "EM4100": EM4100Protocol(),
    "HID_PROX": HIDProxProtocol(),
    "PAC_STANLEY": PACStanleyProtocol(),
    "H10301": H10301Protocol(),
    "IOPROX_XSF": IoProxXSFProtocol(),
    "PARADOX": ParadoxProtocol(),
    "INDALA_26BIT": Indala26BitProtocol(),
    "VIKING": VikingProtocol(),
    "PYRAMID": PyramidProtocol(),
    "KERI": KeriProtocol(),
    "JABLOTRON": JablotronProtocol(),
    "ELECTRA": ElectraProtocol(),
    "IDTECK": IDTECKProtocol(),
    "GALLAGHER": GallagherProtocol(),
    "NEXWATCH": NexwatchProtocol(),
    "FDX_B": FDXBProtocol(),
}

# --- Main Interactive Logic ---

def get_user_input(prompt, default=None, input_type=str):
    """Helper function to get user input with color and default handling."""
    while True:
        try:
            # The input prompt is colored
            input_str = input(f"{Colors.BOLD}{prompt}{Colors.ENDC}").strip()
            if not input_str and default is not None:
                return default
            
            if input_type == int:
                return int(input_str)
            elif input_type == str:
                return input_str
            
        except ValueError:
            print(f"{Colors.FAIL}Invalid input. Please enter a valid {input_type.__name__}.{Colors.ENDC}")
        except EOFError:
            print("\nExiting...")
            sys.exit(0)

def main():
    # Apply a dark background (BG_BLACK) to the entire output for a "coding background" feel
    # The ENDC at the end of the print statements will reset the color, but the BG_BLACK 
    # will persist until the terminal is reset or the script ends, giving a consistent background.
    print(Colors.BG_BLACK, end="") 
    
    print_header()

    protocol_keys = list(PROTOCOLS.keys())
    
    while True:
        # 1. Protocol Selection
        print(f"\n{Colors.BOLD}Select the RFID Protocol to generate keys for:{Colors.ENDC}")
        for i, key in enumerate(protocol_keys):
            protocol = PROTOCOLS[key]
            print(f"{i+1}. {protocol.name} ({protocol.description})")
        
        print(f"0. Exit")

        choice = get_user_input("Enter your choice (0-{}): ".format(len(protocol_keys)), input_type=int)
        
        if choice == 0:
            print("Exiting...")
            # Reset background color before exiting
            print(Colors.ENDC)
            break
        
        if 1 <= choice <= len(protocol_keys):
            selected_key = protocol_keys[choice - 1]
            protocol_handler = PROTOCOLS[selected_key]
            
            print(f"\n{Colors.OKGREEN}Selected Protocol: {protocol_handler.name}{Colors.ENDC}")
            
            # 2. Mode Selection
            mode_options = ["random", "sequential", "pattern"]
            print(f"\n{Colors.BOLD}Select Generation Mode:{Colors.ENDC}")
            for i, mode in enumerate(mode_options):
                print(f"{i+1}. {mode.capitalize()}")
            
            mode_choice = get_user_input("Enter mode choice (1-3): ", input_type=int)
            
            if 1 <= mode_choice <= 3:
                mode = mode_options[mode_choice - 1]
                
                # 3. Count Input
                count = get_user_input("Enter the number of IDs to generate (default: 100000): ", default=100000, input_type=int)
                
                keys = []
                
                if mode == "random":
                    print(f"{Colors.OKCYAN}Generating {count} random keys...{Colors.ENDC}")
                    for _ in range(count):
                        keys.append(protocol_handler.generate_random())
                        
                elif mode == "sequential":
                    start_hex = get_user_input(f"Enter the starting hex value ({protocol_handler.length_hex} chars max, default: 0): ", default="0")
                    print(f"{Colors.OKCYAN}Generating {count} sequential keys starting from {start_hex}...{Colors.ENDC}")
                    keys = protocol_handler.generate_sequential(start_hex, count)
                    
                elif mode == "pattern":
                    pattern_prompt = f"Enter the hex pattern ({protocol_handler.length_hex} chars, use 'X' for fuzzing): "
                    pattern_hex = get_user_input(pattern_prompt)
                    print(f"{Colors.OKCYAN}Generating {count} keys from pattern {pattern_hex}...{Colors.ENDC}")
                    keys = protocol_handler.generate_pattern(pattern_hex, count)
                
                if not keys:
                    print(f"{Colors.FAIL}Key generation failed or resulted in an empty list. Returning to menu.{Colors.ENDC}")
                    continue

                # 4. Output File
                default_filename = f"{protocol_handler.name}_{mode}_{len(keys)}.txt"
                output_file = get_user_input(f"Enter the output file name (default: '{default_filename}'): ", default=default_filename)
                
                if not output_file.endswith('.txt'):
                    output_file += '.txt'
                
                # 5. Write to File
                try:
                    with open(output_file, "w") as f:
                        for key in keys:
                            f.write(key + "\n")
                    
                    print(f"\n{Colors.OKGREEN}Successfully generated {len(keys)} keys for {protocol_handler.name} in '{mode}' mode.{Colors.ENDC}")
                    print(f"{Colors.OKGREEN}Output file: {os.path.abspath(output_file)}{Colors.ENDC}")
                    
                except Exception as e:
                    print(f"{Colors.FAIL}Error writing to file: {e}{Colors.ENDC}")
                    
            else:
                print(f"{Colors.FAIL}Invalid mode choice. Returning to menu.{Colors.ENDC}")
                
        else:
            print(f"{Colors.FAIL}Invalid protocol choice. Please try again.{Colors.ENDC}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)
